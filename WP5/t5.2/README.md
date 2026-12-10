# T5.2 — CI/CD & Docker deployment

Status: skeleton v0.1 (Dec 2026). Part of WP5 (Integration, DevOps & Management).

## Run the whole app (3 commands)

Requires Docker Desktop (running) and Git.

```powershell
git clone https://github.com/elenascalzo01/BERN-EASY_Interdisciplinary-Projects.git
cd BERN-EASY_Interdisciplinary-Projects
docker compose up --build
```

| Service  | URL                          | Code                 |
|----------|------------------------------|----------------------|
| Frontend | http://localhost:8501        | `WP2/t2.3/` (T2.3)   |
| Backend  | http://localhost:8000/docs   | `WP5/t5.2/backend/`  |

Stop with `Ctrl + C`, then `docker compose down`.

## CI (GitHub Actions)

`.github/workflows/ci.yml` runs on every push and pull request:
1. **backend-tests** — `pytest` on `WP5/t5.2/backend/tests`
2. **docker-build** — `docker compose build` (only if tests pass)

A red ❌ on a pull request means: do not merge, fix first.

## Rules for the team

- Never push directly to `main`: work on a branch, open a pull request, get 1 review.
- Never commit API keys. Secrets go in `.env` (ignored by Git).
- Add tests for your module; CI will run them.

## Next steps

- Add the WP2 modules (`bern_easy_schema`, `bern_easy_assistant`) to the backend image and CI.
- Pass `ANTHROPIC_API_KEY` to the backend via `.env`.
- ChromaDB: embedded mode (folder `chroma_db/` mounted as a volume) — to confirm with T2.2.
- Mount the Bernese `$P` directory when the department host is available (PDR option B7-A).