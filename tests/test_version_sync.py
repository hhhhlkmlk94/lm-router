"""Version and engine-pin consistency across pyproject, version.json, constants."""

import json
import tomllib
from pathlib import Path

import pytest

from core.constants import APP_VERSION, BUILD_NUMBER

ROOT = Path(__file__).resolve().parents[1]

# The in-app update feed is managed locally and may be absent from the repo
# entirely (owner hold-back policy). CI checkouts have no version.json; the
# workflow's quality gate handles that directly, and these tests skip.
_VERSION_JSON = ROOT / "version.json"

pytestmark = pytest.mark.skipif(
    not _VERSION_JSON.exists(),
    reason="version.json held back from the repo",
)


def _load() -> tuple[dict, dict]:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    version = json.loads(_VERSION_JSON.read_text(encoding="utf-8"))
    return pyproject, version


def _vt(value: str) -> tuple[int, ...]:
    return tuple(int(part) for part in value.split("."))


def test_app_version_matches_everywhere() -> None:
    pyproject, version = _load()
    assert pyproject["project"]["version"] == APP_VERSION
    # version.json is the in-app update feed. Owner's release policy (same
    # as Sherlock/CollabShell): it may be HELD BACK from the repo until the
    # Play Store upload ships, but it must never be AHEAD of the app --
    # notes would then point at a version nobody can install.
    assert _vt(version["version"]) <= _vt(APP_VERSION), (
        f"version.json {version['version']} is ahead of the app {APP_VERSION}"
    )
    # Deliberately not pinned to a literal: bumping the release must not mean
    # editing a test.
    assert APP_VERSION.count(".") == 2
    assert APP_VERSION.startswith("1."), f"expected the 1.x line, got {APP_VERSION}"


def test_build_number_matches() -> None:
    pyproject, version = _load()
    py_build = pyproject["tool"]["flet"]["build_number"]
    assert py_build == BUILD_NUMBER
    # The feed's build number lags during hold-back, never leads.
    assert version["build_number"] <= BUILD_NUMBER
    if version["version"] == APP_VERSION:
        # Fully synced means fully synced, build number included.
        assert version["build_number"] == py_build


def test_no_engine_is_vendored_in_the_repo() -> None:
    """The gateway is fetched live; nothing about it is pinned in the app.

    router.kiri.ng changes constantly, so a vendored copy would silently
    shadow it (that is exactly how a stale 1463-line engine without the
    `auto` model, rate hints or /account-limits ended up shipping).
    """
    assert not (ROOT / "src" / "assets" / "engine").exists()
    _, version = _load()
    # The pin keys are gone with the file they described.
    assert "engine_sha256" not in version
    assert "engine_version" not in version


def test_interpreter_band_is_pinned() -> None:
    pyproject, _ = _load()
    requires = pyproject["project"]["requires-python"]
    # flet build packages its own runtimes and currently supports 3.12-3.14
    # only: a 3.15 band makes every `flet build` target refuse to run
    # (v1.2.0 tag failure). Bump this band the day flet ships 3.15 runtimes.
    assert "<3.15" in requires


def test_target_arch_not_restricted() -> None:
    pyproject, _ = _load()
    # No ABI restriction: CI builds --split-per-abi, every supported ABI
    # ships as its own APK. Do not reintroduce target_arch without a
    # demonstrated incompatibility on that architecture.
    android = pyproject["tool"]["flet"]["android"]
    assert "target_arch" not in android


def test_dead_boot_screen_key_stays_removed() -> None:
    pyproject, _ = _load()
    # flet-cli 1.0.0 never reads tool.flet.app.boot_screen — do not restore.
    app_table = pyproject["tool"]["flet"]["app"]
    assert "boot_screen" not in app_table

