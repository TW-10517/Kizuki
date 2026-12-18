"""Windows 11 / Teams-like style tokens (D-014), shared by every Kizuki screen.

One type ramp (Fluent 2): caption 12, body 14, subtitle 16, title 20. One button height (32 px).
Widgets pick a style by objectName; avoid inline styles except for per-item colours.
"""
from __future__ import annotations

GROUND = "#F5F5F5"
PANEL = "#FFFFFF"
BORDER = "#E0E0E0"
DIVIDER = "#EBEBEB"
TEXT = "#242424"
TEXT2 = "#616161"
TEXT3 = "#8A8A8A"
ACCENT = "#0F6CBD"
ACCENT_HOVER = "#115EA3"
ACCENT_SOFT = "#EBF3FC"
BAR = "#EBEBEB"
GOOD = "#107C10"
BAD = "#C50F1F"

PRIORITY = {  # strong colour (edge, dot), text, soft background
    "now": ("#C50F1F", "#A4262C", "#FDE7E9"),
    "today": ("#E8A200", "#835B00", "#FFF4CE"),
    "fyi": ("#A0A0A0", "#424242", "#F0F0F0"),
}
LABEL = {"now": "Now", "today": "Today", "fyi": "FYI"}

FONT = "Segoe UI Variable Text, Segoe UI, Yu Gothic UI, Meiryo UI, sans-serif"
ICON_FONT = "Segoe Fluent Icons"          # Windows 11; Windows 10 falls back to the next one
ICON_FONT_OLD = "Segoe MDL2 Assets"
GLYPH = {"briefing": "\uE7C3", "people": "\uE716", "settings": "\uE713", "search": "\uE721",
         "close": "\uE711", "check": "\uE73E", "cross": "\uE711", "copy": "\uE8C8"}


def nice_reason(reason: str) -> str:
    """Rule reasons as a person would say them (the rules keep their own wording for tests and logs)."""
    if reason.startswith("keyword "):
        return reason[len("keyword "):]
    return {"1:1 chat": "Direct", "@mention (name match)": "Mentions you", "Activity: mentioned you": "Mentions you",
            "question": "Question", "frequent sender (approx.)": "Writes often", "busy channel (approx.)": "Busy channel",
            "reaction only": "Reaction only"}.get(reason, reason)


QSS = f"""
* {{ font-family: {FONT}; font-size: 14px; color: {TEXT}; }}
QMainWindow, QDialog, #ground {{ background: {GROUND}; }}
QToolTip {{ background: {PANEL}; color: {TEXT}; border: 1px solid {BORDER}; padding: 4px 8px; font-size: 12px; }}

/* chrome */
#commandBar {{ background: {BAR}; border-bottom: 1px solid {BORDER}; }}
#appName {{ font-size: 14px; font-weight: 600; }}
#rail {{ background: {BAR}; border-right: 1px solid {BORDER}; }}
#railButton {{ border: none; border-left: 3px solid transparent; border-radius: 0; padding: 6px 0 4px 0;
               font-size: 11px; color: {TEXT2}; background: transparent; }}
#railButton:hover {{ color: {TEXT}; background: #E0E0E0; }}
#railButton:checked {{ color: {ACCENT}; border-left: 3px solid {ACCENT}; font-weight: 600; }}

/* type */
#title {{ font-size: 20px; font-weight: 600; }}
#subtitle {{ font-size: 16px; font-weight: 600; }}
#strong {{ font-weight: 600; }}
#muted {{ color: {TEXT2}; font-size: 12px; }}
#body2 {{ color: #424242; }}
#sectionHead {{ font-size: 14px; font-weight: 600; padding: 12px 0 0 0; margin: 0; }}

/* buttons: one height, one radius */
QPushButton {{ min-height: 30px; padding: 0 12px; border-radius: 4px; font-size: 14px; }}
#primary {{ background: {ACCENT}; color: white; border: 1px solid {ACCENT}; font-weight: 600; }}
#primary:hover {{ background: {ACCENT_HOVER}; }}
#primary:disabled {{ background: #E0E0E0; border-color: #E0E0E0; color: {TEXT3}; }}
#secondary {{ background: {PANEL}; border: 1px solid #D1D1D1; }}
#secondary:hover {{ background: #F5F5F5; border-color: #C7C7C7; }}
#secondary:checked {{ background: {ACCENT_SOFT}; color: {ACCENT}; border-color: {ACCENT}; }}
#subtle {{ background: transparent; border: 1px solid transparent; color: {ACCENT}; }}
#subtle:hover {{ background: {ACCENT_SOFT}; }}
#danger {{ background: {PANEL}; border: 1px solid #D1D1D1; color: {BAD}; }}
#danger:hover {{ background: #FDF3F4; border-color: {BAD}; }}
#iconButton {{ min-height: 0; padding: 0; border: none; background: transparent; color: {TEXT2};
               font-family: "{ICON_FONT}", "{ICON_FONT_OLD}"; font-size: 12px; border-radius: 4px; }}
#iconButton:hover {{ background: #EBEBEB; color: {TEXT}; }}
#segment {{ background: {PANEL}; border: 1px solid #D1D1D1; border-radius: 0; padding: 0 16px; }}
#segment:checked {{ background: {ACCENT_SOFT}; color: {ACCENT}; border-color: {ACCENT}; font-weight: 600; }}
#tab {{ min-height: 28px; border: none; border-bottom: 2px solid transparent; border-radius: 0;
        padding: 0 4px; margin-right: 12px; color: {TEXT2}; background: transparent; }}
#tab:checked {{ color: {TEXT}; font-weight: 600; border-bottom: 2px solid {ACCENT}; }}

/* surfaces */
#card {{ background: {PANEL}; border: 1px solid {BORDER}; border-radius: 8px; }}
#chip {{ background: #F0F0F0; color: #424242; border-radius: 4px; padding: 1px 6px; font-size: 12px; }}
#tag {{ background: #F0F0F0; border-radius: 4px; }}
#keycap {{ background: {PANEL}; border: 1px solid #D1D1D1; border-bottom: 2px solid #C7C7C7; border-radius: 4px;
           padding: 2px 8px; font-size: 12px; font-weight: 600; }}
#noteWarn {{ background: #FFF9E5; color: #6B4500; border: 1px solid #F3E2B5; border-radius: 4px;
             padding: 8px 12px; font-size: 12px; }}
#noteInfo {{ background: {ACCENT_SOFT}; color: #0C3B5E; border: 1px solid #C7DEF5; border-radius: 4px;
             padding: 8px 12px; font-size: 12px; }}
#matchRow {{ background: {PANEL}; border: none; border-top: 1px solid {DIVIDER}; }}
#matchRow:hover {{ background: #FAFAFA; }}

/* inputs */
QSpinBox {{ min-height: 30px; }}
QLineEdit, QComboBox, QKeySequenceEdit QLineEdit {{
    background: {PANEL}; border: 1px solid #D1D1D1; border-bottom: 1px solid #8A8A8A; border-radius: 4px;
    padding: 0 8px; min-height: 30px; selection-background-color: {ACCENT}; }}
QLineEdit:focus, QComboBox:focus {{ border-bottom: 2px solid {ACCENT}; }}
#askBox {{ border-bottom: 1px solid #D1D1D1; padding-left: 4px; }}
#askBox:focus {{ border: 1px solid {ACCENT}; border-bottom: 2px solid {ACCENT}; }}
QComboBox::drop-down {{ border: none; width: 24px; }}
QComboBox QAbstractItemView {{ background: {PANEL}; border: 1px solid {BORDER}; selection-background-color: {ACCENT_SOFT};
                               selection-color: {TEXT}; outline: 0; }}

/* scrolling */
QScrollArea {{ border: none; background: transparent; }}
QScrollArea > QWidget > QWidget {{ background: transparent; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: #C2C2C2; border-radius: 3px; min-height: 32px; }}
QScrollBar::handle:vertical:hover {{ background: #9E9E9E; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: #C2C2C2; border-radius: 3px; min-width: 32px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
QMessageBox QPushButton {{ min-width: 80px; background: {PANEL}; border: 1px solid #D1D1D1; }}
"""


def glyph_icon(name: str, size: int = 20, color: str = TEXT2, on_color: str | None = None):
    """A Fluent system icon drawn from the Windows icon font (no image files to ship)."""
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPixmap

    def draw(c):
        pm = QPixmap(size * 2, size * 2)
        pm.setDevicePixelRatio(2)
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        f = QFont(ICON_FONT)
        f.setFamilies([ICON_FONT, ICON_FONT_OLD])
        f.setPixelSize(int(size * 0.8))
        p.setFont(f)
        p.setPen(QColor(c))
        p.drawText(0, 0, size, size, Qt.AlignCenter, GLYPH[name])
        p.end()
        return pm

    icon = QIcon()
    icon.addPixmap(draw(color), QIcon.Normal, QIcon.Off)
    icon.addPixmap(draw(on_color or color), QIcon.Normal, QIcon.On)
    return icon
