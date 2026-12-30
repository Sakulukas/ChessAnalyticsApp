import json 
from pathlib import Path

FILE = Path(__file__).parent / "saved_games.json"

def load_saved():
    if FILE.exists():
        return json.loads(FILE.read_text())
    return []

def set_saved(game_id, save):
    ids = load_saved()
    if save and game_id not in ids:
        ids.append(game_id)
    elif not save and game_id in ids:
        ids.remove(game_id)
    else:
        return 
    FILE.write_text(json.dumps(ids, indent=2))