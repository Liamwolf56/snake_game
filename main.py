import curses
from src.assets_loader import load_game_assets, init_color_pairs
from src.menus import main_menu
from src.game_engine import run_game


def app(stdscr):
    assets_data = load_game_assets()
    color_pairs = init_color_pairs(assets_data.get("color_themes", []))

    while True:
        action, saves_data, player_name, level_to_start = main_menu(stdscr, assets_data)
        if action == "quit":
            break
        if action == "play":
            run_game(
                stdscr=stdscr,
                assets_data=assets_data,
                color_pairs=color_pairs,
                saves_data=saves_data,
                player_name=player_name,
                start_level=level_to_start,
            )


if __name__ == "__main__":
    curses.wrapper(app)
