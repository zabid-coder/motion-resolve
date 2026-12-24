"""
Motion Resolve v3.0 — After Effects Broadcast Art Direction Pass for all 73 Templates.

Elevates every template JSON across data/templates/**/*.json:
- Replaces Mac-only system fonts with cross-platform bundled OFL studio pairings
  (Syne, Barlow, Playfair Display, DM Serif Display, JetBrains Mono, Hind Siliguri, Noto Sans Bengali)
- Eliminates microscopic lower-thirds/locators/tags by boosting timid primary typography
  to confident broadcast scale (>= 0.044) while scaling companion sub-layers & plates proportionally
- Enriches Signature, Trend, Agency, SaaS, Cinematic, Documentary, Editorial, Kinetic, Minimal,
  Podcast, and Social templates with curated studio palettes, vertical/horizontal gradient glass
  plates, crisp 1px borders, and subtle SoftGlow optical bloom on hero accents.

Run: python3 scripts/overhaul_ae_templates.py
"""

import glob
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TPL_DIR = ROOT / "data" / "templates"

# Cross-platform bundled font substitution map
FONT_MAP = {
    "Avenir Next": "Barlow",
    "Avenir Next Condensed": "Barlow",
    "Avenir": "Barlow",
    "Helvetica Neue": "Barlow",
    "Inter": "Barlow",
    "Montserrat": "Syne",
    "Futura": "Syne",
    "Didot": "Playfair Display",
    "Baskerville": "Playfair Display",
    "Georgia": "DM Serif Display",
    "Charter": "DM Serif Display",
    "Menlo": "JetBrains Mono",
    "Consolas": "JetBrains Mono",
    "Kohinoor Bangla": "Hind Siliguri",
    "Tiro Bangla": "Noto Sans Bengali",
}

WEIGHT_NORMALIZE = {
    "Syne": {"Regular": "Regular", "Medium": "Regular", "SemiBold": "Bold", "Demi Bold": "Bold", "Bold": "Bold", "ExtraBold": "Bold", "Black": "Bold"},
    "Barlow": {"Regular": "Regular", "Medium": "Regular", "SemiBold": "Bold", "Demi Bold": "Bold", "Bold": "Bold", "ExtraBold": "Bold", "Black": "Bold"},
    "Playfair Display": {"Regular": "Regular", "Italic": "Italic", "Medium": "Regular", "SemiBold": "Bold", "Demi Bold": "Bold", "Bold": "Bold", "Bold Italic": "Bold Italic", "ExtraBold": "Bold", "Black": "Bold"},
    "DM Serif Display": {"Regular": "Regular", "Italic": "Italic", "Medium": "Regular", "SemiBold": "Regular", "Demi Bold": "Regular", "Bold": "Regular", "ExtraBold": "Regular", "Black": "Regular"},
    "JetBrains Mono": {"Regular": "Regular", "Medium": "Regular", "SemiBold": "Bold", "Demi Bold": "Bold", "Bold": "Bold", "ExtraBold": "Bold", "Black": "Bold"},
    "Hind Siliguri": {"Light": "Light", "Regular": "Regular", "Medium": "Medium", "SemiBold": "SemiBold", "Demi Bold": "SemiBold", "Bold": "Bold", "ExtraBold": "Bold", "Black": "Bold"},
    "Noto Sans Bengali": {"Regular": "Regular", "Medium": "Regular", "SemiBold": "Bold", "Demi Bold": "Bold", "Bold": "Bold", "ExtraBold": "Bold", "Black": "Bold"},
}

# Category studio art-direction palettes (dark glass gradient, border, accent, subtle glow)
CATEGORY_PALETTES = {
    "signature": {
        "plate_grad": [[0.06, 0.065, 0.085, 0.92], [0.11, 0.075, 0.085, 0.94]],
        "border": [0.91, 0.25, 0.17, 0.50],
        "glow": {"gain": 0.30, "size": 10.0, "threshold": 0.45},
    },
    "trend": {
        "plate_grad": [[0.065, 0.07, 0.095, 0.94], [0.10, 0.09, 0.14, 0.94]],
        "border": [0.96, 0.76, 0.24, 0.48],
        "glow": {"gain": 0.34, "size": 11.0, "threshold": 0.40},
    },
    "agency": {
        "plate_grad": [[0.06, 0.065, 0.08, 0.94], [0.11, 0.10, 0.12, 0.94]],
        "border": [0.92, 0.68, 0.32, 0.52],
        "glow": {"gain": 0.26, "size": 9.0, "threshold": 0.48},
    },
    "cinematic": {
        "plate_grad": [[0.05, 0.048, 0.045, 0.90], [0.09, 0.08, 0.07, 0.92]],
        "border": [0.85, 0.68, 0.38, 0.42],
        "glow": {"gain": 0.24, "size": 14.0, "threshold": 0.52},
    },
    "documentary": {
        "plate_grad": [[0.06, 0.065, 0.075, 0.92], [0.10, 0.09, 0.08, 0.92]],
        "border": [0.91, 0.25, 0.17, 0.55],
        "glow": {"gain": 0.20, "size": 8.0, "threshold": 0.55},
    },
    "editorial": {
        "plate_grad": [[0.07, 0.062, 0.058, 0.93], [0.12, 0.095, 0.08, 0.93]],
        "border": [0.90, 0.58, 0.32, 0.50],
        "glow": {"gain": 0.22, "size": 10.0, "threshold": 0.52},
    },
    "kinetic": {
        "plate_grad": [[0.06, 0.06, 0.08, 0.92], [0.14, 0.06, 0.09, 0.94]],
        "border": [0.98, 0.32, 0.22, 0.60],
        "glow": {"gain": 0.38, "size": 12.0, "threshold": 0.38},
    },
    "minimal": {
        "plate_grad": [[0.06, 0.065, 0.075, 0.88], [0.09, 0.095, 0.11, 0.90]],
        "border": [0.95, 0.93, 0.89, 0.32],
        "glow": {"gain": 0.18, "size": 9.0, "threshold": 0.58},
    },
    "podcast": {
        "plate_grad": [[0.07, 0.065, 0.085, 0.93], [0.13, 0.085, 0.10, 0.94]],
        "border": [0.94, 0.66, 0.28, 0.52],
        "glow": {"gain": 0.28, "size": 10.0, "threshold": 0.45},
    },
    "saas": {
        "plate_grad": [[0.05, 0.07, 0.10, 0.94], [0.08, 0.11, 0.16, 0.94]],
        "border": [0.24, 0.78, 0.98, 0.52],
        "glow": {"gain": 0.32, "size": 11.0, "threshold": 0.42},
    },
    "social": {
        "plate_grad": [[0.07, 0.06, 0.09, 0.93], [0.14, 0.07, 0.11, 0.94]],
        "border": [1.0, 0.80, 0.18, 0.62],
        "glow": {"gain": 0.36, "size": 11.0, "threshold": 0.40},
    },
}


def _map_font(font_name: str) -> str:
    if not isinstance(font_name, str) or font_name.startswith(("token:", "param:", "$")):
        return font_name
    return FONT_MAP.get(font_name, font_name)


def _normalize_weight(font_name: str, weight: str) -> str:
    if font_name in WEIGHT_NORMALIZE:
        return WEIGHT_NORMALIZE[font_name].get(str(weight), "Bold")
    return weight


def upgrade_template(path: Path) -> None:
    folder = path.parent.name.lower()
    palette = CATEGORY_PALETTES.get(folder, CATEGORY_PALETTES["signature"])
    data = json.loads(path.read_text(encoding="utf-8"))
    layers = data.get("layers") or []

    # 1. Measure primary text size to detect microscopic templates
    text_layers = [l for l in layers if l.get("type") == "text"]
    max_text_size = max((float((l.get("props") or {}).get("size", 0.045)) for l in text_layers), default=0.05)

    # Boost timid templates (< 0.044) up to confident broadcast presence (~0.044-0.050)
    # without pushing lower thirds or corner tags off screen edges
    boost = 1.0
    if max_text_size < 0.042:
        target_primary = 0.044 if max_text_size < 0.032 else 0.043
        boost = min(1.90, target_primary / max(0.018, max_text_size))

    # Clamp default pos_y slightly inward when boosting edge-anchored templates so they stay safely inside broadcast frame
    for p in data.get("parameters") or []:
        if p.get("id") == "pos_y" and isinstance(p.get("default"), (int, float)):
            dy = float(p["default"])
            if dy < 0.22:
                p["default"] = round(max(0.22, dy), 3)
            elif dy > 0.80:
                p["default"] = round(min(0.80, dy), 3)
        elif p.get("id") == "pos_x" and isinstance(p.get("default"), (int, float)):
            dx = float(p["default"])
            if dx < 0.08:
                p["default"] = 0.08
            elif dx > 0.92:
                p["default"] = 0.92

    primary_text_seen = False
    for layer in layers:
        ltype = layer.get("type")
        props = layer.setdefault("props", {})

        if ltype == "text":
            # Map fonts to cross-platform bundled studio fonts
            if "font" in props:
                new_f = _map_font(props["font"])
                props["font"] = new_f
                if "weight" in props:
                    props["weight"] = _normalize_weight(new_f, props["weight"])
            if "font_bn" in props:
                props["font_bn"] = _map_font(props["font_bn"])

            # Boost microscopic typography proportionally & enforce legible floor
            sz = float(props.get("size", 0.045))
            if boost > 1.0:
                sz = round(min(0.11, sz * boost), 4)
            props["size"] = max(0.022, sz)

            # Scale vertical offsets gently when boosting so lines stay tight and inside frame
            if boost > 1.05:
                for off_k in ("offset_y", "offset_x"):
                    if off_k in props and isinstance(props[off_k], (int, float)):
                        props[off_k] = round(float(props[off_k]) * min(1.22, boost), 4)

            # Clean character spacing floor
            cs = props.get("character_spacing")
            if isinstance(cs, (int, float)) and cs < 0.99:
                props["character_spacing"] = 1.01

            # Add subtle AE optical bloom on hero/primary display headlines (skip dark ink text on bright pills)
            col = props.get("color")
            is_dark_ink = isinstance(col, list) and len(col) >= 3 and max(col[:3]) < 0.25
            if not primary_text_seen and float(props["size"]) >= 0.040:
                primary_text_seen = True
                if is_dark_ink:
                    props["clip"] = True
                elif not props.get("glow_blur") and not props.get("soft_glow"):
                    props["soft_glow"] = dict(palette["glow"])

            # Ensure subtle cinema drop shadow unless intentionally disabled
            sh = props.get("shadow")
            if not sh and not is_dark_ink:
                props["shadow"] = {"opacity": 0.42, "softness": 0.032, "offset": [0.0, -0.004]}

        elif ltype in ("shape_rect", "shape_pill", "shape_line"):
            # Scale shapes proportionally when boosting microscopic templates
            if boost > 1.05:
                for dim in ("width", "height"):
                    if dim in props and isinstance(props[dim], (int, float)):
                        if ltype == "shape_line" and dim == "height" and float(props[dim]) < 0.01:
                            props[dim] = round(float(props[dim]) * 1.15, 4)
                        elif ltype == "shape_line" and dim == "width" and float(props[dim]) < 0.01:
                            props[dim] = round(float(props[dim]) * 1.15, 4)
                        else:
                            props[dim] = round(min(0.88, float(props[dim]) * min(1.45, boost)), 4)
                for off_k in ("offset_y", "offset_x"):
                    if off_k in props and isinstance(props[off_k], (int, float)):
                        props[off_k] = round(float(props[off_k]) * min(1.45, boost), 4)

            # Upgrade ONLY genuinely dark backing plates to rich AE vertical glass gradients + crisp 1px borders
            # (NEVER replace bright accent pills like yellow/vermilion blocks!)
            is_plate = props.get("role") == "plate"
            col = props.get("color")
            is_dark_token = (col == "token:bg_plate")
            is_dark_slab = isinstance(col, list) and len(col) >= 3 and max(col[:3]) < 0.20 and ltype != "shape_line"
            if (is_dark_slab or (is_plate and is_dark_token)) and not props.get("fit_to"):
                if not props.get("gradient"):
                    props["gradient"] = palette["plate_grad"]
                    props["gradient_dir"] = "vertical"
                if not props.get("border_color"):
                    props["border_color"] = palette["border"]
                    props["border_width"] = 1.5

    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    files = sorted(glob.glob(str(TPL_DIR / "*" / "*.json")))
    for f in files:
        upgrade_template(Path(f))
    print(f"Art-directed {len(files)} templates across {TPL_DIR}")


if __name__ == "__main__":
    main()
