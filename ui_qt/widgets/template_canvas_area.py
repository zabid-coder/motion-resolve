"""
Motion Resolve - Template Canvas Area (PyQt6)
Renders declarative typography template layers with 60fps scrubbable timeline,
playback phase lifecycle (Entrance 0.0-0.35, Hold 0.35-0.75, Exit 0.75-1.0),
and live dynamic layer transformations.
"""

from typing import Dict, Any, Optional
from PyQt6.QtWidgets import QFrame
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QPainter, QColor, QFont, QPen, QBrush, QFontMetricsF

from core.templates.schema import TemplateSpec, LayerType, ParameterType
from core.templates.motion_tokens import evaluate_easing
from core.templates.theme_tokens import get_theme
from core.templates.bengali_engine import (
    contains_bengali, get_optical_scale, to_bengali_numerals
)


class TemplateCanvasArea(QFrame):
    """Drawing area for animated template layers at playback phase (0.0 - 1.0) or time t."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(240)
        self.setStyleSheet("""
            QFrame {
                background-color: #0D0E12;
                border: 1px solid #2A2E37;
                border-radius: 10px;
            }
        """)
        self.template: Optional[TemplateSpec] = None
        self.params: Dict[str, Any] = {}
        self.theme: Dict[str, Any] = get_theme("mono")
        self.current_time: float = 0.8
        self.playback_phase: float = 0.0
        self.last_mask_rect: Optional[QRectF] = None
        self.last_text_dy: float = 0.0

    def set_playback_phase(self, phase: float):
        """Set normalized playback phase in range [0.0, 1.0] and update canvas."""
        self.playback_phase = max(0.0, min(1.0, float(phase)))
        total_dur = max(0.1, self.template.duration_default if self.template else 3.0)
        in_dur = max(0.1, self.template.in_duration if self.template else 0.5)
        out_dur = max(0.1, self.template.out_duration if self.template else 0.5)
        hold_end = max(in_dur, total_dur - out_dur)

        if self.playback_phase <= 0.35:
            self.current_time = (self.playback_phase / 0.35) * in_dur
        elif self.playback_phase >= 0.75:
            p = (self.playback_phase - 0.75) / 0.25
            self.current_time = hold_end + p * out_dur
        else:
            p = (self.playback_phase - 0.35) / 0.40
            self.current_time = in_dur + p * max(0.01, hold_end - in_dur)
        self.update()

    def set_state(self, template: Optional[TemplateSpec], params: Dict[str, Any], theme: Dict[str, Any], t_sec: float):
        """Update template, params, theme, and time, calculating matching playback_phase."""
        self.template = template
        self.params = params
        self.theme = theme
        self.current_time = float(t_sec)

        total_dur = max(0.1, template.duration_default if template else 3.0)
        in_dur = max(0.1, template.in_duration if template else 0.5)
        out_dur = max(0.1, template.out_duration if template else 0.5)
        hold_end = max(in_dur, total_dur - out_dur)

        if self.current_time <= in_dur:
            progress = max(0.0, min(1.0, self.current_time / in_dur))
            self.playback_phase = progress * 0.35
        elif self.current_time >= hold_end:
            progress = max(0.0, min(1.0, (self.current_time - hold_end) / out_dur))
            self.playback_phase = 0.75 + progress * 0.25
        else:
            span = max(0.01, hold_end - in_dur)
            progress = max(0.0, min(1.0, (self.current_time - in_dur) / span))
            self.playback_phase = 0.35 + progress * 0.40

        self.playback_phase = max(0.0, min(1.0, self.playback_phase))
        self.update()

    # ------------------------------------------------------------------
    # WYSIWYG rendering: 60fps real-time preview with velocity-driven
    # directional motion blur matching Fusion's 180-degree shutter.
    # ------------------------------------------------------------------
    PREVIEW_FPS = 60.0

    def _preview_timing(self):
        from core.templates.motion_curves import plan_timing
        fps = self.PREVIEW_FPS
        total = max(0.5, float(getattr(self.template, "duration_default", 3.0) or 3.0))
        return plan_timing(self.template, int(round(total * fps)) - 1, fps, 1.0)

    @staticmethod
    def _qcolor(rgba, opacity=1.0):
        c = (list(rgba) + [1.0] * 4)[:4]
        return QColor(*(int(max(0.0, min(1.0, float(v))) * 255) for v in c[:3]),
                      int(max(0.0, min(1.0, float(c[3]) * opacity)) * 255))

    def paintEvent(self, event):
        QFrame.paintEvent(self, event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        w, h = float(self.width()), float(self.height())
        self.last_text_dy = 0.0

        if self.params.get("preview_guides", False):
            pen_guide = QPen(QColor(255, 255, 255, 38), 1, Qt.PenStyle.DashLine)
            painter.setPen(pen_guide)
            painter.drawLine(int(w * 0.5), 0, int(w * 0.5), int(h))
            painter.drawLine(0, int(h * 0.5), int(w), int(h * 0.5))

        if not self.template:
            painter.setPen(QColor("#5d5677"))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Select a template to preview")
            return

        from core.templates.scene import resolve_scene, resolve_params
        from core.templates.motion_curves import layer_channel_plan, evaluate_keys
        from core.font_catalog import resolve_available_font, infer_font_purpose

        def font_resolver(requested, purpose):
            p = purpose if purpose == "bengali" else infer_font_purpose(requested, purpose)
            return resolve_available_font(requested, p)

        params = resolve_params(self.template, self.params)
        scene, fit = resolve_scene(self.template, params, self.theme or {}, int(w), int(h), font_resolver)
        self._last_fit = fit
        timing = self._preview_timing()
        frame = max(0.0, min(timing["last_frame"], float(self.current_time) * self.PREVIEW_FPS))
        if not params.get("plate_enabled", True):
            scene = [l for l in scene if not l.is_plate]

        def ch(plan, name, rest):
            keys = plan.get(name)
            return evaluate_keys(keys, frame, rest) if keys else rest

        self.last_mask_rect = None
        ordered = sorted(scene, key=lambda l: (0 if l.is_plate else 1, l.index))
        for sl in ordered:
            if sl.kind == "shape" and sl.text_box:
                continue
            plan = layer_channel_plan(sl.spec, timing, 1.0)
            opacity = ch(plan, "opacity", 1.0)
            dx = fit.dx(ch(plan, "translate_x", 0.0)) * w
            dy = fit.dy(ch(plan, "translate_y", 0.0)) * h
            # Instantaneous velocity for subtle 180-deg shutter motion-blur feel in preview
            prev_f = max(0.0, frame - 1.0)
            prev_dx = fit.dx(evaluate_keys(plan["translate_x"], prev_f, 0.0) if plan.get("translate_x") else 0.0) * w
            prev_dy = fit.dy(evaluate_keys(plan["translate_y"], prev_f, 0.0) if plan.get("translate_y") else 0.0) * h
            vx, vy = (dx - prev_dx), (dy - prev_dy)
            speed_px = (vx * vx + vy * vy) ** 0.5
            if sl.kind == "text":
                self.last_text_dy = max(self.last_text_dy, abs(dy), abs(dx))
            if sl.clip and self.last_mask_rect is None:
                band = (sl.line_h * 1.18 if sl.kind == "text" else sl.height * 1.02) * h
                self.last_mask_rect = QRectF(0.0, (1.0 - sl.cy) * h - band / 2.0, w, band)
            if opacity <= 0.001:
                continue
            scale = ch(plan, "scale", 1.0)
            painter.save()
            if sl.clip:
                band_h = (sl.line_h * 1.18 if sl.kind == "text" else sl.height * 1.02) * h
                clip_rect = QRectF(0.0, (1.0 - sl.cy) * h - band_h / 2.0, w, band_h)
                painter.setClipRect(clip_rect)
                if self.last_mask_rect is None:
                    self.last_mask_rect = clip_rect
            if sl.kind == "shape":
                self._paint_shape(painter, sl, plan, ch, opacity, dx, dy, scale, w, h)
            else:
                # Subtle 2-sample optical shutter trail during fast whip frames
                if speed_px > 2.2 and not sl.stagger:
                    for frac, trail_op in ((0.45, 0.18), (0.85, 0.10)):
                        painter.save()
                        self._paint_text(painter, sl, plan, ch, opacity * trail_op, dx - vx * frac, dy - vy * frac, scale, w, h)
                        painter.restore()
                self._paint_text(painter, sl, plan, ch, opacity, dx, dy, scale, w, h)
            painter.restore()
        if self.last_mask_rect is None:
            self.last_mask_rect = QRectF(0.0, 0.0, w, h)
        painter.end()

    def _paint_shape(self, painter, sl, plan, ch, opacity, dx, dy, scale, w, h):
        sx = ch(plan, "scale_x", scale) if plan.get("scale_x") else scale
        sy = ch(plan, "scale_y", scale) if plan.get("scale_y") else scale
        bw, bh = sl.width * w, sl.height * h
        cw, chh = max(0.0, bw * sx), max(0.0, bh * sy)
        cx = sl.cx * w + dx
        cy = (1.0 - sl.cy) * h - dy
        if sl.origin == "left":
            cx -= (bw - cw) / 2.0
        elif sl.origin == "right":
            cx += (bw - cw) / 2.0
        elif sl.origin == "bottom":
            cy += (bh - chh) / 2.0
        elif sl.origin == "top":
            cy -= (bh - chh) / 2.0
        if cw < 0.5 or chh < 0.5:
            return
        rect = QRectF(cx - cw / 2.0, cy - chh / 2.0, cw, chh)
        radius = sl.corner * min(bw, bh) / 2.0
        radius = min(radius, cw / 2.0, chh / 2.0)
        painter.setOpacity(max(0.0, min(1.0, opacity)))
        if sl.border:
            px = max(1.0, float(sl.border.get("px", 1.0)) * w / 1920.0)
            painter.setPen(QPen(self._qcolor(sl.border["color"]), px))
        else:
            painter.setPen(Qt.PenStyle.NoPen)
        if sl.gradient:
            from PyQt6.QtGui import QLinearGradient
            if getattr(sl, "gradient_dir", "horizontal") == "vertical":
                grad = QLinearGradient(0, rect.top(), 0, rect.bottom())
            else:
                grad = QLinearGradient(rect.left(), 0, rect.right(), 0)
            grad.setColorAt(0.0, self._qcolor(sl.gradient[0]))
            grad.setColorAt(1.0, self._qcolor(sl.gradient[1]))
            painter.setBrush(QBrush(grad))
        else:
            painter.setBrush(QBrush(self._qcolor(sl.color)))
        painter.drawRoundedRect(rect, radius, radius)

    def _paint_text(self, painter, sl, plan, ch, opacity, dx, dy, scale, w, h):
        if not sl.text:
            return
        if getattr(sl, "count", False):
            from core.templates.counter import parse_count, count_window, eased_progress
            spec = parse_count(sl.text)
            if spec is not None:
                timing = self._preview_timing()
                c0, c1 = count_window(plan, timing, sl.count_seconds)
                frame = float(self.current_time) * self.PREVIEW_FPS
                sl.text = spec.render(eased_progress(frame, c0, c1))
        blur = max(0.0, ch(plan, "blur", 0.0))
        tracking = ch(plan, "tracking", sl.tracking) if plan.get("tracking") else sl.tracking
        rotation = ch(plan, "rotation", 0.0)
        line_box_px = sl.size * w
        em_px = max(6, int(round(line_box_px / 1.2)))
        font = QFont(sl.font)
        font.setPixelSize(em_px)
        style = str(sl.style or "").lower()
        if "italic" in style or "oblique" in style:
            font.setItalic(True)
        weight_map = [("black", QFont.Weight.Black), ("heavy", QFont.Weight.Black), ("extrabold", QFont.Weight.ExtraBold),
                      ("bold", QFont.Weight.Bold), ("semi", QFont.Weight.DemiBold), ("demi", QFont.Weight.DemiBold),
                      ("medium", QFont.Weight.Medium), ("light", QFont.Weight.Light), ("thin", QFont.Weight.Thin)]
        weight = QFont.Weight.Normal
        for key, val in weight_map:
            if key in style.replace(" ", ""):
                weight = val
                break
        font.setWeight(weight)
        try:
            from core.font_catalog import resolve_font_style
            font.setStyleName(resolve_font_style(sl.style, sl.font))  # exact face, e.g. "Demi Bold"
        except Exception:
            pass
        font.setLetterSpacing(QFont.SpacingType.PercentageSpacing, max(50.0, tracking * 100.0))
        painter.setFont(font)
        metrics = QFontMetricsF(font)
        lines = sl.text.split("\n")
        line_step = metrics.height() * max(0.6, sl.line_spacing)
        block_h = line_step * len(lines)
        text_w = max(metrics.horizontalAdvance(l) for l in lines) if lines else 0.0
        ax_px, ay_px = sl.cx * w, (1.0 - sl.cy) * h
        if sl.align < 0:
            left = ax_px
        elif sl.align > 0:
            left = ax_px - text_w
        else:
            left = ax_px - text_w / 2.0
        rect = QRectF(left, ay_px - block_h / 2.0, text_w, block_h)
        flag = {-1.0: Qt.AlignmentFlag.AlignLeft, 1.0: Qt.AlignmentFlag.AlignRight}.get(sl.align, Qt.AlignmentFlag.AlignHCenter)

        if sl.stagger and not getattr(sl, "count", False):
            self._paint_stagger(painter, sl, plan, font, metrics, lines, line_step, block_h, ax_px, ay_px, w, h)
            return

        painter.translate(ax_px + dx, ay_px - dy)
        painter.rotate(-rotation)
        painter.scale(scale, scale)
        painter.translate(-ax_px, -ay_px)
        # Approximate Fusion's blur-in: softer opacity while blurred.
        alpha = max(0.0, min(1.0, opacity / (1.0 + blur * 0.09)))
        painter.setOpacity(alpha)
        if sl.text_box and "color" in sl.text_box:
            pad_x = em_px * float(sl.text_box.get("pad_x", 0.35))
            pad_y = em_px * float(sl.text_box.get("pad_y", 0.12))
            box = rect.adjusted(-pad_x, -pad_y, pad_x, pad_y)
            r = min(box.height() / 2.0, em_px * float(sl.text_box.get("round", 0.35)))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(self._qcolor(sl.text_box["color"])))
            painter.drawRoundedRect(box, r, r)
        shadow = sl.shadow or {}
        if not shadow.get("off") and shadow.get("enabled", True):
            painter.setPen(QColor(0, 0, 0, int(255 * float(shadow.get("opacity", 0.38)) * 0.6)))
            painter.drawText(rect.translated(0, max(1.0, h * 0.003)), int(flag | Qt.AlignmentFlag.AlignVCenter), sl.text)
        if sl.stroke:
            sw = max(1.0, em_px * float(sl.stroke.get("width", 0.04)))
            painter.setPen(self._qcolor(sl.stroke["color"]))
            for ox, oy in ((sw, 0), (-sw, 0), (0, sw), (0, -sw)):
                painter.drawText(rect.translated(ox, oy), int(flag | Qt.AlignmentFlag.AlignVCenter), sl.text)
        if getattr(sl, "soft_glow", None):
            gain = max(0.05, min(1.0, float(sl.soft_glow.get("gain", 0.35))))
            glow_c = self._qcolor(sl.color, opacity=alpha * gain * 0.45)
            painter.setPen(glow_c)
            spread = max(1.5, em_px * 0.055)
            for ox, oy in ((spread, 0), (-spread, 0), (0, spread), (0, -spread), (spread * 0.7, spread * 0.7), (-spread * 0.7, -spread * 0.7)):
                painter.drawText(rect.translated(ox, oy), int(flag | Qt.AlignmentFlag.AlignVCenter), sl.text)
        painter.setPen(self._qcolor(sl.color))
        painter.drawText(rect, int(flag | Qt.AlignmentFlag.AlignVCenter), sl.text)

    def _paint_stagger(self, painter, sl, plan, font, metrics, lines, line_step, block_h, ax_px, ay_px, w, h):
        """Per-character cascade exactly like the Text+ Follower: character i
        plays the (exit-shifted) layer plan i*delay frames later."""
        from core.templates.motion_curves import stagger_delay, stagger_plan, evaluate_keys
        from core.templates.scene import resolve_scene  # noqa: F401 (fit lives on self)
        timing = self._preview_timing()
        delay = stagger_delay(sl.stagger, sl.text, timing)
        sp = stagger_plan(plan, sl.text, delay, timing)
        frame = float(self.current_time) * self.PREVIEW_FPS
        fit = getattr(self, "_last_fit", None)
        def val(name, f, rest):
            keys = sp.get(name)
            return evaluate_keys(keys, f, rest) if keys else rest
        idx = 0
        top = ay_px - block_h / 2.0
        for li, line in enumerate(lines):
            lw = metrics.horizontalAdvance(line)
            if sl.align < 0:
                x0 = ax_px
            elif sl.align > 0:
                x0 = ax_px - lw
            else:
                x0 = ax_px - lw / 2.0
            base_y = top + li * line_step + line_step / 2.0
            for ci, chr_ in enumerate(line):
                f = frame - idx * delay
                idx += 1
                op = max(0.0, min(1.0, val("opacity", f, 1.0)))
                blur = max(0.0, val("blur", f, 0.0))
                if op <= 0.001 or not chr_.strip():
                    continue
                cx = x0 + metrics.horizontalAdvance(line[:ci]) + metrics.horizontalAdvance(chr_) / 2.0
                tx = val("translate_x", f, 0.0)
                ty = val("translate_y", f, 0.0)
                if fit is not None:
                    tx, ty = fit.dx(tx) * w, fit.dy(ty) * h
                else:
                    tx, ty = tx * w, ty * h
                s = val("scale", f, 1.0)
                rot = val("rotation", f, 0.0)
                painter.save()
                painter.translate(cx + tx, base_y - ty)
                painter.rotate(-rot)
                painter.scale(s, s)
                painter.setOpacity(op / (1.0 + blur * 0.09))
                painter.setPen(self._qcolor(sl.color))
                r = QRectF(-metrics.horizontalAdvance(chr_), -line_step / 2.0, metrics.horizontalAdvance(chr_) * 2, line_step)
                painter.drawText(r, int(Qt.AlignmentFlag.AlignCenter), chr_)
                painter.restore()
