## ###############################################################
## DEPENDENCIES
## ###############################################################
import time
import chess
import random
from . import board


## ###############################################################
## MANAGE CHESS GAME
## ###############################################################
class ChessGame:
  def __init__(self, board, human_color=chess.WHITE, mode="play"):
    self.board = board.CustomBoard(board)
    self.human_color = human_color
    self.mode = mode

  def play(self):
    while not self.board.board.is_game_over():
      print("\Board after {} move:")
      print(self.board)
      if self.mode == "solve" or self.board.board.turn != self.human_color:
        self._engine_turn()
      else: self._human_turn()
    self._game_over()

  def _human_turn(self):
    legal_moves = self.board.generate_legal_moves()
    print("\nYour legal moves:", [move.uci() for move in legal_moves])
    while True:
      try:
        move = input("Your move: ")
        chess_move = self.board.board.parse_uci(move)
        if chess_move in legal_moves:
          self.board.board.push(chess_move)
          break
        else: print("Illegal move (blocked by wall or invalid)!")
      except: print("Invalid move format!")

  def _engine_turn(self):
    print("\nEngine thinking...")
    legal_moves = self.board.generate_legal_moves()
    move = random.choice(list(legal_moves))
    print(f"Engine plays: {move.uci()}")
    self.board.board.push(move)
    if self.mode == "solve": time.sleep(1) # 1 second pause between moves

  def _game_over(self):
    print("\nGame Over!")
    print("Result:", self.board.board.result())


## END OF MODULE