import io

import chess
import chess.engine
import chess.pgn
import streamlit as st

STOCKFISH = r"C:\Users\lukas\Downloads\stockfish\stockfish-windows-x86-64-universal.exe"   

def chances(info, color):
    """Expected result for one player: 0 = lost, 0.5 = equal, 1 = won."""
    return info["score"].pov(color).wdl(model="lichess").expectation()


def draw_best_move(node, info):
    if "pv" in info:   # missing when the game is over
        best = info["pv"][0]
        node.set_arrows([(best.from_square, best.to_square)])


@st.cache_data(show_spinner="Stockfish is thinking...")
def analyse(pgn, seconds=0.1):
    game = chess.pgn.read_game(io.StringIO(pgn))
    limit = chess.engine.Limit(time=seconds)
    mistakes = []
    white_chances = []

    with chess.engine.SimpleEngine.popen_uci(STOCKFISH) as engine:
        before = engine.analyse(game.board(), limit)
        draw_best_move(game, before)

        for node in game.mainline():
            after = engine.analyse(node.board(), limit)
            draw_best_move(node, after)
            white_chances.append(chances(after, chess.WHITE) * 100)

            player = not node.turn()   # the one who just moved
            lost = chances(before, player) - chances(after, player)
            best = before["pv"][0]

            if node.move != best and lost >= 0.05:
                if lost >= 0.15:
                    verdict, symbol = "Blunder", chess.pgn.NAG_BLUNDER
                elif lost >= 0.10:
                    verdict, symbol = "Mistake", chess.pgn.NAG_MISTAKE
                else:
                    verdict, symbol = "Inaccuracy", chess.pgn.NAG_DUBIOUS_MOVE

                better = node.parent.board().san(best)
                node.nags.add(symbol)   # shows as ??, ? or ?!
                node.comments.append(f"{verdict}. Better was {better}.")
                mistakes.append({
                    "move": (node.ply() + 1) // 2,
                    "player": "white" if player == chess.WHITE else "black",
                    "played": node.san(),
                    "better": better,
                    "verdict": verdict,
                })

            before = after

    return str(game), mistakes, white_chances