import curses
import random
from src.storage import update_player_progress, record_score


def get_head_char(direction, head_chars):
    if direction == curses.KEY_RIGHT:
        return head_chars.get("right", ">")
    if direction == curses.KEY_LEFT:
        return head_chars.get("left", "<")
    if direction == curses.KEY_UP:
        return head_chars.get("up", "^")
    if direction == curses.KEY_DOWN:
        return head_chars.get("down", "v")
    return "@"


def run_game(stdscr, assets_data, color_pairs, saves_data, player_name, start_level=1):
    curses.curs_set(0)
    sh, sw = stdscr.getmaxyx()

    if sh < 20 or sw < 45:
        stdscr.nodelay(False)
        stdscr.clear()
        stdscr.addstr(0, 0, "Terminal too small! Resize to at least 45x20 and press any key.")
        stdscr.getch()
        return

    win = curses.newwin(sh, sw, 0, 0)
    win.keypad(True)
    win.nodelay(True)

    max_y = sh - 2
    max_x = sw - 2
    total_cells = max_y * max_x

    current_level = max(1, min(30, start_level))
    levels_cfg = assets_data["levels"]
    asset_cfg = assets_data["assets"]
    color_themes = assets_data["color_themes"]

    init_y = sh // 2
    init_x = sw // 2
    snake = [
        [init_y, init_x],
        [init_y, max(1, init_x - 1)],
        [init_y, max(1, init_x - 2)],
    ]
    current_dir = curses.KEY_RIGHT

    def spawn_fruit():
        empty_spots = []
        for y in range(1, max_y + 1):
            for x in range(1, max_x + 1):
                if [y, x] not in snake:
                    empty_spots.append([y, x])
        if not empty_spots:
            return None
        return random.choice(empty_spots)

    fruit = spawn_fruit()
    score = 0
    fruits_eaten_in_level = 0
    board_filled = False
    level_banner_ticks = 12

    while True:
        lvl_info = levels_cfg[str(current_level)]
        win.timeout(lvl_info["speed_ms"])

        theme_idx = lvl_info["theme_index"]
        palette = color_pairs.get(theme_idx, {
            "snake": curses.A_BOLD,
            "fruit": curses.A_BOLD,
            "border": curses.A_NORMAL,
            "ui": curses.A_NORMAL,
        })
        theme_name = color_themes[theme_idx]["name"]

        win.clear()
        try:
            win.attron(palette["border"])
            win.border(0)
            win.attroff(palette["border"])
        except curses.error:
            pass

        hud = (
            f" {player_name} | Lv.{current_level}/30 ({theme_name}) | "
            f"Score: {score} | Tail: {len(snake)}/{total_cells} | "
            f"Next Lv: {fruits_eaten_in_level}/{lvl_info['fruits_to_advance']} "
        )
        try:
            win.addstr(0, 2, hud[: max(1, sw - 4)], palette["ui"])
        except curses.error:
            pass

        if fruit:
            fruit_char = asset_cfg["fruit_chars"][(current_level - 1) % len(asset_cfg["fruit_chars"])]
            try:
                win.addch(fruit[0], fruit[1], fruit_char, palette["fruit"])
            except curses.error:
                pass

        for idx, segment in enumerate(snake):
            if idx == 0:
                seg_char = get_head_char(current_dir, asset_cfg["head_chars"])
            elif idx == len(snake) - 1 and len(snake) > 2:
                seg_char = asset_cfg["tail_char"]
            else:
                seg_char = asset_cfg["body_char"]
            try:
                win.addch(segment[0], segment[1], seg_char, palette["snake"])
            except curses.error:
                pass

        if level_banner_ticks > 0:
            banner = f" LEVEL {current_level}: {lvl_info['name']} "
            bx = max(2, (sw - len(banner)) // 2)
            try:
                win.addstr(1, bx, banner[: max(1, sw - 4)], palette["ui"] | curses.A_BOLD)
            except curses.error:
                pass
            level_banner_ticks -= 1

        key = win.getch()
        if key != -1:
            if key == curses.KEY_UP and current_dir != curses.KEY_DOWN:
                current_dir = key
            elif key == curses.KEY_DOWN and current_dir != curses.KEY_UP:
                current_dir = key
            elif key == curses.KEY_LEFT and current_dir != curses.KEY_RIGHT:
                current_dir = key
            elif key == curses.KEY_RIGHT and current_dir != curses.KEY_LEFT:
                current_dir = key
            elif key in (ord("q"), ord("Q")):
                break

        head = [snake[0][0], snake[0][1]]
        if current_dir == curses.KEY_UP:
            head[0] -= 1
        elif current_dir == curses.KEY_DOWN:
            head[0] += 1
        elif current_dir == curses.KEY_LEFT:
            head[1] -= 1
        elif current_dir == curses.KEY_RIGHT:
            head[1] += 1

        if head[0] <= 0 or head[0] >= sh - 1 or head[1] <= 0 or head[1] >= sw - 1:
            break

        will_eat = (fruit is not None and head == fruit)
        body_to_check = snake if will_eat else snake[:-1]
        if head in body_to_check:
            break

        snake.insert(0, head)

        if will_eat:
            score += lvl_info["points_per_fruit"]
            fruits_eaten_in_level += 1

            if len(snake) >= total_cells:
                board_filled = True
                break

            if current_level < 30 and fruits_eaten_in_level >= lvl_info["fruits_to_advance"]:
                current_level += 1
                fruits_eaten_in_level = 0
                level_banner_ticks = 14

            fruit = spawn_fruit()
            if fruit is None:
                board_filled = True
                break
        else:
            snake.pop()

        win.refresh()

    update_player_progress(saves_data, player_name, current_level, score, board_filled)
    record_score(player_name, score, current_level, len(snake), board_filled)

    win.nodelay(False)
    win.clear()
    win.border(0)

    title = "VICTORY! ENTIRE BOARD FILLED WITH YOUR TAIL!" if board_filled else "GAME OVER!"
    stats_line = f"Player: {player_name} | Score: {score} | Level: {current_level}/30 | Tail: {len(snake)}/{total_cells}"
    exit_line = "Press any key to return to the Main Menu."

    try:
        win.addstr(sh // 2 - 1, max(2, (sw - len(title)) // 2), title, curses.A_BOLD)
        win.addstr(sh // 2 + 1, max(2, (sw - len(stats_line)) // 2), stats_line)
        win.addstr(sh // 2 + 3, max(2, (sw - len(exit_line)) // 2), exit_line)
    except curses.error:
        pass
    win.getch()
