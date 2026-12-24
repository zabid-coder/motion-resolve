"""
Motion Resolve v3.0 — After Effects-Grade Art Direction Pass for all 45 Title Presets.

Upgrades every JSON preset in data/styles/*.json with:
- Cross-platform bundled OFL studio typography (Syne, Barlow, Playfair Display,
  DM Serif Display, Pinyon Script, JetBrains Mono, Hind Siliguri, Noto Sans Bengali)
- Clean, breathable tracking (zero letter collisions; >= 0.99 everywhere)
- Distinct cinema / broadcast / creator color palettes & luminous gradients
- Authentic per-preset entrance/exit motion (strictly conjunct-safe on Bengali)

Run: python3 scripts/upgrade_presets_ae.py
"""

import glob
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STYLES_DIR = ROOT / "data" / "styles"

# Curated individual art-direction overrides for all 45 presets.
# Preserves each preset's id, name, category, tier, and sample text while elevating
# font pairing, tracking, luminance, shadows, gradients, boxes, and motion physics.
PRESET_ART_DIRECTION = {
    # --- Viral Creator & High-Retention ---
    "hormozi_yellow": {
        "font": "Barlow", "style": "Bold", "hero_font": "Barlow", "hero_style": "Bold",
        "size": 0.088, "character_spacing": 1.02, "line_spacing": 1.02,
        "color": [0.99, 0.98, 0.96, 1.0], "accent_color": [1.0, 0.84, 0.14, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.18,
        "stroke_enabled": True, "stroke_color": [0.05, 0.05, 0.06, 1.0], "stroke_thickness": 0.055,
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.88], "shadow_softness": 0.028,
        "animation_in": "zoom_punch", "animation_out": "scale_out",
    },
    "mrbeast_bold": {
        "font": "Syne", "style": "Bold", "hero_font": "Syne", "hero_style": "Bold",
        "size": 0.092, "character_spacing": 1.03, "line_spacing": 1.04,
        "color": [1.0, 0.99, 0.97, 1.0], "accent_color": [0.98, 0.31, 0.22, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.16,
        "stroke_enabled": True, "stroke_color": [0.04, 0.04, 0.05, 1.0], "stroke_thickness": 0.06,
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.92], "shadow_softness": 0.03,
        "animation_in": "slam_drop", "animation_out": "scale_out",
    },
    "ali_abdaal_clean": {
        "font": "Barlow", "style": "Bold", "hero_font": "Barlow", "hero_style": "Bold",
        "size": 0.072, "character_spacing": 1.04, "line_spacing": 1.06,
        "color": [0.08, 0.11, 0.12, 1.0], "accent_color": [0.08, 0.11, 0.12, 1.0],
        "use_2color": False, "stroke_enabled": False,
        "box_enabled": True, "box_color": [0.95, 0.94, 0.90, 0.96], "box_extend_x": 0.28, "box_extend_y": 0.14, "box_round": 0.45,
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.25], "shadow_softness": 0.02,
        "animation_in": "scale_fade", "animation_out": "blur_out",
    },
    "alex_cooper_pink": {
        "font": "Barlow", "style": "Bold", "hero_font": "Playfair Display", "hero_style": "Bold Italic",
        "size": 0.084, "character_spacing": 1.02, "line_spacing": 1.05,
        "color": [0.99, 0.96, 0.97, 1.0], "accent_color": [1.0, 0.34, 0.62, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.15,
        "glow_enabled": True, "glow_amount": 0.35,
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.80], "shadow_softness": 0.032,
        "animation_in": "char_pop", "animation_out": "scale_out",
    },
    "creator_bold_stack": {
        "font": "Syne", "style": "Bold", "hero_font": "Syne", "hero_style": "Bold",
        "size": 0.086, "character_spacing": 1.01, "line_spacing": 1.02,
        "color": [0.99, 0.99, 0.99, 1.0], "accent_color": [0.98, 0.72, 0.22, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.14,
        "stroke_enabled": True, "stroke_color": [0.06, 0.06, 0.08, 0.9], "stroke_thickness": 0.038,
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.85], "shadow_softness": 0.03,
        "animation_in": "slam_drop", "animation_out": "blur_out",
    },
    "bounce_pop": {
        "font": "Barlow", "style": "Bold", "hero_font": "Barlow", "hero_style": "Bold",
        "size": 0.088, "character_spacing": 1.02, "line_spacing": 1.04,
        "color": [1.0, 0.99, 0.96, 1.0], "accent_color": [0.32, 0.85, 1.0, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.15,
        "stroke_enabled": True, "stroke_color": [0.04, 0.06, 0.10, 0.95], "stroke_thickness": 0.045,
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.82], "shadow_softness": 0.025,
        "animation_in": "bounce_pop", "animation_out": "scale_out",
    },
    "bouncy": {
        "font": "Syne", "style": "Bold", "hero_font": "Syne", "hero_style": "Bold",
        "size": 0.084, "character_spacing": 1.03, "line_spacing": 1.05,
        "color": [0.98, 0.97, 0.94, 1.0], "accent_color": [0.96, 0.56, 0.22, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.12,
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.78], "shadow_softness": 0.03,
        "animation_in": "char_pop", "animation_out": "scale_out",
    },
    "em_bold": {
        "font": "Barlow", "style": "Bold", "hero_font": "Barlow", "hero_style": "Bold",
        "size": 0.088, "character_spacing": 1.03, "line_spacing": 1.02,
        "color": [0.97, 0.96, 0.94, 1.0], "accent_color": [0.91, 0.25, 0.17, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.12,
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.85], "shadow_softness": 0.028,
        "animation_in": "pop_in", "animation_out": "scale_out",
    },
    "em_bold_yellow": {
        "font": "Barlow", "style": "Bold", "hero_font": "Barlow", "hero_style": "Bold",
        "size": 0.088, "character_spacing": 1.03, "line_spacing": 1.02,
        "color": [0.99, 0.98, 0.95, 1.0], "accent_color": [0.99, 0.82, 0.16, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.15,
        "stroke_enabled": True, "stroke_color": [0.05, 0.05, 0.05, 0.92], "stroke_thickness": 0.042,
        "animation_in": "zoom_punch", "animation_out": "scale_out",
    },
    "esports_hype_slam": {
        "font": "Syne", "style": "Bold", "hero_font": "Syne", "hero_style": "Bold",
        "size": 0.092, "character_spacing": 1.02, "line_spacing": 1.00,
        "color": [1.0, 1.0, 1.0, 1.0], "accent_color": [1.0, 0.18, 0.34, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.18,
        "glow_enabled": True, "glow_amount": 0.55,
        "stroke_enabled": True, "stroke_color": [0.05, 0.02, 0.06, 1.0], "stroke_thickness": 0.05,
        "animation_in": "slam_drop", "animation_out": "scale_out",
    },
    "retention_impact_yellow": {
        "font": "Barlow", "style": "Bold", "hero_font": "Barlow", "hero_style": "Bold",
        "size": 0.090, "character_spacing": 1.02, "line_spacing": 1.03,
        "color": [1.0, 1.0, 1.0, 1.0], "accent_color": [1.0, 0.87, 0.12, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.16,
        "box_enabled": False,
        "stroke_enabled": True, "stroke_color": [0.04, 0.04, 0.05, 1.0], "stroke_thickness": 0.052,
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.90], "shadow_softness": 0.032,
        "animation_in": "zoom_punch", "animation_out": "scale_out",
    },
    "tutorial_phrase_hero": {
        "font": "Barlow", "style": "Bold", "hero_font": "Barlow", "hero_style": "Bold",
        "size": 0.084, "character_spacing": 1.04, "line_spacing": 1.06,
        "color": [0.97, 0.96, 0.94, 1.0], "accent_color": [0.98, 0.68, 0.18, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.14,
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.82], "shadow_softness": 0.028,
        "animation_in": "char_cascade", "animation_out": "blur_out",
    },
    "podcast_bold": {
        "font": "Barlow", "style": "Bold", "hero_font": "DM Serif Display", "hero_style": "Italic",
        "size": 0.084, "character_spacing": 1.04, "line_spacing": 1.06,
        "color": [0.98, 0.96, 0.92, 1.0], "accent_color": [0.92, 0.72, 0.40, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.14,
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.78], "shadow_softness": 0.035,
        "animation_in": "slide_up_blur", "animation_out": "blur_out",
    },

    # --- Cinema, A24 & Editorial Documentary ---
    "cinematic_sub": {
        "font": "Playfair Display", "style": "Regular", "hero_font": "Playfair Display", "hero_style": "Italic",
        "size": 0.064, "character_spacing": 1.06, "line_spacing": 1.12,
        "color": [0.97, 0.95, 0.89, 1.0], "accent_color": [0.88, 0.72, 0.44, 1.0],
        "use_2color": False, "stroke_enabled": False,
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.85], "shadow_softness": 0.04,
        "animation_in": "fade_in_slow", "animation_out": "blur_out",
    },
    "clean_minimal": {
        "font": "DM Serif Display", "style": "Regular", "hero_font": "DM Serif Display", "hero_style": "Italic",
        "size": 0.082, "character_spacing": 1.05, "line_spacing": 1.08,
        "color": [0.98, 0.96, 0.91, 1.0], "accent_color": [0.85, 0.72, 0.52, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.08,
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.65], "shadow_softness": 0.038,
        "animation_in": "char_blur", "animation_out": "blur_out",
    },
    "editorial_silk_serif": {
        "font": "Playfair Display", "style": "Bold", "hero_font": "Playfair Display", "hero_style": "Italic",
        "size": 0.084, "character_spacing": 1.06, "line_spacing": 1.06,
        "color": [0.98, 0.96, 0.93, 1.0], "accent_color": [0.92, 0.74, 0.48, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.10,
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.70], "shadow_softness": 0.035,
        "animation_in": "char_cascade", "animation_out": "blur_out",
    },
    "terracotta_editorial": {
        "font": "DM Serif Display", "style": "Regular", "hero_font": "Pinyon Script", "hero_style": "Regular",
        "size": 0.076, "character_spacing": 1.05, "line_spacing": 1.06,
        "color": [0.98, 0.95, 0.90, 1.0], "accent_color": [0.91, 0.42, 0.28, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.25,
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.72], "shadow_softness": 0.032,
        "animation_in": "slide_up_blur", "animation_out": "blur_out",
    },
    "noir_cinema_gold": {
        "font": "Playfair Display", "style": "Bold", "hero_font": "Playfair Display", "hero_style": "Bold",
        "size": 0.072, "character_spacing": 1.28, "line_spacing": 1.10,
        "color": [0.96, 0.87, 0.64, 1.0], "accent_color": [1.0, 0.94, 0.78, 1.0],
        "use_2color": False, "glow_enabled": True, "glow_amount": 0.30,
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.85], "shadow_softness": 0.04,
        "animation_in": "fade_in_slow", "animation_out": "blur_out",
    },
    "vox_documentary": {
        "font": "Barlow", "style": "Bold", "hero_font": "Barlow", "hero_style": "Bold",
        "size": 0.076, "character_spacing": 1.04, "line_spacing": 1.06,
        "color": [0.08, 0.08, 0.08, 1.0], "accent_color": [0.08, 0.08, 0.08, 1.0],
        "use_2color": False,
        "box_enabled": True, "box_color": [0.96, 0.82, 0.28, 0.98], "box_extend_x": 0.26, "box_extend_y": 0.14, "box_round": 0.12,
        "shadow_enabled": False,
        "animation_in": "scale_fade", "animation_out": "blur_out",
    },
    "doc_lower_third_slate": {
        "font": "Barlow", "style": "Bold", "hero_font": "JetBrains Mono", "hero_style": "Bold",
        "size": 0.074, "character_spacing": 1.08, "line_spacing": 1.08,
        "color": [0.98, 0.97, 0.95, 1.0], "accent_color": [0.91, 0.25, 0.17, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.04,
        "box_enabled": True, "box_color": [0.07, 0.08, 0.11, 0.88], "box_extend_x": 0.24, "box_extend_y": 0.14, "box_round": 0.14,
        "animation_in": "slide_up_blur", "animation_out": "blur_out",
    },
    "corporate_un": {
        "font": "Barlow", "style": "Bold", "hero_font": "Barlow", "hero_style": "Bold",
        "size": 0.072, "character_spacing": 1.08, "line_spacing": 1.08,
        "color": [0.07, 0.11, 0.16, 1.0], "accent_color": [0.07, 0.11, 0.16, 1.0],
        "use_2color": False,
        "box_enabled": True, "box_color": [0.93, 0.96, 0.99, 0.96], "box_extend_x": 0.28, "box_extend_y": 0.14, "box_round": 0.15,
        "animation_in": "slide_up_blur", "animation_out": "blur_out",
    },
    "ssa_classic_sub": {
        "font": "Barlow", "style": "Regular", "hero_font": "Barlow", "hero_style": "Bold",
        "size": 0.066, "character_spacing": 1.03, "line_spacing": 1.08,
        "color": [0.98, 0.96, 0.90, 1.0], "accent_color": [0.98, 0.85, 0.35, 1.0],
        "use_2color": False,
        "stroke_enabled": True, "stroke_color": [0.04, 0.04, 0.05, 0.95], "stroke_thickness": 0.036,
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.88], "shadow_softness": 0.025,
        "animation_in": "fade_in_slow", "animation_out": "fade_out",
    },

    # --- Gradient & Luxury Motion ---
    "aurora_gradient_hero": {
        "font": "Syne", "style": "Bold", "hero_font": "Syne", "hero_style": "Bold",
        "size": 0.084, "character_spacing": 1.03, "line_spacing": 1.04,
        "color": [0.62, 0.92, 1.0, 1.0], "accent_color": [0.80, 0.56, 1.0, 1.0],
        "use_2color": False, "glow_enabled": True, "glow_amount": 0.42,
        "gradient_overlay": {
            "angle": 25,
            "colors": [[0.22, 0.88, 0.98, 1.0], [0.58, 0.48, 1.0, 1.0], [0.98, 0.42, 0.72, 1.0]],
        },
        "shadow_enabled": True, "shadow_color": [0.02, 0.04, 0.12, 0.82], "shadow_softness": 0.035,
        "animation_in": "char_blur", "animation_out": "blur_out",
    },
    "gold_leaf_luxury": {
        "font": "Playfair Display", "style": "Bold", "hero_font": "Playfair Display", "hero_style": "Bold",
        "size": 0.076, "character_spacing": 1.24, "line_spacing": 1.08,
        "color": [0.99, 0.86, 0.52, 1.0], "accent_color": [1.0, 0.94, 0.72, 1.0],
        "use_2color": False, "glow_enabled": True, "glow_amount": 0.34,
        "gradient_overlay": {
            "angle": 40,
            "colors": [[0.82, 0.62, 0.24, 1.0], [1.0, 0.93, 0.68, 1.0], [0.86, 0.65, 0.28, 1.0]],
        },
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.85], "shadow_softness": 0.036,
        "animation_in": "char_blur", "animation_out": "blur_out",
    },
    "holo_prism_shine": {
        "font": "Syne", "style": "Bold", "hero_font": "Syne", "hero_style": "Bold",
        "size": 0.084, "character_spacing": 1.04, "line_spacing": 1.04,
        "color": [0.94, 0.96, 1.0, 1.0], "accent_color": [0.46, 0.94, 0.98, 1.0],
        "use_2color": False, "glow_enabled": True, "glow_amount": 0.45,
        "gradient_overlay": {
            "angle": 18,
            "colors": [[0.40, 0.96, 0.92, 1.0], [0.96, 0.94, 1.0, 1.0], [0.96, 0.52, 0.86, 1.0]],
        },
        "shadow_enabled": True, "shadow_color": [0.04, 0.03, 0.10, 0.82], "shadow_softness": 0.032,
        "animation_in": "zoom_punch", "animation_out": "blur_out",
    },
    "liquid_chrome_y2k": {
        "font": "Syne", "style": "Bold", "hero_font": "Syne", "hero_style": "Bold",
        "size": 0.086, "character_spacing": 1.08, "line_spacing": 1.04,
        "color": [0.92, 0.95, 0.99, 1.0], "accent_color": [0.76, 0.84, 0.96, 1.0],
        "use_2color": False, "glow_enabled": True, "glow_amount": 0.36,
        "gradient_overlay": {
            "angle": 90,
            "colors": [[1.0, 1.0, 1.0, 1.0], [0.68, 0.76, 0.88, 1.0], [0.96, 0.98, 1.0, 1.0]],
        },
        "stroke_enabled": True, "stroke_color": [0.16, 0.20, 0.28, 0.85], "stroke_thickness": 0.025,
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.85], "shadow_softness": 0.03,
        "animation_in": "zoom_punch", "animation_out": "scale_out",
    },
    "sunset_vaporwave": {
        "font": "DM Serif Display", "style": "Regular", "hero_font": "Pinyon Script", "hero_style": "Regular",
        "size": 0.082, "character_spacing": 1.08, "line_spacing": 1.05,
        "color": [1.0, 0.84, 0.58, 1.0], "accent_color": [1.0, 0.38, 0.64, 1.0],
        "use_2color": False, "glow_enabled": True, "glow_amount": 0.45,
        "gradient_overlay": {
            "angle": 15,
            "colors": [[1.0, 0.78, 0.34, 1.0], [0.98, 0.36, 0.52, 1.0], [0.62, 0.36, 0.98, 1.0]],
        },
        "shadow_enabled": True, "shadow_color": [0.08, 0.02, 0.12, 0.85], "shadow_softness": 0.036,
        "animation_in": "bounce_up", "animation_out": "blur_out",
    },
    "iman_gadzhi_luxury": {
        "font": "Playfair Display", "style": "Bold", "hero_font": "Playfair Display", "hero_style": "Italic",
        "size": 0.082, "character_spacing": 1.12, "line_spacing": 1.08,
        "color": [0.98, 0.95, 0.89, 1.0], "accent_color": [0.92, 0.77, 0.46, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.08,
        "glow_enabled": True, "glow_amount": 0.22,
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.82], "shadow_softness": 0.04,
        "animation_in": "char_blur", "animation_out": "blur_out",
    },
    "glassmorphism_frost": {
        "font": "Barlow", "style": "Bold", "hero_font": "Playfair Display", "hero_style": "Italic",
        "size": 0.074, "character_spacing": 1.04, "line_spacing": 1.06,
        "color": [0.98, 0.99, 1.0, 1.0], "accent_color": [0.76, 0.90, 1.0, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.12,
        "box_enabled": True, "box_color": [0.92, 0.96, 1.0, 0.16], "box_extend_x": 0.28, "box_extend_y": 0.16, "box_round": 0.42,
        "animation_in": "scale_fade", "animation_out": "blur_out",
    },

    # --- Tech, HUD, Swiss & Cyber ---
    "tech_mono_hud": {
        "font": "JetBrains Mono", "style": "Bold", "hero_font": "JetBrains Mono", "hero_style": "Bold",
        "size": 0.076, "character_spacing": 1.10, "line_spacing": 1.08,
        "color": [0.92, 0.97, 1.0, 1.0], "accent_color": [0.22, 0.80, 0.98, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.05,
        "box_enabled": True, "box_color": [0.05, 0.08, 0.12, 0.88], "box_extend_x": 0.24, "box_extend_y": 0.14, "box_round": 0.12,
        "animation_in": "write_on", "animation_out": "blur_out",
    },
    "mint_matrix_hud": {
        "font": "JetBrains Mono", "style": "Bold", "hero_font": "JetBrains Mono", "hero_style": "Bold",
        "size": 0.070, "character_spacing": 1.22, "line_spacing": 1.08,
        "color": [0.40, 1.0, 0.78, 1.0], "accent_color": [0.82, 1.0, 0.92, 1.0],
        "use_2color": False, "glow_enabled": True, "glow_amount": 0.35,
        "box_enabled": True, "box_color": [0.03, 0.10, 0.08, 0.86], "box_extend_x": 0.26, "box_extend_y": 0.14, "box_round": 0.10,
        "animation_in": "write_on", "animation_out": "fade_out",
    },
    "cyber_punk_mint": {
        "font": "Syne", "style": "Bold", "hero_font": "Syne", "hero_style": "Bold",
        "size": 0.086, "character_spacing": 1.05, "line_spacing": 1.04,
        "color": [0.98, 1.0, 0.99, 1.0], "accent_color": [0.08, 0.98, 0.66, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.12,
        "glow_enabled": True, "glow_amount": 0.45,
        "box_enabled": True, "box_color": [0.04, 0.07, 0.09, 0.85], "box_extend_x": 0.22, "box_extend_y": 0.12, "box_round": 0.14,
        "animation_in": "glitch_zoom", "animation_out": "scale_out",
    },
    "glitch_cyber": {
        "font": "JetBrains Mono", "style": "Bold", "hero_font": "JetBrains Mono", "hero_style": "Bold",
        "size": 0.080, "character_spacing": 1.10, "line_spacing": 1.05,
        "color": [0.94, 0.98, 1.0, 1.0], "accent_color": [0.18, 0.92, 0.98, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.08,
        "glow_enabled": True, "glow_amount": 0.40,
        "animation_in": "glitch_zoom", "animation_out": "blur_out",
    },
    "fintech_emerald": {
        "font": "JetBrains Mono", "style": "Bold", "hero_font": "JetBrains Mono", "hero_style": "Bold",
        "size": 0.076, "character_spacing": 1.06, "line_spacing": 1.06,
        "color": [0.90, 0.98, 0.94, 1.0], "accent_color": [0.16, 0.92, 0.56, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.06,
        "box_enabled": True, "box_color": [0.04, 0.11, 0.08, 0.90], "box_extend_x": 0.24, "box_extend_y": 0.14, "box_round": 0.16,
        "animation_in": "scale_fade", "animation_out": "blur_out",
    },
    "neon_glow": {
        "font": "Syne", "style": "Bold", "hero_font": "Syne", "hero_style": "Bold",
        "size": 0.082, "character_spacing": 1.08, "line_spacing": 1.05,
        "color": [0.42, 0.95, 1.0, 1.0], "accent_color": [1.0, 0.36, 0.72, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.10,
        "glow_enabled": True, "glow_amount": 0.62,
        "animation_in": "flicker", "animation_out": "blur_out",
    },
    "retro_vhs": {
        "font": "JetBrains Mono", "style": "Bold", "hero_font": "JetBrains Mono", "hero_style": "Regular",
        "size": 0.078, "character_spacing": 1.12, "line_spacing": 1.08,
        "color": [0.96, 0.91, 0.80, 1.0], "accent_color": [0.96, 0.45, 0.26, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.04,
        "glow_enabled": True, "glow_amount": 0.28,
        "animation_in": "scribble", "animation_out": "fade_out",
    },
    "studio_mono_split": {
        "font": "Barlow", "style": "Bold", "hero_font": "JetBrains Mono", "hero_style": "Regular",
        "size": 0.072, "character_spacing": 1.10, "line_spacing": 1.08,
        "color": [0.96, 0.95, 0.92, 1.0], "accent_color": [0.91, 0.25, 0.17, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.06,
        "animation_in": "write_on", "animation_out": "blur_out",
    },
    "helvetica_stack": {
        "font": "Barlow", "style": "Bold", "hero_font": "Barlow", "hero_style": "Regular",
        "size": 0.082, "character_spacing": 1.04, "line_spacing": 1.04,
        "color": [0.98, 0.97, 0.95, 1.0], "accent_color": [0.76, 0.78, 0.82, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.04,
        "animation_in": "char_cascade", "animation_out": "blur_out",
    },
    "nowy": {
        "font": "Syne", "style": "Bold", "hero_font": "Barlow", "hero_style": "Bold",
        "size": 0.084, "character_spacing": 1.03, "line_spacing": 1.05,
        "color": [0.99, 0.97, 0.93, 1.0], "accent_color": [0.98, 0.42, 0.24, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.12,
        "animation_in": "char_cascade", "animation_out": "scale_out",
    },
    "style_21": {
        "font": "Barlow", "style": "Bold", "hero_font": "DM Serif Display", "hero_style": "Italic",
        "size": 0.086, "character_spacing": 1.03, "line_spacing": 1.05,
        "color": [0.98, 0.96, 0.92, 1.0], "accent_color": [0.94, 0.76, 0.34, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.14,
        "animation_in": "char_pop", "animation_out": "scale_out",
    },

    # --- Flagship Bengali Documentary & Creator (strictly conjunct-safe) ---
    "bengali_editorial_sub": {
        "font": "Hind Siliguri", "style": "SemiBold", "hero_font": "Hind Siliguri", "hero_style": "Bold",
        "size": 0.078, "character_spacing": 1.02, "line_spacing": 1.12,
        "color": [0.98, 0.95, 0.89, 1.0], "accent_color": [0.95, 0.76, 0.36, 1.0],
        "use_2color": False,
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.86], "shadow_softness": 0.036,
        "animation_in": "slide_up_blur", "animation_out": "blur_out",
    },
    "bengali_pro_doc": {
        "font": "Hind Siliguri", "style": "Bold", "hero_font": "Hind Siliguri", "hero_style": "Bold",
        "size": 0.084, "character_spacing": 1.03, "line_spacing": 1.10,
        "color": [0.99, 0.97, 0.94, 1.0], "accent_color": [0.91, 0.25, 0.17, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.12,
        "box_enabled": True, "box_color": [0.07, 0.06, 0.06, 0.86], "box_extend_x": 0.26, "box_extend_y": 0.16, "box_round": 0.18,
        "animation_in": "fade_in_slow", "animation_out": "blur_out",
    },
    "bengali_speaker_plate": {
        "font": "Noto Sans Bengali", "style": "Bold", "hero_font": "Hind Siliguri", "hero_style": "Bold",
        "size": 0.076, "character_spacing": 1.02, "line_spacing": 0.0,
        "color": [0.98, 0.95, 0.88, 1.0], "accent_color": [0.94, 0.72, 0.32, 1.0],
        "use_2color": False,
        "box_enabled": True, "box_color": [0.08, 0.07, 0.06, 0.90], "box_extend_x": 0.28, "box_extend_y": 0.16, "box_round": 0.16,
        "animation_in": "scale_fade", "animation_out": "blur_out",
    },
    "bengali_viral_vlogger": {
        "font": "Hind Siliguri", "style": "Bold", "hero_font": "Hind Siliguri", "hero_style": "Bold",
        "size": 0.092, "character_spacing": 1.02, "line_spacing": 1.08,
        "color": [1.0, 1.0, 1.0, 1.0], "accent_color": [1.0, 0.84, 0.14, 1.0],
        "use_2color": True, "hero_size_multiplier": 1.16,
        "stroke_enabled": True, "stroke_color": [0.04, 0.04, 0.05, 1.0], "stroke_thickness": 0.055,
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.90], "shadow_softness": 0.03,
        "animation_in": "zoom_punch", "animation_out": "scale_out",
    },
    "ink_wash_bengali": {
        "font": "Noto Sans Bengali", "style": "Bold", "hero_font": "Hind Siliguri", "hero_style": "Bold",
        "size": 0.078, "character_spacing": 1.03, "line_spacing": 1.14,
        "color": [0.97, 0.94, 0.88, 1.0], "accent_color": [0.88, 0.42, 0.28, 1.0],
        "use_2color": False,
        "shadow_enabled": True, "shadow_color": [0.0, 0.0, 0.0, 0.82], "shadow_softness": 0.042,
        "animation_in": "fade_in_slow", "animation_out": "blur_out",
    },
}


def main():
    updated = 0
    for path in sorted(glob.glob(str(STYLES_DIR / "*.json"))):
        p = Path(path)
        pid = p.stem
        data = json.loads(p.read_text(encoding="utf-8"))
        patch = PRESET_ART_DIRECTION.get(pid)
        if patch:
            data.update(patch)
        else:
            # Safety floor for any future presets
            if float(data.get("character_spacing", 1.0)) < 1.0:
                data["character_spacing"] = 1.02
            if data.get("font") not in {
                "Syne", "Barlow", "Playfair Display", "DM Serif Display",
                "Pinyon Script", "JetBrains Mono", "Hind Siliguri", "Noto Sans Bengali",
            }:
                data["font"] = "Barlow"
        # Enforce canonical 0.0 line_spacing (maps to 1.05 single-spacing in TextPlusBuilder)
        data["line_spacing"] = 0.0
        # Ensure every 2-color preset has crisp hero contrast and a main_word
        if data.get("use_2color"):
            if data.get("hero_font") == data.get("font") and data.get("hero_style") == data.get("style"):
                data["hero_size_multiplier"] = max(1.10, float(data.get("hero_size_multiplier", 1.10)))
            if not data.get("main_word"):
                words = str(data.get("text", "")).replace("\n", " ").split()
                data["main_word"] = max(words, key=len) if words else "HERO"
        # Restraint pass: tone down cartoon outlines & reserve glow only for luminous/neon/gradient styles
        glow_ids = {
            "aurora_gradient_hero", "gold_leaf_luxury", "holo_prism_shine",
            "liquid_chrome_y2k", "sunset_vaporwave", "neon_glow",
            "cyber_punk_mint", "glitch_cyber", "mint_matrix_hud",
        }
        if pid not in glow_ids:
            data["glow_enabled"] = False
            data["glow_amount"] = 0.0
        else:
            data["glow_amount"] = min(0.38, float(data.get("glow_amount", 0.32)))

        if data.get("stroke_enabled"):
            data["stroke_thickness"] = min(0.042, float(data.get("stroke_thickness", 0.032)))

        # Enforce ambient diffusion shadow constraints (alpha <= 0.85, soft offset <= 0.012)
        if data.get("shadow_enabled"):
            sc = list(data.get("shadow_color", [0.0, 0.0, 0.0, 0.72]))
            if len(sc) < 4:
                sc.append(0.72)
            sc[3] = max(0.32, min(0.85, float(sc[3])))
            data["shadow_color"] = sc
            data["shadow_softness"] = max(0.025, float(data.get("shadow_softness", 0.034)))
            off = data.get("shadow_offset", [0.0, -0.004])
            if abs(float(off[0])) + abs(float(off[1])) > 0.012:
                data["shadow_offset"] = [0.0, -0.004]
        p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        updated += 1
    print(f"Art-directed {updated} presets in {STYLES_DIR}")


if __name__ == "__main__":
    main()
