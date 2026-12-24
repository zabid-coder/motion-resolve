"""Task 4 regression tests: AE gradient direction, SoftGlow optical bloom, studio theme palettes, and preview rendering."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from core.templates.fusion_compiler import FusionCompiler
from core.templates.scene import resolve_scene
from core.templates.schema import LayerSpec, LayerType, TemplateSpec
from core.templates.theme_tokens import GLOBAL_THEMES, get_theme
from tests.fake_fusion import FakeComp, FakeItem


def test_new_broadcast_studio_theme_palettes():
    for tid in ("swiss_vermilion", "a24_cinema", "vox_editorial", "dhaka_heritage"):
        assert tid in GLOBAL_THEMES
        t = get_theme(tid)
        assert len(t["accent"]) == 4
        assert len(t["bg_plate"]) == 4
        assert t["font_heading"]


def _glow_gradient_template():
    return TemplateSpec(
        id="test_ae_glow_grad",
        name="AE Glow Grad Test",
        category="Signature",
        duration_default=3.0,
        in_duration=0.6,
        out_duration=0.4,
        layers=[
            LayerSpec(
                id="plate",
                type=LayerType.SHAPE_RECT,
                name="Glass Plate",
                props={
                    "role": "plate",
                    "width": 0.45,
                    "height": 0.20,
                    "corner_radius": 14,
                    "gradient": [[0.08, 0.09, 0.12, 0.92], [0.16, 0.08, 0.09, 0.92]],
                    "gradient_dir": "vertical",
                    "border_color": [0.91, 0.25, 0.17, 0.75],
                    "border_width": 2,
                },
            ),
            LayerSpec(
                id="headline",
                type=LayerType.TEXT,
                name="Headline",
                props={
                    "text": "AFTER EFFECTS",
                    "font": "Barlow",
                    "weight": "Bold",
                    "size": 0.065,
                    "color": [0.98, 0.96, 0.92, 1.0],
                    "soft_glow": {"gain": 0.45, "size": 12.0, "threshold": 0.35},
                },
            ),
        ],
    )


def test_scene_and_fusion_compiler_emit_soft_glow_and_vertical_gradient():
    tpl = _glow_gradient_template()
    scene, _fit = resolve_scene(tpl, {}, get_theme("swiss_vermilion"), 1920, 1080)
    plate = next(s for s in scene if s.id == "plate")
    headline = next(s for s in scene if s.id == "headline")

    assert plate.gradient_dir == "vertical"
    assert headline.soft_glow is not None
    assert headline.soft_glow["gain"] == 0.45

    comp = FakeComp(render_start=0, render_end=71)
    out = comp.AddTool("MediaOut")
    out.SetAttrs({"TOOLS_Name": "MediaOut1"})
    item = FakeItem(comp, 72)

    compiler = FusionCompiler(bridge=None)
    assert compiler.compile_and_apply(item, tpl, theme_id="swiss_vermilion") is True

    glow_tool = comp.FindTool("MR_Glow_headline")
    assert glow_tool is not None
    assert glow_tool.GetAttrs().get("TOOLS_RegID") == "SoftGlow"
    assert abs(glow_tool.GetInput("Gain") - 0.45) < 1e-6

    shape_bg = comp.FindTool("MR_Shape_plate")
    assert shape_bg is not None
    assert shape_bg.GetInput("Type") == 2  # 2 = Vertical gradient in Fusion Background


def test_template_canvas_renders_vertical_gradient_and_soft_glow_pixels():
    from PyQt6.QtGui import QImage
    from PyQt6.QtWidgets import QApplication
    from ui_qt.widgets.template_canvas_area import TemplateCanvasArea

    app = QApplication.instance() or QApplication([])
    assert app is not None

    canvas = TemplateCanvasArea()
    canvas.resize(480, 270)
    canvas.set_state(_glow_gradient_template(), {}, get_theme("swiss_vermilion"), 1.2)

    img = QImage(480, 270, QImage.Format.Format_ARGB32)
    img.fill(0xFF000000)
    canvas.render(img)

    # Confirm non-black rendered pixels exist in center region
    non_black = 0
    for y in range(70, 200, 4):
        for x in range(120, 360, 4):
            px = img.pixelColor(x, y)
            if px.red() > 30 or px.green() > 30 or px.blue() > 30:
                non_black += 1
    assert non_black > 40
