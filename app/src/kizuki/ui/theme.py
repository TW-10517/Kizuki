"""Windows 11 style tokens (D-014), shared by every Kizuki screen."""

GROUND = "#F3F3F3"
PANEL = "#FFFFFF"
BORDER = "#E5E5E5"
TEXT = "#242424"
TEXT2 = "#616161"
ACCENT = "#0F6CBD"
ACCENT_HOVER = "#0C5598"
BAR = "#EBEBEB"

PRIORITY = {  # dot, text, chip background
    "now": ("#C4314B", "#A4262C", "#FDE7E9"),
    "today": ("#E8A200", "#835B00", "#FFF4CE"),
    "fyi": ("#8A8A8A", "#424242", "#F0F0F0"),
}
LABEL = {"now": "Now", "today": "Today", "fyi": "FYI"}

FONT = "Segoe UI Variable Text, Segoe UI, Noto Sans JP, Yu Gothic UI, sans-serif"

QSS = f"""
* {{ font-family: {FONT}; color: {TEXT}; }}
QMainWindow, #ground {{ background: {GROUND}; }}
#commandBar {{ background: {BAR}; border-bottom: 1px solid #E0E0E0; }}
#rail {{ background: {BAR}; }}
#railButton {{ border: none; border-radius: 6px; padding: 6px 2px; font-size: 11px; color: #424242; background: transparent; }}
#railButton:hover {{ background: #E0E0E0; }}
#railButton:checked {{ background: {PANEL}; color: {ACCENT}; font-weight: 600; }}
#primary {{ background: {ACCENT}; color: white; border: none; border-radius: 6px; padding: 7px 16px; font-weight: 600; font-size: 14px; }}
#primary:hover {{ background: {ACCENT_HOVER}; }}
#primary:disabled {{ background: #E0E0E0; color: {TEXT2}; }}
#secondary {{ background: {PANEL}; border: 1px solid #D1D1D1; border-radius: 6px; padding: 6px 14px; font-size: 13px; }}
#secondary:hover {{ background: #F5F5F5; }}
#card {{ background: {PANEL}; border: 1px solid {BORDER}; border-radius: 8px; }}
#muted {{ color: {TEXT2}; font-size: 12px; }}
#h1 {{ font-size: 24px; font-weight: 600; }}
#h2 {{ font-size: 15px; font-weight: 600; }}
QScrollArea {{ border: none; background: transparent; }}
QScrollArea > QWidget > QWidget {{ background: transparent; }}
"""
