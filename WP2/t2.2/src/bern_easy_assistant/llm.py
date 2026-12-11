"""LLM access for B3 (PDR option A: direct calls, B2 stays the orchestrator).

``LLMClient`` is the only thing the rest of B3 depends on, so tests use a fake
and the Claude API (TREQ_01) is an adapter. Keys come from the environment
(``ANTHROPIC_API_KEY``), never from code.
"""
from __future__ import annotations

import os
from typing import Any, Protocol


class LLMUnavailable(RuntimeError):
    """API down, timeout, rate limit or missing key (maps to ErrorCode.LLM_UNAVAILABLE)."""


class LLMClient(Protocol):
    def tool_call(
        self, *, system: str, user: str, tool_name: str, tool_description: str,
        input_schema: dict[str, Any], tier: str = "extract",
    ) -> dict[str, Any]:
        """Force a structured JSON answer matching ``input_schema``."""

    def text(self, *, system: str, user: str, tier: str = "explain") -> str:
        """Plain text completion."""


# Two tiers, to be confirmed on measured accuracy and cost (PDR open choice).
DEFAULT_MODELS = {"extract": "claude-haiku-5-5", "explain": "claude-sonnet-5-5"}


class AnthropicClient:
    """Adapter for the Claude API. Needs ``pip install anthropic``."""

    def __init__(self, timeout_s: float = 30.0, max_retries: int = 2) -> None:
        key = os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            raise LLMUnavailable("ANTHROPIC_API_KEY is not set")
        try:
            import anthropic
        except ImportError as exc:  # pragma: no cover
            raise LLMUnavailable("the 'anthropic' package is not installed") from exc
        self._anthropic = anthropic
        self._client = anthropic.Anthropic(api_key=key, timeout=timeout_s, max_retries=max_retries)
        self.models = {
            "extract": os.environ.get("BERN_EASY_MODEL_EXTRACT", DEFAULT_MODELS["extract"]),
            "explain": os.environ.get("BERN_EASY_MODEL_EXPLAIN", DEFAULT_MODELS["explain"]),
        }

    def _create(self, **kw: Any):
        try:
            return self._client.messages.create(**kw)
        except self._anthropic.APIError as exc:
            raise LLMUnavailable(str(exc)) from exc

    def tool_call(self, *, system, user, tool_name, tool_description, input_schema, tier="extract"):
        resp = self._create(
            model=self.models[tier], max_tokens=1024, system=system,
            tools=[{"name": tool_name, "description": tool_description,
                    "input_schema": input_schema}],
            tool_choice={"type": "tool", "name": tool_name},
            messages=[{"role": "user", "content": user}],
        )
        for block in resp.content:
            if block.type == "tool_use":
                return dict(block.input)
        raise LLMUnavailable("model returned no tool call")

    def text(self, *, system, user, tier="explain"):
        resp = self._create(
            model=self.models[tier], max_tokens=1024, system=system,
            messages=[{"role": "user", "content": user}],
        )
        return "".join(b.text for b in resp.content if b.type == "text").strip()
