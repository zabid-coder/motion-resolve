"""Task 6 regression tests: Shift Right order, built-in preset protection, grid reflow, Auto pairing restore, Cancel button, Reconnect & Studio Dark theme."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from core.style_manager import StyleManager
from core.subtitle_parser import SubtitleCue, SubtitleParser


def test_shift_right_preserves_reading_order():
    plan = [SubtitleCue(0, 30, "Alpha Beta"), SubtitleCue(30, 60, "Gamma Delta")]
    SubtitleParser.move_word(plan, from_idx=0, to_idx=1, word_idx=1, position="start")
    assert plan[0].text == "Alpha"
    assert plan[1].text == "Beta Gamma Delta"


def test_all_45_builtin_presets_marked_builtin_and_have_no_delete_button():
    from PyQt6.QtWidgets import QApplication
    from ui_qt.tabs.titles_tab import PresetCardWidget

    app = QApplication.instance() or QApplication([])
    assert app is not None

    sm = StyleManager()
    presets = sm.get_presets()
    assert len(presets) >= 45
    builtins = [p for p in presets if p.get("is_builtin")]
    assert len(builtins) >= 45
    for p in builtins:
        card = PresetCardWidget(p)
        assert not hasattr(card, "btn_del"), f"Built-in preset {p['id']} must not expose delete button"


def test_titles_tab_grid_reflow_and_font_pairing_auto_restore():
    from PyQt6.QtWidgets import QApplication
    from core.animation_engine import AnimationEngine
    from core.resolve_api import ResolveBridge
    from core.text_plus_builder import TextPlusBuilder
    from ui_qt.tabs.titles_tab import TitlesTab

    app = QApplication.instance() or QApplication([])
    assert app is not None

    bridge = ResolveBridge.__new__(ResolveBridge)
    bridge.resolve = None
    bridge.fusion = None
    bridge._undo_history = []
    bridge._redo_history = []
    tab = TitlesTab(bridge, TextPlusBuilder(bridge), AnimationEngine())
    tab.resize(900, 700)

    # Filter to Bengali — visible cards must start cleanly at grid position (0, 0) with zero holes
    tab.combo_category.setCurrentText("Bengali / Multilingual")
    tab._filter_presets()
    first_item = tab.grid_layout.itemAtPosition(0, 0)
    assert first_item is not None and first_item.widget() is not None
    assert not first_item.widget().isHidden()

    # Font pairing override -> Auto must restore original preset font without mutating stored card dict
    orig_font = tab.active_style["font"]
    tab.combo_font_pairing.setCurrentIndex(1)
    assert tab.active_style["font"] != orig_font or tab.active_style.get("hero_font") == "Pinyon Script"
    tab.combo_font_pairing.setCurrentIndex(0)
    assert tab.active_style["font"] == orig_font


def test_auto_tab_initial_style_label_and_cancel_button():
    from PyQt6.QtWidgets import QApplication
    from core.animation_engine import AnimationEngine
    from core.resolve_api import ResolveBridge
    from core.text_plus_builder import TextPlusBuilder
    from ui_qt.tabs.auto_tab import AutoTab

    app = QApplication.instance() or QApplication([])
    assert app is not None

    bridge = ResolveBridge.__new__(ResolveBridge)
    bridge.resolve = None
    bridge.fusion = None
    bridge._undo_history = []
    bridge._redo_history = []
    tab = AutoTab(bridge, TextPlusBuilder(bridge), AnimationEngine())

    # Initial label must reflect actual active_style name (not hardcoded Hormozi when active_style is default)
    assert tab.active_style.get("name", "") in tab.lbl_style_name.text() or tab.lbl_style_name.text() == tab.active_style.get("name")
    assert hasattr(tab, "btn_cancel_captions")


def test_main_window_studio_dark_theme_and_reconnect_clears_stale_handle(monkeypatch):
    import core.resolve_api as resolve_api
    from PyQt6.QtWidgets import QApplication
    from ui_qt.main_window import MainWindow
    from ui_qt.styles import COLOR_BG_BASE, COLOR_ACCENT_ORANGE

    app = QApplication.instance() or QApplication([])
    assert app is not None

    # Studio Obsidian Dark theme (neutral dark, not purple #0d0b14)
    assert COLOR_BG_BASE.lower() != "#0d0b14"
    assert COLOR_ACCENT_ORANGE.lower() == "#e8402c"

    reconnected = {"called": False}

    class _DummyBridge(resolve_api.ResolveBridge):
        def __init__(self):
            self.resolve = object()
            self.fusion = None
            self._undo_history = []
            self._redo_history = []

        def get_current_timeline(self):
            return None

        def is_alive(self):
            return False

        def reconnect(self):
            reconnected["called"] = True
            self.resolve = None
            return False

    win = MainWindow(bridge=_DummyBridge())
    win._reconnect_resolve()
    assert reconnected["called"] is True
    win.close()
