import chess
from chessmate import game


def main():
  matrix = [
    [ "#", "#", "#", "#", "#", "#", "#", "#" ],
    [ "#", "#", "#", "#", "#", "#", "#", "#" ],
    [ "#", "#", "#", "#", "#", "#", "#", "#" ],
    [ "-", "n", "b", "-", "k", "#", "#", "#" ],
    [ "p", "p", "p", "p", "p", "#", "#", "#" ],
    [ "-", "-", "-", "-", "-", "#", "#", "#" ],
    [ "P", "P", "P", "P", "P", "#", "#", "#" ],
    [ "R", "N", "B", "Q", "K", "#", "#", "#" ],
  ]
  mode = input("Choose mode: (play/solve): ").strip().lower()
  if mode == "play":
    color = input("Play as (w/b): ").lower()
    human_color = chess.WHITE if color == "w" else chess.BLACK
  else: human_color = None
  chess_game = game.ChessGame(matrix, human_color, mode)
  chess_game.play()


if __name__ == "__main__":
  main()


## end