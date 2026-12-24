"""Task 3 regression tests: 9:16 scaling, line spacing, gradient shading, Opacity4, MediaOut, Bengali follower guard, hold easing."""

from core.animation_engine import AnimationEngine
from core.templates.fusion_compiler import FusionCompiler
from core.templates.motion_curves import fusion_keyframes
from core.templates.motion_tokens import FUSION_SPLINE_HANDLES
from core.templates.motion_curves import BEZIER_TOKENS
from core.text_plus_builder import TextPlusBuilder
from tests.fake_fusion import FakeComp, FakeItem


class _VerticalBridge:
    def get_timeline_resolution(self):
        return (1080, 1920)


def _make_item_with_text(text="Hello World"):
    comp = FakeComp(render_start=0, render_end=95)
    tp = comp.AddTool("TextPlus")
    tp.SetAttrs({"TOOLS_Name": "Template"})
    tp.SetInput("StyledText", text)
    out = comp.AddTool("MediaOut")
    out.SetAttrs({"TOOLS_Name": "MediaOut1"})
    out.Input.ConnectTo(tp.Output)
    return FakeItem(comp, 96), comp, tp


def test_9_16_extract_and_reapply_does_not_compound_size():
    item, _comp, tp = _make_item_with_text("VERTICAL TEST")
    builder = TextPlusBuilder(bridge=_VerticalBridge())

    builder.apply_style(item, {"size": 0.08, "text": "VERTICAL TEST"})
    first_size = tp.GetInput("Size")
    assert abs(first_size - 0.08 * 1.35) < 1e-6

    # Simulate 3 Undo / Redo / Duplicate cycles
    for _ in range(3):
        extracted = builder.extract_style_from_clip(item)
        assert abs(extracted["size"] - 0.08) < 1e-4
        builder.apply_style(item, extracted)
        assert abs(tp.GetInput("Size") - first_size) < 1e-4


def test_line_spacing_multiplier_above_1_40_never_collapses():
    item, _comp, tp = _make_item_with_text("LINE ONE\nLINE TWO")
    builder = TextPlusBuilder()

    builder.apply_style(item, {"line_spacing_multiplier": 1.65, "text": "LINE ONE\nLINE TWO"})
    assert abs(tp.GetInput("LineSpacingClone") - 1.65) < 1e-6

    builder.apply_style(item, {"line_spacing_multiplier": 2.20, "text": "LINE ONE\nLINE TWO"})
    assert abs(tp.GetInput("LineSpacingClone") - 2.20) < 1e-6


def test_gradient_overlay_applies_text_plus_gradient_shading():
    item, _comp, tp = _make_item_with_text("GRADIENT HERO")
    builder = TextPlusBuilder()
    style = {
        "text": "GRADIENT HERO",
        "color": [0.9, 0.9, 1.0, 1.0],
        "gradient_overlay": {
            "angle": 35,
            "stops": [
                {"pos": 0.0, "color": [0.22, 0.74, 0.97, 1.0]},
                {"pos": 1.0, "color": [0.93, 0.28, 0.60, 1.0]},
            ],
        },
    }
    assert builder.apply_style(item, style) is True
    assert tp.GetInput("Type1") == 2
    assert tp.GetInput("MappingAngle1") == 35.0
    grad = tp.GetInput("Gradient1")
    assert isinstance(grad, dict) and "Colors" in grad and len(grad["Colors"]) >= 2


def test_translucent_box_opacity4_extract_and_paste_roundtrip():
    item1, _comp1, tp1 = _make_item_with_text("SOURCE")
    item2, _comp2, tp2 = _make_item_with_text("TARGET")
    builder = TextPlusBuilder()

    builder.apply_style(
        item1,
        {
            "text": "SOURCE",
            "box_enabled": True,
            "box_color": [0.1, 0.2, 0.3, 0.42],
        },
    )
    extracted = builder.extract_style_from_clip(item1)
    assert abs(extracted["box_color"][3] - 0.42) < 1e-4

    assert builder.copy_clip_attributes(item1) is True
    assert builder.paste_clip_attributes([item2], scope="look") == 1
    assert abs(tp2.GetInput("Opacity4") - 0.42) < 1e-4


def test_bengali_text_blocks_styled_text_follower_in_animation_engine():
    item, comp, tp = _make_item_with_text("বাংলা শিরোনাম")
    anim = AnimationEngine()
    ok = anim.apply_motion_preset(item, effect_in="char_cascade", effect_out="fade_out", options={"duration": 10})
    assert ok is True
    # Must NOT attach StyledTextFollower to Bengali text (protects conjuncts/matras)
    connected = tp.StyledText.GetConnectedOutput()
    if connected is not None:
        assert connected.GetTool().GetAttrs().get("TOOLS_RegID") != "StyledTextFollower"


def test_hold_easing_step_and_motion_tokens_unified():
    table = fusion_keyframes([(0.0, 0.0, "hold"), (10.0, 1.0, "linear")])
    assert table[0.0].get("Flags", {}).get("StepIn") is True or (
        table[0.0]["RH"][1] == 0.0 and table[0.0]["RH"][2] == 0.0 and table[10.0]["LH"][2] == -1.0
    )
    # Motion tokens handles must agree with single-source BEZIER_TOKENS
    for key in ("expoOut", "quartInOut", "cubicIn", "softSpring", "linear"):
        assert FUSION_SPLINE_HANDLES[key] == BEZIER_TOKENS[key]


def test_text_plus_builder_uses_mediaout_not_mediaoutput():
    from pathlib import Path

    src = (Path(__file__).resolve().parent.parent / "core" / "text_plus_builder.py").read_text(encoding="utf-8")
    assert '"MediaOutput"' not in src
