import io
from functools import cache

import chess.pgn
import pandas as pd

URL = "https://raw.githubusercontent.com/lichess-org/chess-openings/master/{}.tsv"


@cache   # load the list only once
def load_names():
    names = {}
    for letter in "abcde":
        table = pd.read_csv(URL.format(letter), sep="\t")
        for name, moves in zip(table["name"], table["pgn"]):
            board = chess.pgn.read_game(io.StringIO(moves)).end().board()
            names[board.epd()] = name   # position -> name
    return names


def find_opening(game):
    names = load_names()
    found = "Unknown"
    board = game.board()
    for move in game.mainline_moves():
        board.push(move)
        found = names.get(board.epd(), found)   # keep the last named position
    return found