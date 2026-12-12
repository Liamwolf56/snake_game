import curses
from src.storage import (
    load_saves,
    save_saves,
    get_or_create_player,
    load_scoreboard,
)


def _prompt_player_name(stdscr, current_name):
    sh, sw = stdscr.getmaxyx()
    curses.echo()
    curses.curs_set(1)
    stdscr.clear()
    stdscr.border(0)
    stdscr.addstr(3, 4, "PLAYER SAVE PROFILE", curses.A_BOLD)
    stdscr.addstr(5, 4, f"Current Player: {current_name}")
    stdscr.addstr(7, 4, "Enter player name (new name creates a save slot): ")
    stdscr.refresh()
    raw = stdscr.getstr(8, 4, 24)
    curses.noecho()
    curses.curs_set(0)
    name = raw.decode("utf-8", errors="ignore").strip()
    return name if name else current_name


def lvl_info_str(lvl_cfg):
    if lvl_cfg["level"] >= 30:
        return "MAX (Fill Board!)"
    return str(lvl_cfg["fruits_to_advance"])


def select_level_menu(stdscr, player_profile, assets_data):
    sh, sw = stdscr.getmaxyx()
    unlocked = player_profile.get("unlocked_level", 1)
    selected = max(1, min(unlocked, player_profile.get("current_level", 1)))

    while True:
        stdscr.clear()
        stdscr.border(0)
        stdscr.addstr(2, 4, f"SELECT LEVEL (1 - 30) | Unlocked up to Lv.{unlocked}", curses.A_BOLD)
        stdscr.addstr(3, 4, "Use UP/DOWN or LEFT/RIGHT to pick a level, ENTER to play, B to go back.")

        lvl_cfg = assets_data["levels"][str(selected)]
        stdscr.addstr(5, 4, f"Selected: {lvl_cfg['name']}")
        stdscr.addstr(
            6, 4,
            f"Tick Speed: {lvl_cfg['speed_ms']}ms | Fruits to Next Lv: {lvl_info_str(lvl_cfg)} | Pts/Fruit: {lvl_cfg['points_per_fruit']}"
        )

        col_width = 14
        cols = max(1, (sw - 8) // col_width)
        start_row = 9
        for lvl in range(1, 31):
            idx = lvl - 1
            r = start_row + (idx // cols)
            c = 4 + (idx % cols) * col_width
            if r >= sh - 2 or c + len(f"[Lv.{lvl:02d}]") >= sw - 2:
                continue
            is_unlocked = lvl <= unlocked
            label = f"[Lv.{lvl:02d}]" if is_unlocked else f"(Lv.{lvl:02d})"
            attr = curses.A_REVERSE if lvl == selected else (curses.A_NORMAL if is_unlocked else curses.A_DIM)
            try:
                stdscr.addstr(r, c, label, attr)
            except curses.error:
                pass

        key = stdscr.getch()
        if key == curses.KEY_RIGHT and selected < 30:
            selected += 1
        elif key == curses.KEY_LEFT and selected > 1:
            selected -= 1
        elif key == curses.KEY_DOWN and selected + cols <= 30:
            selected += cols
        elif key == curses.KEY_UP and selected - cols >= 1:
            selected -= cols
        elif key in (10, 13, curses.KEY_ENTER):
            if selected <= unlocked:
                return selected
        elif key in (ord("b"), ord("B"), 27):
            return None


def show_scoreboard(stdscr):
    sh, sw = stdscr.getmaxyx()
    entries = load_scoreboard()

    while True:
        stdscr.clear()
        stdscr.border(0)
        stdscr.addstr(2, 4, "TOP SCOREBOARD", curses.A_BOLD)
        stdscr.addstr(3, 4, "Rank  Player            Score     Lv     Tail    Board     Date")
        stdscr.addstr(4, 4, "-" * min(72, sw - 8))

        if not entries:
            stdscr.addstr(6, 4, "No scores recorded yet. Play a round to claim #1!")
        else:
            for i, item in enumerate(entries[: min(15, sh - 8)], start=1):
                board_tag = "FULL!" if item.get("board_filled") else "No"
                line = (
                    f"{i:<5} {item.get('player', 'Player')[:16]:<17} "
                    f"{item.get('score', 0):<9} {item.get('level', 1):<6} "
                    f"{item.get('tail_length', 0):<7} {board_tag:<9} {item.get('date', '')}"
                )
                try:
                    stdscr.addstr(5 + i, 4, line[: max(1, sw - 8)])
                except curses.error:
                    pass

        stdscr.addstr(sh - 2, 4, "Press B or ENTER to return to Main Menu.")
        key = stdscr.getch()
        if key in (ord("b"), ord("B"), 10, 13, 27):
            return


def main_menu(stdscr, assets_data):
    curses.curs_set(0)
    stdscr.nodelay(False)
    saves_data = load_saves()
    active_name = saves_data.get("active_player", "Player1")
    profile = get_or_create_player(saves_data, active_name)

    options = [
        "Start Game (Current / Unlocked Level)",
        "Choose Level (1 - 30)",
        "Switch / Create Player Save",
        "View Scoreboard",
        "Quit",
    ]
    selected_idx = 0

    while True:
        sh, sw = stdscr.getmaxyx()
        active_name = saves_data.get("active_player", "Player1")
        profile = get_or_create_player(saves_data, active_name)

        stdscr.clear()
        stdscr.border(0)

        stdscr.addstr(2, 4, "SNAKE TERMINAL EDITION (30 LEVELS)", curses.A_BOLD)
        stdscr.addstr(
            4, 4,
            f"Save Slot: {active_name} | Unlocked Lv: {profile['unlocked_level']}/30 | "
            f"Total Score: {profile['total_score']} | Games: {profile['games_played']} | Boards Filled: {profile['boards_filled']}"
        )
        stdscr.addstr(5, 4, "Goal: Eat fruits, grow your tail across 30 levels, and fill the board without biting yourself!")

        for idx, label in enumerate(options):
            attr = curses.A_REVERSE if idx == selected_idx else curses.A_NORMAL
            stdscr.addstr(8 + idx * 2, 6, f" {label} ", attr)

        stdscr.addstr(sh - 2, 4, "UP/DOWN to navigate | ENTER to select")

        key = stdscr.getch()
        if key == curses.KEY_UP:
            selected_idx = (selected_idx - 1) % len(options)
        elif key == curses.KEY_DOWN:
            selected_idx = (selected_idx + 1) % len(options)
        elif key in (10, 13, curses.KEY_ENTER):
            if selected_idx == 0:
                return ("play", saves_data, active_name, profile["current_level"])
            elif selected_idx == 1:
                chosen_lvl = select_level_menu(stdscr, profile, assets_data)
                if chosen_lvl is not None:
                    profile["current_level"] = chosen_lvl
                    save_saves(saves_data)
                    return ("play", saves_data, active_name, chosen_lvl)
            elif selected_idx == 2:
                new_name = _prompt_player_name(stdscr, active_name)
                get_or_create_player(saves_data, new_name)
            elif selected_idx == 3:
                show_scoreboard(stdscr)
            elif selected_idx == 4:
                return ("quit", saves_data, active_name, profile["current_level"])
