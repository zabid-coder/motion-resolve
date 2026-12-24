"""Shared pytest session setup: headless Qt + bundled OFL font registration across Ubuntu, macOS, and Windows."""

import os
import sys

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


@pytest.fixture(scope="session", autouse=True)
def _register_qt_and_bundled_fonts():
    from PyQt6.QtWidgets import QApplication
    from core.font_installer import register_app_fonts

    app = QApplication.instance() or QApplication(sys.argv[:1])
    register_app_fonts()
    return app
