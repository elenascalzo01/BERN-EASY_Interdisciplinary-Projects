# Tutor meeting 14/12/2026 — questions for the professor

Scope: T2.1 (architecture and JSON schema) and T2.2 (LLM/RAG assistant). CDR is on 21/12/2026.

## 1. Blockers

1. **Anthropic API key and budget.** Who can provide a key? The Claude API has never been run live, so
   extraction accuracy (FREQ_01, TREQ_01) is not measured. May the live API be used for the CDR demo?
2. **Real Bernese environment.** The PDR mitigation for R1/R2 is to run one example campaign from a BPE
   script before the CDR. WP4's mock hand-off passed 10/10 cases, but only in simulation. Can we get
   licence and server access now? If not, is the simulation (clearly labelled) enough for the CDR, with
   the ZIP export as fallback?

## 2. Knowledge base and evaluation

3. **Bernese versions.** The tutorial is 5.4 but the only manual we have is 5.2. Is there a 5.4 manual or
   an AIUB contact? Is it acceptable to cite 5.2 as background with a visible version warning?
4. **BPE error messages.** Neither document covers them. Can he provide real BPE logs or an error list, or
   should the assistant simply answer "not covered"?
5. **Acceptance targets.** What retrieval and extraction accuracy counts as acceptable for the KPIs
   (T1.2)? Current keyword-only baseline: right section first 61 %, top 3 81 %, top 5 84 %, MRR 0.70
   (31 questions, 5 unanswerable all refused).
6. **Gold-set bias.** The gold sets were written by one person. Should a second person review them?
7. **Gate behaviour.** Prefer a conservative assistant (more "docs don't cover it") or one that answers
   more often with a warning?
8. **Embedding model.** Is the default local model (MiniLM) enough, or compare options on the gold set
   before CDR?

## 3. Decisions to confirm (T2.1, section 9 of `architecture.md`)

9. D1 keep `products/` folder, D2 keep REST paths, D3 keep `erp` and map to T4.1 `eop_external`,
   D4 strategy allow-list (`baseline_daily`) until T4.2 publishes its list, D5 adopt T4.1 v1.0 field
   names. Does he agree, or should any be reopened at CDR?
10. When will T4.2 publish its reviewed strategy list, and when does T4.1 leave
    "proposal_pending_team_review"? Who confirms it?
11. WP3 says 25 rules, but `rule_catalogue.xlsx` holds 21 (R001-R021). Which is right?

## 4. Next steps

12. After CDR, what is the priority: T2.4 (validation report view) or the live API evaluation?
13. Who runs the end-to-end test with real Bernese data (T1.3), and by when?
14. What verification evidence does he expect for the AI blocks at CDR, given that part of it cannot be
    measured yet?

## Slide fix before showing the CDR deck

The "Searching the manual" slide says hybrid search needs less parsing than section-aware chunks. The code
uses section-aware chunks plus hybrid search. Reword the slide or be ready to explain it.
