"""Task 7 regression tests: OS-strict installer (macOS & Windows), portable .bat, uninstall, and CI/spec presence."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_macos_installer_writes_only_valid_py_launchers_with_sys_path(tmp_path):
    import install as installer

    support = tmp_path / "ResolveSupport"
    desktop = tmp_path / "Desktop"
    desktop.mkdir()

    installed = installer.install(
        target_platform="Darwin",
        support_dir=str(support),
        desktop_dir=str(desktop),
        install_fonts=False,
    )
    assert installed, "macOS install must return installed launcher paths"

    # Must NEVER create C:\ProgramData, Windows .lua explorer launchers, or Desktop .bat on macOS
    assert not any("ProgramData" in p for p in installed)
    assert not any(p.endswith(".lua") for p in installed)
    assert not (desktop / "Launch Motion Resolve.bat").exists()

    py_files = [Path(p) for p in installed if p.endswith(".py")]
    assert len(py_files) >= 3
    for pf in py_files:
        text = pf.read_text(encoding="utf-8")
        assert "sys.path.insert(0, APP_DIR)" in text
        assert text.index("sys.path.insert(0, APP_DIR)") < text.index("from core.paths")
        assert "RESOLVE_SCRIPT_API" in text
        assert "explorer.exe" not in text

    # Uninstall must remove every installed launcher cleanly
    removed = installer.uninstall(target_platform="Darwin", support_dir=str(support))
    assert removed >= len(py_files)
    for pf in py_files:
        assert not pf.exists()


def test_windows_installer_and_portable_bat_no_hardcoded_author_paths(tmp_path):
    import install as installer

    bat_text = (ROOT / "Launch Motion Resolve.bat").read_text(encoding="utf-8")
    assert "G:\\Zabid" not in bat_text
    assert "C:\\Users\\zabid" not in bat_text
    assert "%~dp0" in bat_text

    support = tmp_path / "AppDataResolve"
    desktop = tmp_path / "Desktop"
    desktop.mkdir()

    installed = installer.install(
        target_platform="Windows",
        support_dir=str(support),
        programdata_dir=str(tmp_path / "ProgramDataResolve"),
        desktop_dir=str(desktop),
        install_fonts=False,
    )
    assert any(p.endswith("Motion Resolve.py") for p in installed)
    assert (desktop / "Launch Motion Resolve.bat").exists()


def test_packaging_spec_and_ci_workflow_exist():
    spec = ROOT / "Motion Resolve.spec"
    wf = ROOT / ".github" / "workflows" / "build.yml"
    assert spec.is_file()
    assert wf.is_file()
    spec_text = spec.read_text(encoding="utf-8")
    assert "Motion Resolve" in spec_text
    assert "BUNDLE" in spec_text and "COLLECT" in spec_text
    wf_text = wf.read_text(encoding="utf-8")
    assert "macos-latest" in wf_text and "windows-latest" in wf_text and "ubuntu-latest" in wf_text
    assert "--smoke-test" in wf_text
