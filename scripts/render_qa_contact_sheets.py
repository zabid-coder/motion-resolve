"""
Render visual QA contact sheets for all 45 presets and all 73 templates directly
from Motion Resolve's real Qt preview engines (PresetPreviewCanvas & TemplateCanvasArea).

Outputs:
  docs/qa/contact-sheet-presets.jpg
  docs/qa/contact-sheet-templates.jpg
"""

import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont, QImage, QPainter, QPen
from PyQt6.QtWidgets import QApplication

from core.font_installer import register_app_fonts
from core.style_manager import StyleManager
from core.templates.registry import TemplateRegistry
from core.templates.theme_tokens import get_theme
from ui_qt.tabs.titles_tab import PresetPreviewCanvas
from ui_qt.widgets.template_canvas_area import TemplateCanvasArea


def render_presets_sheet(out_path: Path):
    sm = StyleManager()
    presets = sorted(sm.get_all_presets(), key=lambda p: p.get("id", ""))
    cols = 6
    cell_w, cell_h, label_h = 300, 140, 24
    rows = (len(presets) + cols - 1) // cols
    sheet = QImage(cols * cell_w, rows * (cell_h + label_h), QImage.Format.Format_RGB32)
    sheet.fill(QColor("#0B0C10"))

    painter = QPainter(sheet)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    lbl_font = QFont("JetBrains Mono", 9)

    for idx, preset in enumerate(presets):
        r, c = divmod(idx, cols)
        x0, y0 = c * cell_w, r * (cell_h + label_h)
        w = PresetPreviewCanvas(preset)
        w.resize(cell_w - 4, cell_h - 4)
        tile = QImage(cell_w - 4, cell_h - 4, QImage.Format.Format_ARGB32)
        tile.fill(QColor("#0D0E12"))
        w.render(tile)
        painter.drawImage(x0 + 2, y0 + 2, tile)
        painter.setPen(QPen(QColor("#23262E"), 1))
        painter.drawRect(x0, y0, cell_w - 1, cell_h + label_h - 1)
        painter.setFont(lbl_font)
        painter.setPen(QColor("#9CA3AF"))
        painter.drawText(x0 + 8, y0 + cell_h + 16, str(preset.get("id", "")))

    painter.end()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(str(out_path), "JPG", 90)
    print(f"Saved {out_path} ({len(presets)} presets, {sheet.width()}x{sheet.height()})")


def render_templates_sheet(out_path: Path):
    reg = TemplateRegistry()
    templates = sorted(reg.get_all(), key=lambda t: t.id)
    cols = 6
    cell_w, cell_h, label_h = 432, 244, 24
    rows = (len(templates) + cols - 1) // cols
    sheet = QImage(cols * cell_w, rows * (cell_h + label_h), QImage.Format.Format_RGB32)
    sheet.fill(QColor("#0B0C10"))

    theme = get_theme("swiss_vermilion")
    painter = QPainter(sheet)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    lbl_font = QFont("JetBrains Mono", 9)

    for idx, tpl in enumerate(templates):
        r, c = divmod(idx, cols)
        x0, y0 = c * cell_w, r * (cell_h + label_h)
        canvas = TemplateCanvasArea()
        canvas.setMinimumHeight(cell_h - 4)
        canvas.resize(cell_w - 4, cell_h - 4)
        # Render at peak hold frame (~50% of duration) so full design is clearly visible
        hold_t = max(float(tpl.in_duration) + 0.25, float(tpl.duration_default) * 0.50)
        canvas.set_state(tpl, {}, theme, hold_t)
        tile = QImage(cell_w - 4, cell_h - 4, QImage.Format.Format_ARGB32)
        tile.fill(QColor("#0D0E12"))
        canvas.render(tile)
        painter.drawImage(x0 + 2, y0 + 2, tile)
        painter.setPen(QPen(QColor("#23262E"), 1))
        painter.drawRect(x0, y0, cell_w - 1, cell_h + label_h - 1)
        painter.setFont(lbl_font)
        painter.setPen(QColor("#9CA3AF"))
        painter.drawText(x0 + 8, y0 + cell_h + 16, tpl.id)

    painter.end()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(str(out_path), "JPG", 90)
    print(f"Saved {out_path} ({len(templates)} templates, {sheet.width()}x{sheet.height()})")


def main():
    app = QApplication.instance() or QApplication([])
    register_app_fonts()
    render_presets_sheet(ROOT / "docs" / "qa" / "contact-sheet-presets.jpg")
    render_templates_sheet(ROOT / "docs" / "qa" / "contact-sheet-templates.jpg")
    assert app is not None


if __name__ == "__main__":
    main()
