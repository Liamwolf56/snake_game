import json
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
SAVES_FILE = os.path.join(DATA_DIR, "saves.json")
SCOREBOARD_FILE = os.path.join(DATA_DIR, "scoreboard.json")


def _ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)


def load_saves():
    _ensure_data_dir()
    if os.path.exists(SAVES_FILE):
        try:
            with open(SAVES_FILE, "r") as f:
                data = json.load(f)
                if "players" in data:
                    return data
        except (json.JSONDecodeError, OSError):
            pass
    default_data = {
        "active_player": "Player1",
        "players": {
            "Player1": {
                "unlocked_level": 1,
                "current_level": 1,
                "total_score": 0,
                "games_played": 0,
                "boards_filled": 0,
            }
        },
    }
    save_saves(default_data)
    return default_data


def save_saves(data):
    _ensure_data_dir()
    with open(SAVES_FILE, "w") as f:
        json.dump(data, f, indent=2)


def get_or_create_player(saves_data, player_name):
    clean_name = player_name.strip() or "Player1"
    if clean_name not in saves_data["players"]:
        saves_data["players"][clean_name] = {
            "unlocked_level": 1,
            "current_level": 1,
            "total_score": 0,
            "games_played": 0,
            "boards_filled": 0,
        }
    saves_data["active_player"] = clean_name
    save_saves(saves_data)
    return saves_data["players"][clean_name]


def update_player_progress(saves_data, player_name, level_reached, run_score, won_board):
    profile = get_or_create_player(saves_data, player_name)
    profile["games_played"] += 1
    profile["total_score"] += run_score
    if level_reached > profile["unlocked_level"]:
        profile["unlocked_level"] = min(30, level_reached)
    profile["current_level"] = min(30, level_reached)
    if won_board:
        profile["boards_filled"] += 1
    save_saves(saves_data)


def load_scoreboard():
    _ensure_data_dir()
    if os.path.exists(SCOREBOARD_FILE):
        try:
            with open(SCOREBOARD_FILE, "r") as f:
                data = json.load(f)
                if isinstance(data, dict) and isinstance(data.get("entries"), list):
                    return data["entries"]
        except (json.JSONDecodeError, OSError):
            pass
    save_scoreboard([])
    return []


def save_scoreboard(entries):
    _ensure_data_dir()
    with open(SCOREBOARD_FILE, "w") as f:
        json.dump({"entries": entries}, f, indent=2)


def record_score(player_name, score, level_reached, tail_length, board_filled):
    entries = load_scoreboard()
    entries.append({
        "player": player_name,
        "score": score,
        "level": level_reached,
        "tail_length": tail_length,
        "board_filled": board_filled,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
    })
    entries.sort(key=lambda item: (-item["score"], -item["level"], -item["tail_length"]))
    top_entries = entries[:15]
    save_scoreboard(top_entries)
    return top_entries
