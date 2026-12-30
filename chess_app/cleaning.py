"""
1. fetch/load data from 3 places: chess.com, lichess, otb
    1.1 chess.com: calling api.chess.com/pub/player/{username}/games/archives fetches games
    1.2 lichess: lichess.org/api/games/user/{username} the same way
    1.3 collect large file with all the relevant pgns from otb games, import them manually

2. turn PGNs into usable data
    2.1 use python-chess (library)
    2.2 keep clock and evals wherever possible
    2.3 turn position into FEN (one-liner describing boardstate), which can be analyzed by stockfish
    2.4 what to store: games - source, source game ID, players, ratings, date, result, time control, your color and the original PGN
                       positions -game ID, move number, move, FEN, clock and evaluation
    2.5 possible challenges: make certain variables optional, like clock for otb or ratings for otb. mask identity maybe. check for accidentally uploaded duplicates. rating comparisons across platforms, chess.com usually lower than lichess
"""
import json
import io, requests
import chess, chess.pgn
import pandas as pd
from opening_names import find_opening

#1. load dat

HEADERS = {"User-Agent": "MyChessApp/0.1 (contact: you@example.com)"} #for the account

def get(url, headers=None, **kwargs):
    r = requests.get(url, headers={**HEADERS, **(headers or {})}, timeout=120, **kwargs)
    r.raise_for_status()
    return r

def from_chesscom(user):
    arch = f"https://api.chess.com/pub/player/{user.lower()}/games/archives"
    for month in get(arch).json()["archives"]:
        for g in get(month).json()["games"]:
            if g.get("rules") == "chess" and "pgn" in g:  # skip variants
                yield g["pgn"], g["time_class"]


def from_lichess(user):
    r = get(f"https://lichess.org/api/games/user/{user}",
            headers={"Accept": "application/x-ndjson"},   # one JSON game per line
            params={"clocks": "true", "evals": "true", "pgnInJson": "true"})
    for line in r.text.splitlines():
        if not line.strip():
            continue
        g = json.loads(line)
        if g["variant"] == "standard":  # skip variants
            yield g["pgn"], g["speed"]


def from_otb(path):
    with open(path, encoding= "utf-8-sig") as f:
        yield f.read()

#2. clean/turn usable

ME = {"vinospilo", "zaizazai"}

def to_row(pgn, time_class, source):
    game = chess.pgn.read_game(io.StringIO(pgn))
    h = game.headers
    white = h.get("White", "").lower() in ME
    variation = find_opening(game)
    return {
        "source": source,
        "game_id": h.get("Link") or h.get("Site"),
        "played_at": h.get("UTCDate", "") + " " + h.get("UTCTime", ""),
        "time_class": time_class,
        "my_color": "white" if white else "black",
        "opponent": h.get("Black" if white else "White"),
        "my_elo": h.get("WhiteElo" if white else "BlackElo"),
        "opp_elo": h.get("BlackElo" if white else "WhiteElo"),
        "result": h.get("Result"),
        "eco": h.get("ECO"),
        "opening": variation.split(":")[0],   # e.g. Sicilian Defense
        "variation": variation,               # e.g. Sicilian Defense: Najdorf Variation
        "termination": h.get("Termination"),
        "moves": " ".join(m.uci() for m in game.mainline_moves()) + " ",
        "plies": sum(1 for _ in game.mainline_moves()),
        "pgn": pgn,
    }

if __name__ == "__main__":

    games = list(from_chesscom("VinoSpilo"))
    print(len(games))

    ligames = list(from_lichess("zaizazai"))
    print(len(ligames))

    rows = [to_row(p, t, "chess.com") for p, t in games]
    rows += [to_row(p, t, "lichess") for p, t in ligames]
    df = pd.DataFrame(rows)

    df["played_at"] = pd.to_datetime(df["played_at"], format="%Y.%m.%d %H:%M:%S",
                                    errors="coerce", utc=True)
    df["my_elo"] = pd.to_numeric(df["my_elo"], errors="coerce")
    df["opp_elo"] = pd.to_numeric(df["opp_elo"], errors="coerce")

    # same names on both sites
    df["time_class"] = df["time_class"].replace(
        {"correspondence": "daily", "ultraBullet": "bullet"})

    # result from your point of view: 1 win, 0.5 draw, 0 loss
    white_score = df["result"].map({"1-0": 1.0, "0-1": 0.0, "1/2-1/2": 0.5})
    df["my_score"] = white_score.where(df["my_color"] == "white", 1 - white_score)

    # remove or mark problem games
    df = df.drop_duplicates("game_id")
    df = df.dropna(subset=["my_score"])       # unfinished games
    df["too_short"] = df["plies"] < 10        # under 5 moves each
    clean = df[~df["too_short"]]              # implements the definition of too short and remwoves those games

    print(clean)
