# tests/test_theme_tokens.py
import os
import sys
import unittest
from unittest.mock import MagicMock

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PyQt6.QtWidgets import QApplication

from ui_qt.styles import (
    COLOR_BG_BASE, COLOR_SURFACE_CARD, COLOR_SURFACE_ELEVATED,
    COLOR_BORDER_SUBTLE, COLOR_BORDER_CARD,
    COLOR_ACCENT_ORANGE, COLOR_ACCENT_HOVER, COLOR_ACCENT_ACTIVE,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_TEXT_MUTED,
    STYLE_PILL_ACTIVE, STYLE_PILL_INACTIVE, STYLE_DRAWER_CONTAINER,
    STYLE_OBSIDIAN_SHEET, STYLE_CANVAS_VIEWPORT, MAIN_STYLE,
    STYLE_EFFECT_ACTIVE, STYLE_EFFECT_NORMAL, STYLE_BTN_AUTO
)


class TestThemeTokens(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance()
        if not cls.app:
            cls.app = QApplication(sys.argv)

    def test_easymotion_exact_color_palette(self):
        self.assertEqual(COLOR_BG_BASE.lower(), "#111215")
        self.assertEqual(COLOR_SURFACE_CARD.lower(), "#181a1f")
        self.assertEqual(COLOR_SURFACE_ELEVATED.lower(), "#20232a")
        self.assertEqual(COLOR_BORDER_SUBTLE.lower(), "#2a2e37")
        self.assertEqual(COLOR_BORDER_CARD.lower(), "#23262e")
        self.assertEqual(COLOR_ACCENT_ORANGE.lower(), "#e8402c")
        self.assertEqual(COLOR_ACCENT_HOVER.lower(), "#ff543f")
        self.assertEqual(COLOR_ACCENT_ACTIVE.lower(), "#c62e1c")
        self.assertEqual(COLOR_TEXT_PRIMARY.lower(), "#f3f4f6")
        self.assertEqual(COLOR_TEXT_SECONDARY.lower(), "#9ca3af")
        self.assertEqual(COLOR_TEXT_MUTED.lower(), "#6b7280")

    def test_pill_stylesheets_contain_palette(self):
        self.assertIn(COLOR_ACCENT_ORANGE, STYLE_PILL_ACTIVE)
        self.assertIn(COLOR_ACCENT_HOVER, STYLE_PILL_ACTIVE)
        self.assertIn(COLOR_SURFACE_CARD, STYLE_PILL_INACTIVE)
        self.assertIn(COLOR_BORDER_SUBTLE, STYLE_PILL_INACTIVE)
        self.assertIn(COLOR_TEXT_SECONDARY, STYLE_PILL_INACTIVE)
        self.assertIn(f"border: 1.5px solid {COLOR_ACCENT_ORANGE}", STYLE_DRAWER_CONTAINER)
        self.assertIn(COLOR_SURFACE_CARD, STYLE_DRAWER_CONTAINER)

    def test_main_style_and_obsidian_sheet(self):
        self.assertIn(COLOR_BG_BASE, MAIN_STYLE)
        self.assertIn(COLOR_SURFACE_CARD, MAIN_STYLE)
        self.assertIn(COLOR_BORDER_SUBTLE, MAIN_STYLE)
        self.assertIn(COLOR_TEXT_PRIMARY, MAIN_STYLE)
        self.assertEqual(MAIN_STYLE, STYLE_OBSIDIAN_SHEET)

    def test_effect_active_and_auto_button(self):
        self.assertIn(COLOR_ACCENT_ORANGE, STYLE_EFFECT_ACTIVE)
        self.assertIn("#ffffff", STYLE_EFFECT_ACTIVE)
        self.assertIn(COLOR_SURFACE_CARD, STYLE_BTN_AUTO)
        self.assertIn(f"1.5px solid {COLOR_ACCENT_ORANGE}", STYLE_BTN_AUTO)

    def test_canvas_viewport_style(self):
        self.assertIn("#000000", STYLE_CANVAS_VIEWPORT)
        self.assertIn(COLOR_BORDER_SUBTLE, STYLE_CANVAS_VIEWPORT)

    def test_convert_drawer_styling(self):
        from ui_qt.widgets.convert_drawer import ConvertCaptionsDrawer
        drawer = ConvertCaptionsDrawer()
        self.assertEqual(drawer.styleSheet(), STYLE_DRAWER_CONTAINER)
        self.assertIn("#ff5500", drawer.btn_convert.styleSheet())
        self.assertIn("#ff6a1a", drawer.btn_convert.styleSheet())

    def test_phone_canvas_view_styling(self):
        from ui_qt.widgets.phone_canvas_view import PhoneCanvasView
        canvas = PhoneCanvasView()
        self.assertIn("#000000", canvas.canvas_area.styleSheet())
        self.assertIn("#26203a", canvas.canvas_area.styleSheet())
        self.assertIn("16px", canvas.canvas_area.styleSheet())
        self.assertIn("#f3f1fa", canvas.lbl_zoom.styleSheet())

    def test_workspace_tab_segmented_buttons_and_snap_toggle(self):
        from ui_qt.tabs.workspace_tab import WorkspaceTab
        mock_bridge = MagicMock()
        mock_builder = MagicMock()
        mock_anim = MagicMock()
        tab = WorkspaceTab(mock_bridge, mock_builder, mock_anim)

        # Initial states
        self.assertEqual(tab.btn_mode_playhead.styleSheet(), STYLE_PILL_ACTIVE)
        self.assertEqual(tab.btn_mode_inout.styleSheet(), STYLE_PILL_INACTIVE)
        self.assertEqual(tab.btn_snap_to_cut.styleSheet(), STYLE_PILL_INACTIVE)

        # Switch to In/Out mode
        tab.btn_mode_inout.click()
        self.assertEqual(tab.btn_mode_inout.styleSheet(), STYLE_PILL_ACTIVE)
        self.assertEqual(tab.btn_mode_playhead.styleSheet(), STYLE_PILL_INACTIVE)

        # Toggle Snap to Cut
        tab.btn_snap_to_cut.setChecked(True)
        tab._toggle_snap_to_cut()
        self.assertEqual(tab.btn_snap_to_cut.styleSheet(), STYLE_PILL_ACTIVE)

        tab.btn_snap_to_cut.setChecked(False)
        tab._toggle_snap_to_cut()
        self.assertEqual(tab.btn_snap_to_cut.styleSheet(), STYLE_PILL_INACTIVE)

    def test_motion_panel_pills_and_effects(self):
        from ui_qt.widgets.motion_panel import MotionEffectsControllerWidget
        panel = MotionEffectsControllerWidget()

        # D-pad mode pills
        self.assertEqual(panel.btn_in_slide.styleSheet(), STYLE_PILL_ACTIVE)
        self.assertEqual(panel.btn_in_bounce.styleSheet(), STYLE_PILL_INACTIVE)

        # Effect active styling glowing studio accent
        panel._toggle_effect("shake")
        self.assertTrue(panel.shake_enabled)
        self.assertIn(COLOR_ACCENT_ORANGE, panel.btn_shake.styleSheet())
        self.assertIn("#ffffff", panel.btn_shake.styleSheet())

        # Auto button styling
        self.assertEqual(panel.btn_auto.styleSheet(), STYLE_BTN_AUTO)


if __name__ == "__main__":
    unittest.main()
