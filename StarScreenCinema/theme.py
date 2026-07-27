"""Visual theme constants matching StarScreen UI designs."""

from __future__ import annotations

import os

# Canvas / surfaces
BG = "#061421"
BG_DEEP = "#0B1D2C"
PANEL = "#0E2132"
PANEL_ALT = "#10283A"
SIDEBAR = "#0A1824"
INPUT_BG = "#0A1722"

# Accents
GOLD = "#E8B94C"
GOLD_HOVER = "#F4C95D"
GOLD_DIM = "#B8923A"

# Text
TEXT = "#F5F7FA"
TEXT_SECONDARY = "#AAB5C2"
TEXT_MUTED = "#7A8794"

# Borders / states
BORDER = "#344454"
BORDER_LIGHT = "#3E5163"
GREEN = "#7DBE45"
RED = "#9C2534"
RED_SOFT = "#C24A57"
BLUE_ACCENT = "#4A90C8"
WHEELCHAIR = "#5B8FA8"

# Prefer Segoe UI on Windows; DejaVu Sans is widely available on Linux.
FONT_FAMILY = "Segoe UI" if os.name == "nt" else "DejaVu Sans"
FONT_FALLBACK = "DejaVu Sans"

FONT_TITLE = (FONT_FAMILY, 28, "bold")
FONT_H1 = (FONT_FAMILY, 22, "bold")
FONT_H2 = (FONT_FAMILY, 16, "bold")
FONT_H3 = (FONT_FAMILY, 14, "bold")
FONT_BODY = (FONT_FAMILY, 12)
FONT_BODY_BOLD = (FONT_FAMILY, 12, "bold")
FONT_SMALL = (FONT_FAMILY, 10)
FONT_SMALL_BOLD = (FONT_FAMILY, 10, "bold")
FONT_BRAND = (FONT_FAMILY, 11, "bold")
FONT_GOLD_TOTAL = (FONT_FAMILY, 20, "bold")

SIDEBAR_WIDTH = 210
TOPBAR_HEIGHT = 56
WINDOW_SIZE = "1440x1024"
MIN_SIZE = (1200, 800)
