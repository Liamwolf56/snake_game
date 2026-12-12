import curses
import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEMES_FILE = os.path.join(BASE_DIR, "assets", "themes.json")

COLOR_MAP = {
    "BLACK": curses.COLOR_BLACK,
    "RED": curses.COLOR_RED,
    "GREEN": curses.COLOR_GREEN,
    "YELLOW": curses.COLOR_YELLOW,
    "BLUE": curses.COLOR_BLUE,
    "MAGENTA": curses.COLOR_MAGENTA,
    "CYAN": curses.COLOR_CYAN,
    "WHITE": curses.COLOR_WHITE,
}


def load_game_assets():
    with open(THEMES_FILE, "r") as f:
        return json.load(f)


def init_color_pairs(color_themes):
    if not curses.has_colors():
        return {}
    curses.start_color()
    curses.use_default_colors()
    pairs = {}
    pair_id = 1
    for idx, theme in enumerate(color_themes):
        snake_pair = pair_id
        fruit_pair = pair_id + 1
        border_pair = pair_id + 2
        ui_pair = pair_id + 3
        pair_id += 4

        curses.init_pair(snake_pair, COLOR_MAP.get(theme["snake_fg"], curses.COLOR_GREEN), -1)
        curses.init_pair(fruit_pair, COLOR_MAP.get(theme["fruit_fg"], curses.COLOR_RED), -1)
        curses.init_pair(border_pair, COLOR_MAP.get(theme["border_fg"], curses.COLOR_WHITE), -1)
        curses.init_pair(ui_pair, COLOR_MAP.get(theme["ui_fg"], curses.COLOR_WHITE), -1)

        pairs[idx] = {
            "snake": curses.color_pair(snake_pair) | curses.A_BOLD,
            "fruit": curses.color_pair(fruit_pair) | curses.A_BOLD,
            "border": curses.color_pair(border_pair),
            "ui": curses.color_pair(ui_pair),
        }
    return pairs
