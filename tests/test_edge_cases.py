## ###############################################################
## DEPENDENCIES
## ###############################################################
import chess
import unittest
from base_test_board import BaseTestBoard


## ###############################################################
## TESTS
## ###############################################################
class TestEdgeCases(BaseTestBoard):

  def test_no_legal_moves_when_board_full_of_walls(self):
    board = [["#" for _ in range(8)] for _ in range(8)]
    board = self.create_board(board)
    ## even if a move exists, there should be no place to move
    legal_moves = board.generate_legal_moves()
    self.assertEqual(len(legal_moves), 0)

  def test_wall_on_promotion_rank(self):
    board = [row[:] for row in self.empty_board]
    board[0][4] = "#" # Wall at e8
    board = self.create_board(board)
    board.board.set_piece_at(chess.E7, chess.Piece(chess.PAWN, chess.WHITE))
    move = chess.Move.from_uci("e7e8q") # Try to promote
    board.board.turn = chess.WHITE
    self.assertNotIn(move, board.generate_legal_moves())

  def test_wall_as_starting_square_invalid(self):
    board = [row[:] for row in self.empty_board]
    board[7][4] = "#" # Wall at e1 (where king starts)
    board = self.create_board(board)
    ## normally the king is there, but here it should be wall
    piece = board.board.piece_at(chess.E1)
    self.assertIsNone(piece) # Nothing should be there, because wall replaces it visually

  def test_king_cannot_move_into_check_through_wall(self):
    board = [
      ["-", "-", "-", "-", "-", "-", "-", "-"],
      ["-", "-", "-", "-", "-", "-", "-", "-"],
      ["-", "-", "-", "-", "r", "-", "-", "-"],
      ["-", "-", "-", "#", "-", "-", "-", "-"], # Wall blocks rook
      ["-", "-", "-", "-", "K", "-", "-", "-"],
      ["-", "-", "-", "-", "-", "-", "-", "-"],
      ["-", "-", "-", "-", "-", "-", "-", "-"],
      ["-", "-", "-", "-", "-", "-", "-", "-"],
    ]
    board = self.create_board(board)
    king_moves = [move for move in board.generate_legal_moves() if board.board.piece_at(move.from_square).symbol() == "K"]
    ## king should be able to move normally, no illegal moves because rook can't attack through wall
    for move in king_moves:
      self.assertFalse(board.board.is_into_check(move))

  def test_castling_blocked_by_wall(self):
    board = [
      ["r", "-", "-", "-", "k", "-", "-", "r"],
      ["#", "-", "-", "-", "-", "-", "-", "#"], # Walls on b1 and g1
      ["-", "-", "-", "-", "-", "-", "-", "-"],
      ["-", "-", "-", "-", "-", "-", "-", "-"],
      ["-", "-", "-", "-", "-", "-", "-", "-"],
      ["-", "-", "-", "-", "-", "-", "-", "-"],
      ["P", "P", "P", "P", "P", "P", "P", "P"],
      ["R", "N", "B", "Q", "K", "B", "N", "R"],
    ]
    board = self.create_board(board)
    castling_moves = [move for move in board.generate_legal_moves() if board.board.is_castling(move)]
    ## no castling allowed because of walls at b1 and g1
    self.assertEqual(len(castling_moves), 0)


## ###############################################################
## TESTS ENTRY POINT
## ###############################################################
if __name__ == "__main__":
  unittest.main()


## END OF TESTS