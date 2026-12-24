# -*- mode: python ; coding: utf-8 -*-
"""Single source-of-truth PyInstaller spec for Motion Resolve (macOS .app + Windows .exe)."""

import os
import sys

if SPECPATH not in sys.path:
    sys.path.insert(0, SPECPATH)

import config

block_cipher = None

datas = [
    ("data", "data"),
    ("resources/fonts", "resources/fonts"),
]

hiddenimports = [
    "config",
    "core.paths",
    "core.resolve_api",
    "core.text_plus_builder",
    "core.animation_engine",
    "core.auto_generator",
    "core.style_manager",
    "core.subtitle_parser",
    "core.timeline_intelligence",
    "core.font_catalog",
    "core.font_installer",
    "core.templates.schema",
    "core.templates.registry",
    "core.templates.scene",
    "core.templates.fusion_compiler",
    "core.templates.motion_curves",
    "core.templates.motion_tokens",
    "core.templates.theme_tokens",
    "core.templates.bengali_engine",
    "core.templates.counter",
    "ui_qt.main_window",
    "ui_qt.resolve_worker",
    "ui_qt.styles",
    "ui_qt.theme",
    "ui_qt.tabs.workspace_tab",
    "ui_qt.tabs.templates_tab",
    "ui_qt.tabs.titles_tab",
    "ui_qt.tabs.auto_tab",
    "ui_qt.widgets.canvas_view",
    "ui_qt.widgets.convert_drawer",
    "ui_qt.widgets.motion_panel",
    "ui_qt.widgets.phone_canvas_view",
    "ui_qt.widgets.template_canvas_area",
]

a = Analysis(
    ["main.py"],
    pathex=[SPECPATH],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter", "matplotlib", "scipy", "numpy.testing"],
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=config.APP_NAME,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    name=config.APP_NAME,
)

if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name=f"{config.APP_NAME}.app",
        bundle_identifier="com.zabidalmuttaki.motionresolve",
        info_plist={
            "CFBundleShortVersionString": config.APP_VERSION,
            "CFBundleVersion": config.APP_VERSION,
            "NSHighResolutionCapable": True,
        },
    )
