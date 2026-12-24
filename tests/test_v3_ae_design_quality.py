"""Task 5 design-quality gate tests: After Effects-grade typography, color luminance, spacing, Bengali craft, and broadcast template presence."""

import glob
import json
import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = Path(__file__).resolve().parent.parent

BUNDLED_FAMILIES = {
    "Syne",
    "Barlow",
    "Playfair Display",
    "DM Serif Display",
    "Pinyon Script",
    "JetBrains Mono",
    "Hind Siliguri",
    "Noto Sans Bengali",
}


def _all_preset_files():
    return sorted(glob.glob(str(ROOT / "data" / "styles" / "*.json")))


def test_all_45_presets_have_clean_kerning_and_cross_platform_fonts():
    files = _all_preset_files()
    assert len(files) >= 45
    bad_spacing = []
    non_bundled = []
    for path in files:
        d = json.loads(Path(path).read_text(encoding="utf-8"))
        pid = Path(path).stem
        cs = float(d.get("character_spacing", 1.0))
        if cs < 0.98:
            bad_spacing.append((pid, cs))
        if d.get("font") not in BUNDLED_FAMILIES:
            non_bundled.append((pid, d.get("font")))
    assert not bad_spacing, f"Crushed letter spacing presets: {bad_spacing}"
    assert not non_bundled, f"Presets not using cross-platform bundled OFL fonts: {non_bundled}"


def test_all_5_bengali_presets_use_bundled_bengali_fonts_and_safe_motion():
    bn_presets = [
        "bengali_editorial_sub",
        "bengali_pro_doc",
        "bengali_speaker_plate",
        "bengali_viral_vlogger",
        "ink_wash_bengali",
    ]
    for pid in bn_presets:
        d = json.loads((ROOT / "data" / "styles" / f"{pid}.json").read_text(encoding="utf-8"))
        assert d.get("font") in ("Hind Siliguri", "Noto Sans Bengali"), f"{pid} font={d.get('font')}"
        assert d.get("animation_in") not in ("char_cascade", "char_pop", "char_blur", "write_on")
        assert float(d.get("size", 0.0)) >= 0.072


def test_all_5_gradient_presets_render_vibrant_non_black_preview_pixels():
    from PyQt6.QtGui import QImage
    from PyQt6.QtWidgets import QApplication
    from ui_qt.tabs.titles_tab import PresetPreviewCanvas

    app = QApplication.instance() or QApplication([])
    assert app is not None

    for pid in (
        "aurora_gradient_hero",
        "gold_leaf_luxury",
        "holo_prism_shine",
        "liquid_chrome_y2k",
        "sunset_vaporwave",
    ):
        d = json.loads((ROOT / "data" / "styles" / f"{pid}.json").read_text(encoding="utf-8"))
        assert d.get("gradient_overlay"), f"{pid} missing gradient_overlay"
        widget = PresetPreviewCanvas(d)
        widget.resize(260, 110)
        img = QImage(260, 110, QImage.Format.Format_ARGB32)
        img.fill(0xFF0A0B0E)
        widget.render(img)
        bright_pixels = 0
        for y in range(15, 95, 2):
            for x in range(15, 245, 2):
                c = img.pixelColor(x, y)
                if max(c.red(), c.green(), c.blue()) >= 140:
                    bright_pixels += 1
        assert bright_pixels >= 25, f"{pid} rendered dim/invisible preview ({bright_pixels} bright px)"


def test_all_73_templates_have_broadcast_presence_and_cross_platform_fonts():
    from core.templates.registry import TemplateRegistry

    reg = TemplateRegistry()
    templates = reg.get_all()
    assert len(templates) >= 73

    tiny_primary = []
    ae_enriched_signature = 0
    for tpl in templates:
        text_layers = [l for l in tpl.layers if str(getattr(l.type, "value", l.type)) == "text"]
        assert text_layers, f"{tpl.id} has no text layers"
        max_size = max(float((l.props or {}).get("size", 0.04)) for l in text_layers)
        if max_size < 0.040:
            tiny_primary.append((tpl.id, max_size))

        if tpl.id.startswith(("sig_", "trend_")):
            has_ae_primitive = any(
                (l.props or {}).get("gradient")
                or (l.props or {}).get("soft_glow")
                or (l.props or {}).get("border_color")
                or (l.props or {}).get("clip")
                or (l.props or {}).get("stagger")
                or any(
                    str(getattr(kf.easing, "value", kf.easing)) in ("aeWhipOut", "aeWhipIn", "aeCinemaDrift", "aeEditorialSnap")
                    or tr.phase == "hold"
                    for tr in (l.motion_tracks or [])
                    for kf in (tr.keyframes or [])
                )
                for l in tpl.layers
            )
            if has_ae_primitive:
                ae_enriched_signature += 1

    assert not tiny_primary, f"Templates with microscopic primary typography (<0.040): {tiny_primary}"
    assert ae_enriched_signature >= 19, f"Expected all 19 Signature+Trend templates AE-enriched, got {ae_enriched_signature}"
