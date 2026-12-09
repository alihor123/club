import os
import shutil
import subprocess
import sys
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
MODULE_NAMES = (
    "reporting",
    "meetings",
    "chat",
    "reviews",
    "clubs",
    "access",
    "notifications",
    "activity_log",
)


def make_import_linter_fixture(tmp_path: Path) -> Path:
    fixture_root = tmp_path / "fixture"
    source_package = REPOSITORY_ROOT / "src" / "club_platform"
    shutil.copytree(source_package, fixture_root / "src" / "club_platform")
    shutil.copyfile(REPOSITORY_ROOT / "pyproject.toml", fixture_root / "pyproject.toml")

    for module_name in MODULE_NAMES:
        models_path = (
            fixture_root
            / "src"
            / "club_platform"
            / "modules"
            / module_name
            / "models"
        )
        models_path.mkdir(parents=True, exist_ok=True)
        (models_path / "__init__.py").write_text("\"\"\"Persistence models.\"\"\"\n")

    return fixture_root


def run_import_linter(fixture_root: Path) -> subprocess.CompletedProcess[str]:
    linter_path = shutil.which("lint-imports")
    assert linter_path is not None, "Install the development dependencies with uv sync"

    environment = os.environ.copy()
    source_path = fixture_root / "src"
    existing_pythonpath = environment.get("PYTHONPATH")
    environment["PYTHONPATH"] = str(source_path)
    if existing_pythonpath:
        environment["PYTHONPATH"] += os.pathsep + existing_pythonpath

    return subprocess.run(
        [linter_path, "--no-cache"],
        cwd=fixture_root,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )


def test_import_linter_rejects_a_cycle(tmp_path: Path) -> None:
    fixture_root = make_import_linter_fixture(tmp_path)
    modules_path = fixture_root / "src" / "club_platform" / "modules"
    activity_log = modules_path / "activity_log" / "cycle_probe.py"
    notification_service = modules_path / "notifications" / "cycle_probe.py"
    activity_log.write_text(
        "from club_platform.modules.notifications import cycle_probe\n"
    )
    notification_service.write_text(
        "from club_platform.modules.activity_log import cycle_probe\n"
    )

    result = run_import_linter(fixture_root)

    assert result.returncode != 0
    assert "Module dependency direction" in result.stdout


def test_import_linter_rejects_another_modules_models(tmp_path: Path) -> None:
    fixture_root = make_import_linter_fixture(tmp_path)
    clubs_service = (
        fixture_root
        / "src"
        / "club_platform"
        / "modules"
        / "clubs"
        / "bad_import.py"
    )
    clubs_service.write_text(
        "from club_platform.modules.activity_log.models import Event\n"
    )

    result = run_import_linter(fixture_root)

    assert result.returncode != 0
    assert "Module model ownership" in result.stdout


def test_import_linter_allows_own_models(tmp_path: Path) -> None:
    fixture_root = make_import_linter_fixture(tmp_path)
    own_import = (
        fixture_root
        / "src"
        / "club_platform"
        / "modules"
        / "activity_log"
        / "own_import.py"
    )
    own_import.write_text(
        "from club_platform.modules.activity_log.models import Event\n"
    )

    result = run_import_linter(fixture_root)

    assert result.returncode == 0, result.stdout + result.stderr
