import curses
import random

def main(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.timeout(100)

    sh, sw = stdscr.getmaxyx()
    if sh < 20 or sw < 40:
        stdscr.nodelay(False)
        stdscr.addstr(0, 0, "Terminal window is too small! Resize to at least 40x20.")
        stdscr.getch()
        return

    win = curses.newwin(sh, sw, 0, 0)
    win.keypad(True)
    win.nodelay(True)
    win.timeout(100)

    max_y = sh - 2
    max_x = sw - 2
    total_cells = max_y * max_x

    init_y = sh // 2
    init_x = sw // 2
    snake = [
        [init_y, init_x],
        [init_y, init_x - 1],
        [init_y, init_x - 2]
    ]
    current_dir = curses.KEY_RIGHT

    def spawn_fruit():
        while True:
            fy = random.randint(1, max_y)
            fx = random.randint(1, max_x)
            if [fy, fx] not in snake:
                return [fy, fx]

    fruit = spawn_fruit()
    score = 0

    while True:
        win.clear()
        win.border(0)
        win.addstr(0, 2, f" Snake Game | Score: {score} | Tail: {len(snake)}/{total_cells} ")
        win.addch(fruit[0], fruit[1], '*', curses.A_BOLD)

        for i, segment in enumerate(snake):
            char = '@' if i == 0 else '#'
            win.addch(segment[0], segment[1], char)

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
            elif key == ord('q'):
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

        if head[0] == 0 or head[0] == sh - 1 or head[1] == 0 or head[1] == sw - 1:
            break

        if head in snake:
            break

        snake.insert(0, head)

        if head == fruit:
            score += 10
            if len(snake) >= total_cells:
                break
            fruit = spawn_fruit()
        else:
            snake.pop()

        win.refresh()

    win.nodelay(False)
    win.clear()
    win.border(0)
    if len(snake) >= total_cells:
        win.addstr(sh // 2, (sw // 2) - 12, "YOU WIN! BOARD FILLED!", curses.A_BOLD)
    else:
        win.addstr(sh // 2, (sw // 2) - 6, "GAME OVER!", curses.A_BOLD)
    win.addstr(sh // 2 + 1, (sw // 2) - 15, f"Final Score: {score} | Length: {len(snake)}")
    win.addstr(sh // 2 + 3, (sw // 2) - 17, "Press any key to exit.")
    win.getch()

if __name__ == "__main__":
    curses.wrapper(main)
