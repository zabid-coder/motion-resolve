#!/usr/bin/env python
"""
Motion Resolve - Standalone / CLI Launcher
"""

import argparse
import json
import os
import sys

APP_DIR = os.path.dirname(os.path.abspath(__file__))
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

from core.paths import ensure_sys_path

ensure_sys_path()


def run_smoke_test() -> int:
    """Headless self-check used by CI and packaged binaries."""
    import config
    from core.style_manager import StyleManager
    from core.templates.registry import TemplateRegistry

    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PyQt6.QtWidgets import QApplication

    app = QApplication.instance() or QApplication(["motion-resolve", "--smoke-test"])
    assert app is not None

    reg = TemplateRegistry()
    sm = StyleManager()
    styles = sm.get_all_presets()
    payload = {
        "success": True,
        "name": config.APP_NAME,
        "version": config.APP_VERSION,
        "templates": len(reg.get_all()),
        "presets": len(styles),
    }
    print(json.dumps(payload))
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Motion Resolve for DaVinci Resolve Studio")
    parser.add_argument("--smoke-test", action="store_true", help="Run headless verification check and exit.")
    args, _unknown = parser.parse_known_args(argv)

    if args.smoke_test:
        return run_smoke_test()

    from ui_qt.main_window import launch

    app, _win = launch()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
