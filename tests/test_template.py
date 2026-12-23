"""Verification tests for the fastapi-copier-template repository."""

from __future__ import annotations

import subprocess
from pathlib import Path

import copier
import pytest
import yaml

TEMPLATE_ROOT = Path(__file__).resolve().parent.parent

COMBOS = [
    pytest.param(True, True, id="default-all-enabled"),
    pytest.param(False, True, id="no-openobserve"),
    pytest.param(True, False, id="no-schemathesis"),
    pytest.param(False, False, id="minimal-no-optionals"),
]


def _render_template(
    dst: Path,
    *,
    include_openobserve: bool,
    include_schemathesis: bool,
    project_name: str = "Orders API",
    src_path: Path = TEMPLATE_ROOT,
) -> Path:
    copier.run_copy(
        src_path=str(src_path),
        dst_path=dst,
        data={
            "project_name": project_name,
            "include_openobserve": include_openobserve,
            "include_schemathesis": include_schemathesis,
        },
        defaults=True,
        unsafe=False,
        skip_tasks=True,
        quiet=True,
    )
    return dst


@pytest.mark.parametrize(("include_openobserve", "include_schemathesis"), COMBOS)
def test_feature_combinations_and_static_checks(
    tmp_path: Path,
    include_openobserve: bool,
    include_schemathesis: bool,
) -> None:
    dst = _render_template(
        tmp_path / "orders-api",
        include_openobserve=include_openobserve,
        include_schemathesis=include_schemathesis,
    )

    # Core required files always exist
    for rel in (
        ".copier-answers.yml",
        ".env.example",
        ".gitignore",
        ".dockerignore",
        ".python-version",
        "pyproject.toml",
        "Makefile",
        "README.md",
        "Dockerfile",
        "compose.yaml",
        "compose.dev.yaml",
        "compose.prod.yaml",
        "alembic.ini",
        "migrations/env.py",
        "src/orders_api/main.py",
        "src/orders_api/core/config.py",
        "src/orders_api/core/logging.py",
        "src/orders_api/core/exceptions.py",
        "src/orders_api/core/middleware.py",
        "src/orders_api/core/telemetry.py",
        "src/orders_api/infrastructure/database.py",
        "src/orders_api/domains/items/router.py",
        "src/orders_api/integrations/example_api/client.py",
        "tests/unit/test_example_api_client.py",
        "tests/integration/test_items_api.py",
        "docs/ARCHITECTURE.md",
        "docs/DEVELOPMENT.md",
        "docs/DATABASE.md",
        "docs/TESTING.md",
        "docs/OBSERVABILITY.md",
        "docs/DEPLOYMENT.md",
        "docs/SECURITY.md",
    ):
        assert (dst / rel).exists(), f"Missing expected file: {rel}"

    # Conditional OpenObserve artifacts
    assert (dst / "docker/observability/README.md").exists() is include_openobserve

    # Conditional Schemathesis artifacts
    assert (dst / "tests/contract/test_openapi_contract.py").exists() is include_schemathesis
    pyproject_text = (dst / "pyproject.toml").read_text(encoding="utf-8")
    assert ("schemathesis" in pyproject_text) is include_schemathesis
    assert '[tool.fastapi]\nentrypoint = "orders_api.main:app"' in pyproject_text

    # Explicit exclusions must never appear
    for forbidden in ("redis", "playwright", "htmx", "tailwind", "preline", "terraform"):
        assert forbidden not in pyproject_text.lower()

    # Validate Compose YAML statically
    compose = yaml.safe_load((dst / "compose.yaml").read_text(encoding="utf-8"))
    services = compose["services"]
    assert "app" in services
    assert "db" in services
    assert "redis" not in services
    assert ("openobserve" in services) is include_openobserve

    compose_dev = yaml.safe_load((dst / "compose.dev.yaml").read_text(encoding="utf-8"))
    assert "--reload" in " ".join(compose_dev["services"]["app"]["command"])

    compose_prod = yaml.safe_load((dst / "compose.prod.yaml").read_text(encoding="utf-8"))
    assert compose_prod["services"]["app"]["environment"]["LOG_FORMAT"] == "json"

    # Validate Dockerfile basics statically
    dockerfile = (dst / "Dockerfile").read_text(encoding="utf-8")
    assert "USER app" in dockerfile
    assert "0.0.0.0" in dockerfile
    assert "--reload" not in dockerfile


def test_copier_update_preserves_answers(tmp_path: Path) -> None:
    # Ensure git repo has a commit if running against TEMPLATE_ROOT
    result = subprocess.run(
        ["git", "-C", str(TEMPLATE_ROOT), "rev-parse", "--verify", "HEAD"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        pytest.skip("Template repository has no git commit yet.")

    dst = _render_template(
        tmp_path / "update-sample",
        include_openobserve=False,
        include_schemathesis=True,
        project_name="Update Sample",
    )
    subprocess.run(["git", "-C", str(dst), "init", "-b", "main"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(dst), "add", "."], check=True, capture_output=True)
    subprocess.run(
        [
            "git",
            "-C",
            str(dst),
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.com",
            "commit",
            "-m",
            "initial",
        ],
        check=True,
        capture_output=True,
    )

    copier.run_update(
        dst_path=dst,
        defaults=True,
        overwrite=True,
        unsafe=True,
        skip_tasks=True,
        quiet=True,
    )
    answers = yaml.safe_load((dst / ".copier-answers.yml").read_text(encoding="utf-8"))
    assert answers["project_name"] == "Update Sample"
    assert answers["include_openobserve"] is False
    assert answers["include_schemathesis"] is True
