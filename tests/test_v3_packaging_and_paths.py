"""Task 1 regression tests: config, frozen paths, smoke-test CLI, and repo hygiene."""

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_config_version_and_metadata():
    import config

    assert config.APP_NAME == "Motion Resolve"
    assert config.APP_VERSION == "3.0.0"
    assert isinstance(config.APP_TAGLINE, str) and len(config.APP_TAGLINE) > 5


def test_paths_bundle_dir_and_frozen_support(monkeypatch, tmp_path):
    from core import paths

    assert Path(paths.get_bundle_dir()).resolve() == ROOT
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "_MEIPASS", str(tmp_path), raising=False)
    assert Path(paths.get_bundle_dir()).resolve() == tmp_path.resolve()


def test_paths_user_presets_dir_falls_back_when_frozen(monkeypatch, tmp_path):
    from core import paths

    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(paths, "get_home_dir", lambda: str(tmp_path))
    preset_dir = Path(paths.get_user_presets_dir())
    assert preset_dir == tmp_path / ".motion_resolve" / "styles"
    assert preset_dir.is_dir()


def test_main_smoke_test_outputs_valid_json():
    env = os.environ.copy()
    env.setdefault("QT_QPA_PLATFORM", "offscreen")
    proc = subprocess.run(
        [sys.executable, str(ROOT / "main.py"), "--smoke-test"],
        capture_output=True,
        text=True,
        timeout=30,
        env=env,
        cwd=str(ROOT),
    )
    assert proc.returncode == 0, proc.stderr
    payload = json.loads(proc.stdout.strip().splitlines()[-1])
    assert payload["success"] is True
    assert payload["version"] == "3.0.0"
    assert payload["templates"] >= 73
    assert payload["presets"] >= 45


def test_repo_hygiene_no_stray_root_artifacts_or_dead_widgets():
    stray = [
        "EasyMotion-Toolkit-Full-A....pdf",
        "tab1_workspace_v17.png",
        "tab2_templates_v17.png",
        "tab3_presets_v17.png",
        "tab4_auto_v17.png",
        "ui_qt/widgets/template_preview_canvas.py",
    ]
    for rel in stray:
        assert not (ROOT / rel).exists(), f"Stray artifact still present: {rel}"

    assert (ROOT / "requirements.txt").is_file()
    assert (ROOT / "requirements-dev.txt").is_file()
