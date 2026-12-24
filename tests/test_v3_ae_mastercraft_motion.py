"""Mastercraft AE motion & design tests: AE Speed-Graph curves, living hold drift, 180-deg Fusion motion blur, 60fps preview, restraint, and animated preset cards."""

import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from core.templates.fusion_compiler import FusionCompiler
from core.templates.motion_curves import BEZIER_TOKENS, cubic_bezier, layer_channel_plan, plan_timing
from core.templates.schema import EasingToken, KeyframeSpec, LayerSpec, LayerType, MotionTrackSpec, TemplateSpec
from tests.fake_fusion import FakeComp, FakeItem

ROOT = Path(__file__).resolve().parent.parent


def test_ae_speed_graph_curves_exist_and_have_asymmetric_whip_physics():
    for tok in ("aeWhipOut", "aeWhipIn", "aeCinemaDrift", "aeEditorialSnap"):
        assert tok in BEZIER_TOKENS
        assert EasingToken(tok).value == tok

    # aeWhipOut: explosive whip into long silky settle (>= 0.88 by 25% progress)
    assert cubic_bezier("aeWhipOut", 0.25) >= 0.88
    assert abs(cubic_bezier("aeWhipOut", 1.0) - 1.0) < 1e-6

    # aeWhipIn: holds cleanly then whips out fast (<= 0.08 at 50% progress)
    assert cubic_bezier("aeWhipIn", 0.50) <= 0.08
    assert abs(cubic_bezier("aeWhipIn", 1.0) - 1.0) < 1e-6

    # aeEditorialSnap: controlled tight 2-5% overshoot, never wild cartoon bounce
    peak = max(cubic_bezier("aeEditorialSnap", i / 100.0) for i in range(101))
    assert 1.01 <= peak <= 1.06


def test_hold_phase_tracks_produce_living_motion_and_180_motion_blur():
    tpl = TemplateSpec(
        id="test_hold_blur",
        name="Living Hold + Motion Blur",
        category="Signature",
        duration_default=4.0,
        in_duration=0.6,
        out_duration=0.35,
        layers=[
            LayerSpec(
                id="title",
                type=LayerType.TEXT,
                name="Title",
                props={"text": "CINEMA CRAFT", "font": "Playfair Display", "size": 0.065},
                motion_tracks=[
                    MotionTrackSpec(
                        property="opacity",
                        phase="in",
                        keyframes=[KeyframeSpec(0.0, 0.0, EasingToken.LINEAR), KeyframeSpec(0.3, 1.0, EasingToken.AE_WHIP_OUT)],
                    ),
                    MotionTrackSpec(
                        property="translate_y",
                        phase="in",
                        keyframes=[KeyframeSpec(0.0, -0.08, EasingToken.AE_WHIP_OUT), KeyframeSpec(0.6, 0.0, EasingToken.AE_WHIP_OUT)],
                    ),
                    MotionTrackSpec(
                        property="scale",
                        phase="hold",
                        keyframes=[KeyframeSpec(0.0, 1.0, EasingToken.LINEAR), KeyframeSpec(1.0, 1.032, EasingToken.LINEAR)],
                    ),
                    MotionTrackSpec(
                        property="opacity",
                        phase="out",
                        keyframes=[KeyframeSpec(0.0, 1.0, EasingToken.AE_WHIP_IN), KeyframeSpec(0.35, 0.0, EasingToken.AE_WHIP_IN)],
                    ),
                ],
            )
        ],
    )

    timing = plan_timing(tpl, 119, 30.0, 1.0)
    plan = layer_channel_plan(tpl.layers[0], timing)
    assert "scale" in plan and len(plan["scale"]) >= 2
    assert abs(plan["scale"][0][1] - 1.0) < 1e-5
    assert abs(plan["scale"][-1][1] - 1.032) < 1e-5
    assert plan["scale"][-1][0] > plan["scale"][0][0]

    comp = FakeComp(render_start=0, render_end=119)
    out = comp.AddTool("MediaOut")
    out.SetAttrs({"TOOLS_Name": "MediaOut1"})
    item = FakeItem(comp, 120)

    assert FusionCompiler(bridge=None).compile_and_apply(item, tpl) is True
    xf = comp.FindTool("MR_XF_title")
    assert xf is not None
    assert xf.GetInput("MotionBlur") == 1
    assert xf.GetInput("ShutterAngle") == 180.0


def test_60fps_preview_and_no_missing_apple_system_font_stall():
    from ui_qt.widgets.template_canvas_area import TemplateCanvasArea
    from ui_qt.styles import GLOBAL_QSS

    assert TemplateCanvasArea.PREVIEW_FPS == 60.0
    assert "-apple-system" not in GLOBAL_QSS


def test_clean_editorial_and_documentary_templates_have_zero_blanket_glow():
    from core.templates.registry import TemplateRegistry

    reg = TemplateRegistry()
    for tid in ("sig_editorial_lower_third", "sig_doc_locator", "sig_cinematic_title", "doc_interviewee_rule", "min_single_line"):
        tpl = reg.get_template(tid)
        assert tpl is not None
        for layer in tpl.layers:
            assert not (layer.props or {}).get("soft_glow"), f"Clean template {tid} must not have tacky blanket soft_glow"


def test_preset_preview_canvas_supports_live_motion_preview():
    from PyQt6.QtWidgets import QApplication
    from ui_qt.tabs.titles_tab import PresetPreviewCanvas

    app = QApplication.instance() or QApplication([])
    assert app is not None

    canvas = PresetPreviewCanvas({"name": "Test", "text": "HELLO\nWORLD", "animation_in": "zoom_punch", "animation_out": "scale_out"})
    assert hasattr(canvas, "start_preview_animation")
    assert hasattr(canvas, "stop_preview_animation")
    canvas.start_preview_animation()
    assert canvas._is_animating is True
    canvas.stop_preview_animation()
    assert canvas._is_animating is False


def test_font_catalog_resolves_bundled_studio_fonts_even_without_gui():
    from core.font_catalog import _discover_system_fonts

    discovered = _discover_system_fonts()
    for fam in ("Syne", "Barlow", "Playfair Display", "DM Serif Display", "JetBrains Mono", "Hind Siliguri", "Noto Sans Bengali"):
        assert fam in discovered
