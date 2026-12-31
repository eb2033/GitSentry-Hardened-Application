# GitSentry Hardened App

Application repo for the final year project *"A Multi-Layered Shift-Left Approach to
Reducing Secret Leakage in GitOps Pipelines"*. This is the **hardened** variant; its
twin, `GitSentry-Baseline-Application`, has the same application (FastAPI backend and
PostgreSQL) but a deliberately weak pipeline.

The project is being built in phases. Anything marked **planned** below does not exist
yet. In the planned design, CI here proposes image digests to `GitSentry-Hardened-IaC`
by pull request, and ArgoCD deploys from that repository.

## Layout

```
backend/     FastAPI + psycopg API and its Dockerfile
ci/          Pinned, checksum-verified installers for Gitleaks and Trivy
.github/     CI workflow, Dependabot, CODEOWNERS
```

There is no separate frontend. The database is a stock PostgreSQL image.

## Run locally

```sh
cp .env.example .env     # fill in a fake password; .env is git-ignored
docker compose up --build
curl http://localhost:8000/health
curl http://localhost:8000/ready
curl -X POST http://localhost:8000/items -H 'Content-Type: application/json' -d '{"name":"test"}'
curl http://localhost:8000/items
```

Only `DB_PASSWORD` is needed, and Compose refuses to start without it. The API listens
on `127.0.0.1:8000`. `/health` shows that the process is up; `/ready` also checks the
database.

## Pre-commit hook

Install [pre-commit](https://pre-commit.com/), then run `pre-commit install` in the clone.

## Security controls

| File | Layer | Control | State |
|------|-------|---------|-------|
| `.gitignore`, `backend/.dockerignore`, `.env.example` | L0 | Keep secret-bearing files out of Git and images | In place |
| `.pre-commit-config.yaml`, `.gitleaks.toml` | L0 | Gitleaks hook blocks secrets before commit | In place |
| Repository setting | L0 | GitHub push protection | In place |
| `.github/CODEOWNERS` | L2 | Names an owner for workflow changes | In place |
| `.github/dependabot.yml` | L2 | Weekly updates for actions, pip and Docker | In place |
| `ci.yml` | L2 | Empty default permissions, SHA-pinned actions, `persist-credentials: false` | In place |
| `backend/Dockerfile` | L3 | Multi-stage, non-root (UID 10001), digest-pinned base | In place |
| `ci.yml` build job | L3 | Builds the image and checks that it runs as non-root | In place |
| `ci.yml` secret-scan job | L1 | Gitleaks scan of the history of `HEAD` | Planned |
| `ci.yml` sast job, `sonar-project.properties` | L1 | SonarQube Cloud; only job with `SONAR_TOKEN` | Planned (settings are placeholders) |
| `ci.yml` lint-workflows job | L2 | zizmor and actionlint | Planned |
| `ci.yml` iac-scan job | L4 | Checkov on Dockerfiles and YAML | Planned |
| `ci.yml` build-scan job | L3 | Trivy image and dependency scan | Planned |
| `ci.yml` publish job | L2 | Push the scanned image to GHCR | Planned |
| `ci.yml` promote job | L2 | Short-lived GitHub App token; pull request to the IaC repo with the image digest | Planned |

See `docs/PLAN.md`, WP3, WP6 and WP7.
