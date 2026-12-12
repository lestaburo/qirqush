from __future__ import annotations

from pathlib import Path

FONT_CANDIDATES_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
]

FONT_CANDIDATES_REGULAR = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
]

CARD_TTL_SEC = 180.0
CARD_CACHE_MAX = 256
WEATHER_ICONS_DIR = Path("assets/icons/weather")

SNOW_CODES = {71, 73, 75, 77, 85, 86}
STORM_CODES = {95, 96, 99}
RAIN_CODES = {51, 53, 55, 61, 63, 65, 80, 81, 82}
CLOUD_CODES = {1, 2, 3, 45, 48}

BG_COLOR = (15, 16, 19)
PANEL_COLOR = (24, 26, 31)
ROW_BG = (19, 21, 26)
TODAY_BG = (29, 36, 52)
BORDER_COLOR = (46, 50, 59)
TEXT_PRIMARY = (244, 245, 247)
TEXT_MUTED = (156, 163, 175)
ACCENT = (37, 107, 255)

NOW_WIDTH = 1080
NOW_HEIGHT = 640
NOW_PAD = 36
NOW_RADIUS = 28

WEEK_WIDTH = 1280
WEEK_HEIGHT = 680
WEEK_PAD = 28
WEEK_RADIUS = 26
WEEK_ROW_H = 58
WEEK_ROW_GAP = 8