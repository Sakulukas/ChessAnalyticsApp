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

games = list(from_chesscom("VinoSpilo"))
print(len(games))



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
            
ligames = list(from_lichess("zaizazai"))
print(len(ligames))

def from_otb(path):
    with open(path, encoding= "utf-8-sig") as f:
        yield f.read()

#2. clean/turn usable


