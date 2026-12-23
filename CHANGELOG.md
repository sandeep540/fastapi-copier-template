# Changelog

All notable changes to `fastapi-copier-template` are documented in this file.
This project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-23

### Added
- Initial Copier template for API-only FastAPI services targeting Python 3.14 and `uv`.
- Mandatory PostgreSQL stack using SQLAlchemy 2.x async, `asyncpg`, and Alembic.
- Loguru centralized logging with pretty development format, structured JSON production format, `contextvars` correlation, OpenTelemetry trace/span IDs, and secret redaction.
- Native FastAPI OpenTelemetry configuration (`telemetry` dict and `FASTAPI_OTEL_AUTO_CONFIGURE`).
- Mandatory outbound HTTPX REST integration example with 3 retries (4 total attempts), exponential backoff with jitter, `Retry-After` handling, method-aware retry safety, and offline RESPX tests.
- Multi-stage non-root Dockerfile with base, dev, and prod Docker Compose files.
- Optional local OpenObserve observability stack and optional Schemathesis contract tests.
- Official FastAPI AI agent skill integration via `uvx library-skills install --skill fastapi --yes` (`.agents/skills`) and `[tool.fastapi] entrypoint` in `pyproject.toml`.
- Template verification tests covering all 4 option combinations, static Docker/Compose validation, and `copier update`.
