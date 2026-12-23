# FastAPI Copier Template

A production-oriented [Copier](https://copier.readthedocs.io/) template for generating independent, API-only **FastAPI** services with **Python 3.14**, **uv**, **PostgreSQL**, **SQLAlchemy 2.x async**, **Alembic**, **Loguru**, **native FastAPI OpenTelemetry**, and an **outbound HTTPX REST integration** with bounded retries.

## What is included

- FastAPI (latest compatible release resolved from PyPI and pinned in `uv.lock`)
- Pydantic v2 & Pydantic Settings
- PostgreSQL (mandatory) with SQLAlchemy 2.x async, `asyncpg`, and Alembic
- Loguru logging (pretty console in dev, single-line structured JSON in prod, secret redaction, request/trace correlation)
- FastAPI native OpenTelemetry configuration (`telemetry` dict, optional OpenObserve local stack)
- Mandatory outbound HTTPX `AsyncClient` example with **at most 4 total attempts** (1 initial + 3 retries), bounded exponential backoff with jitter, `Retry-After` support, and method-aware retry safety
- Pytest, `pytest-asyncio`, `pytest-xdist`, `pytest-cov`, HTTPX, RESPX, and optional Schemathesis contract tests
- Ruff and Pyright
- Multi-stage non-root Dockerfile and base/dev/prod Docker Compose configs
- Official FastAPI AI skill installed into `.agents/skills` via `uvx library-skills install --skill fastapi --yes`

## Explicit exclusions

This template intentionally excludes UI/frontend tooling (Jinja2, HTMX, Tailwind, Node.js, Playwright), CI/CD pipelines, cloud-provider-specific code (GCP, Cloud Run, Terraform/IaC), Redis, and authentication/authorization.

## Copier questions

| Question | Default | Description |
|---|---|---|
| `project_name` | *(required)* | Human-readable service name |
| `project_slug` | Derived from `project_name` | Directory and distribution name |
| `package_name` | Derived from `project_slug` | Python package under `src/` |
| `python_version` | `3.14` | Target CPython version |
| `include_openobserve` | `true` | Include local OpenObserve stack in Compose |
| `include_schemathesis` | `true` | Include Schemathesis OpenAPI contract tests |
| `default_log_format` | `pretty` | Default `LOG_FORMAT` (`pretty` or `json`) |

## Generate a new project

```bash
uvx copier copy --trust /path/to/fastapi-copier-template my-orders-api
```

Or with defaults non-interactively:

```bash
uvx copier copy --trust --defaults -d project_name="Orders API" /path/to/fastapi-copier-template orders-api
```

During generation, Copier runs:
1. `uv lock`
2. `uv sync --locked`
3. `uvx library-skills install --skill fastapi --yes` (links FastAPI's bundled AI skill into `.agents/skills`)

> **Tip:** Commit the generated `uv.lock` so deployments and collaborators use the exact resolved dependency graph.

## Updating an existing generated project

```bash
cd my-orders-api
uvx copier update --trust
```

## Testing the template itself

```bash
uv sync --group dev
uv run pytest
```
