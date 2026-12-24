"""
Motion Resolve v3.0 — DaVinci Studio Obsidian Dark Theme Tokens & Stylesheets
Neutral broadcast obsidian surfaces with crisp studio vermilion accents.
"""

# 1. DaVinci Studio Obsidian Dark Color Tokens
COLOR_BG_BASE = "#111215"
COLOR_SURFACE_CARD = "#181A1F"
COLOR_SURFACE_ELEVATED = "#20232A"
COLOR_BORDER_SUBTLE = "#2A2E37"
COLOR_BORDER_CARD = "#23262E"
COLOR_ACCENT_ORANGE = "#E8402C"
COLOR_ACCENT_HOVER = "#FF543F"
COLOR_ACCENT_ACTIVE = "#C62E1C"
COLOR_TEXT_PRIMARY = "#F3F4F6"
COLOR_TEXT_SECONDARY = "#9CA3AF"
COLOR_TEXT_MUTED = "#6B7280"
COLOR_PINK = "#FF3B7F"

# Legacy & Semantic Aliases (preserved for full widget & test compatibility)
COLOR_BG = COLOR_BG_BASE
COLOR_CARD = COLOR_SURFACE_CARD
COLOR_CANVAS = "#000000"
COLOR_BORDER = COLOR_BORDER_SUBTLE
COLOR_BORDER_LIGHT = "#3B414E"
COLOR_ORANGE = COLOR_ACCENT_ORANGE
COLOR_ORANGE_HOVER = COLOR_ACCENT_HOVER
COLOR_ORANGE_MUTED = "#311613"
COLOR_TEXT = COLOR_TEXT_PRIMARY
COLOR_MUTED = COLOR_TEXT_SECONDARY

# 2. Pill Stylesheets
STYLE_PILL_ACTIVE = f"""
    QPushButton {{
        background-color: {COLOR_ACCENT_ORANGE};
        color: #ffffff;
        border: 1px solid {COLOR_ACCENT_HOVER};
        border-radius: 7px;
        font-weight: 700;
        font-size: 11px;
        padding: 5px 12px;
    }}
    QPushButton:hover {{
        background-color: {COLOR_ACCENT_HOVER};
    }}
"""

STYLE_PILL_INACTIVE = f"""
    QPushButton {{
        background-color: {COLOR_SURFACE_CARD};
        color: {COLOR_TEXT_SECONDARY};
        border: 1px solid {COLOR_BORDER_SUBTLE};
        border-radius: 7px;
        font-weight: 600;
        font-size: 11px;
        padding: 5px 12px;
    }}
    QPushButton:hover {{
        background-color: {COLOR_SURFACE_ELEVATED};
        color: {COLOR_TEXT_PRIMARY};
        border-color: {COLOR_BORDER_LIGHT};
    }}
"""

# 3. Drawer & Canvas Containers
STYLE_DRAWER_CONTAINER = f"""
    ConvertCaptionsDrawer {{
        background-color: {COLOR_SURFACE_CARD};
        border: 1.5px solid {COLOR_ACCENT_ORANGE};
        border-radius: 12px;
    }}
"""

STYLE_CANVAS_VIEWPORT = f"""
    background-color: #000000;
    border: 1px solid {COLOR_BORDER_SUBTLE};
    border-radius: 16px;
"""

# 4. Outlined & Action Buttons
STYLE_ORANGE_OUTLINE = f"""
    QPushButton {{
        background-color: transparent;
        color: {COLOR_TEXT_PRIMARY};
        border: 1.5px solid {COLOR_ACCENT_ORANGE};
        border-radius: 7px;
        font-weight: 700;
        font-size: 11px;
        padding: 5px 12px;
    }}
    QPushButton:hover {{
        background-color: {COLOR_ORANGE_MUTED};
        border-color: {COLOR_ACCENT_HOVER};
    }}
"""

STYLE_DPAD_NORMAL = f"""
    QPushButton {{
        background-color: {COLOR_SURFACE_CARD};
        color: {COLOR_TEXT_SECONDARY};
        border: 1px solid {COLOR_BORDER_SUBTLE};
        border-radius: 8px;
        font-size: 13px;
        font-weight: 700;
        min-width: 32px;
        max-width: 36px;
        min-height: 30px;
        max-height: 34px;
    }}
    QPushButton:hover {{
        background-color: {COLOR_SURFACE_ELEVATED};
        color: {COLOR_TEXT_PRIMARY};
        border-color: {COLOR_BORDER_LIGHT};
    }}
"""

STYLE_DPAD_ACTIVE = f"""
    QPushButton {{
        background-color: {COLOR_ACCENT_ORANGE};
        color: #ffffff;
        border: 1px solid {COLOR_ACCENT_HOVER};
        border-radius: 8px;
        font-size: 13px;
        font-weight: 800;
        min-width: 32px;
        max-width: 36px;
        min-height: 30px;
        max-height: 34px;
    }}
"""

STYLE_EFFECT_NORMAL = f"""
    QPushButton {{
        background-color: {COLOR_SURFACE_CARD};
        color: {COLOR_TEXT_SECONDARY};
        border: 1px solid {COLOR_BORDER_SUBTLE};
        border-radius: 9px;
        font-size: 11px;
        font-weight: 600;
        padding: 8px 6px;
    }}
    QPushButton:hover {{
        background-color: {COLOR_SURFACE_ELEVATED};
        color: {COLOR_TEXT_PRIMARY};
        border-color: {COLOR_BORDER_LIGHT};
    }}
"""

STYLE_EFFECT_ACTIVE = f"""
    QPushButton {{
        background-color: {COLOR_ACCENT_ORANGE};
        color: #ffffff;
        border: 1px solid {COLOR_ACCENT_HOVER};
        border-radius: 9px;
        font-size: 11px;
        font-weight: 800;
        padding: 8px 6px;
    }}
    QPushButton:hover {{
        background-color: {COLOR_ACCENT_HOVER};
    }}
"""

STYLE_BTN_AUTO = f"""
    QPushButton {{
        background-color: {COLOR_SURFACE_CARD};
        color: {COLOR_TEXT_PRIMARY};
        border: 1.5px solid {COLOR_ACCENT_ORANGE};
        border-radius: 9px;
        font-size: 13px;
        font-weight: 800;
        letter-spacing: 2px;
        padding: 8px 16px;
    }}
    QPushButton:hover {{
        background-color: {COLOR_ACCENT_ORANGE};
        color: #ffffff;
        border-color: {COLOR_ACCENT_HOVER};
    }}
"""

# 5. Master DaVinci Studio Obsidian Stylesheet
STYLE_OBSIDIAN_SHEET = f"""
QWidget {{
    background-color: {COLOR_BG_BASE};
    color: {COLOR_TEXT_PRIMARY};
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    font-size: 11px;
    selection-background-color: {COLOR_ACCENT_ORANGE};
}}

QMainWindow {{
    background-color: {COLOR_BG_BASE};
}}

QFrame#MainContainer {{
    background-color: {COLOR_BG_BASE};
}}

QFrame#PanelCard, QWidget#PanelCard {{
    background-color: {COLOR_SURFACE_CARD};
    border: 1px solid {COLOR_BORDER_SUBTLE};
    border-radius: 10px;
}}

QFrame#PhoneCanvas, QWidget#PhoneCanvas {{
    background-color: #000000;
    border: 1px solid {COLOR_BORDER_SUBTLE};
    border-radius: 14px;
}}

/* Scrollbars */
QScrollBar:vertical {{
    background: #141519;
    width: 6px;
    border-radius: 3px;
}}
QScrollBar::handle:vertical {{
    background: #2E323D;
    border-radius: 3px;
    min-height: 20px;
}}
QScrollBar::handle:vertical:hover {{
    background: {COLOR_ACCENT_ORANGE};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}

/* Tab Bar */
QTabBar {{
    background-color: #16181D;
    border: 1px solid {COLOR_BORDER_SUBTLE};
    border-radius: 10px;
}}
QTabBar::tab {{
    background: transparent;
    color: {COLOR_TEXT_SECONDARY};
    padding: 7px 20px;
    font-size: 12px;
    font-weight: 700;
    border-radius: 8px;
    margin: 2px;
}}
QTabBar::tab:selected {{
    background-color: #252933;
    color: {COLOR_TEXT_PRIMARY};
    border: 1px solid {COLOR_BORDER_LIGHT};
}}
QTabBar::tab:hover {{
    color: {COLOR_TEXT_PRIMARY};
}}

/* Inputs & Combos */
QLineEdit, QTextEdit, QPlainTextEdit {{
    background-color: #14161B;
    color: {COLOR_TEXT_PRIMARY};
    border: 1px solid {COLOR_BORDER_SUBTLE};
    border-radius: 8px;
    padding: 6px 10px;
    font-size: 11px;
}}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
    border: 1.5px solid {COLOR_ACCENT_ORANGE};
}}

QComboBox {{
    background-color: {COLOR_SURFACE_CARD};
    color: {COLOR_TEXT_PRIMARY};
    border: 1px solid {COLOR_BORDER_SUBTLE};
    border-radius: 8px;
    padding: 5px 10px;
    font-size: 11px;
}}
QComboBox:hover {{
    border-color: {COLOR_BORDER_LIGHT};
}}
QComboBox::drop-down {{
    border: none;
    width: 20px;
}}
QComboBox QAbstractItemView {{
    background-color: {COLOR_SURFACE_ELEVATED};
    border: 1px solid {COLOR_BORDER_SUBTLE};
    selection-background-color: {COLOR_ACCENT_ORANGE};
    color: {COLOR_TEXT_PRIMARY};
    border-radius: 6px;
    padding: 4px;
}}

/* Sliders */
QSlider::groove:horizontal {{
    height: 4px;
    background: {COLOR_BORDER_SUBTLE};
    border-radius: 2px;
}}
QSlider::sub-page:horizontal {{
    background: {COLOR_ACCENT_ORANGE};
    border-radius: 2px;
}}
QSlider::handle:horizontal {{
    background: #ffffff;
    border: 1.5px solid {COLOR_ACCENT_ORANGE};
    width: 14px;
    height: 14px;
    margin-top: -5px;
    margin-bottom: -5px;
    border-radius: 7px;
}}
QSlider::handle:horizontal:hover {{
    background: {COLOR_ACCENT_HOVER};
}}

/* CheckBoxes */
QCheckBox {{
    spacing: 7px;
    color: {COLOR_TEXT_SECONDARY};
    font-size: 11px;
    font-weight: 500;
}}
QCheckBox::indicator {{
    width: 14px;
    height: 14px;
    border-radius: 4px;
    border: 1px solid {COLOR_BORDER_SUBTLE};
    background: #14161B;
}}
QCheckBox::indicator:checked {{
    background: {COLOR_ACCENT_ORANGE};
    border-color: {COLOR_ACCENT_ORANGE};
}}

/* Tree / Lists */
QTreeWidget {{
    background-color: #14161B;
    border: 1px solid {COLOR_BORDER_SUBTLE};
    border-radius: 10px;
    color: {COLOR_TEXT_PRIMARY};
    padding: 4px;
}}
QTreeWidget::item {{
    padding: 6px 8px;
    border-radius: 6px;
}}
QTreeWidget::item:selected {{
    background-color: #272B36;
    color: #ffffff;
    border: 1px solid {COLOR_ACCENT_ORANGE};
}}
QTreeWidget::item:hover {{
    background-color: {COLOR_SURFACE_ELEVATED};
}}
QHeaderView::section {{
    background-color: {COLOR_SURFACE_CARD};
    color: {COLOR_TEXT_MUTED};
    font-size: 10px;
    font-weight: 700;
    border: none;
    padding: 4px 8px;
    border-radius: 4px;
}}
"""

MAIN_STYLE = STYLE_OBSIDIAN_SHEET
GLOBAL_QSS = STYLE_OBSIDIAN_SHEET
