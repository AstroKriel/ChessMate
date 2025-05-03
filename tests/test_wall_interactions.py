## ###############################################################
## DEPENDENCIES
## ###############################################################
import chess
import unittest
from base_test_board import BaseTestBoard


## ###############################################################
## TESTS
## ###############################################################
class TestWallInteractions(BaseTestBoard):

  def test_wall_on_destination_square(self):
    board = [row[:] for row in self.empty_board]
    board[3][4] = "#" # Wall at e5
    board = self.create_board(board)
    board.board.set_piece_at(chess.E4, chess.Piece(chess.ROOK, chess.WHITE))
    move = chess.Move.from_uci("e4e5")
    board.board.turn = chess.WHITE
    self.assertNotIn(move, board.generate_legal_moves())

  def test_rook_cannot_pass_through_wall(self):
    board = [row[:] for row in self.empty_board]
    board[3][4] = "#" # Wall at e5
    board = self.create_board(board)
    board.board.set_piece_at(chess.E1, chess.Piece(chess.ROOK, chess.WHITE))
    move = chess.Move.from_uci("e1e8")
    board.board.turn = chess.WHITE
    self.assertNotIn(move, board.generate_legal_moves())

  def test_bishop_cannot_pass_through_wall(self):
    board = [row[:] for row in self.empty_board]
    board[5][5] = "#" # Wall at f3
    board = self.create_board(board)
    board.board.set_piece_at(chess.E2, chess.Piece(chess.BISHOP, chess.WHITE))
    move = chess.Move.from_uci("e2h5")
    board.board.turn = chess.WHITE
    self.assertNotIn(move, board.generate_legal_moves())

  def test_queen_cannot_pass_through_wall_straight(self):
    board = [row[:] for row in self.empty_board]
    board[2][3] = "#" # Wall at d6
    board = self.create_board(board)
    board.board.set_piece_at(chess.D1, chess.Piece(chess.QUEEN, chess.WHITE))
    move = chess.Move.from_uci("d1d8")
    board.board.turn = chess.WHITE
    self.assertNotIn(move, board.generate_legal_moves())

  def test_queen_cannot_pass_through_wall_diagonal(self):
    board = [row[:] for row in self.empty_board]
    board[5][5] = "#" # Wall at f3
    board = self.create_board(board)
    board.board.set_piece_at(chess.E2, chess.Piece(chess.QUEEN, chess.WHITE))
    move = chess.Move.from_uci("e2h5")
    board.board.turn = chess.WHITE
    self.assertNotIn(move, board.generate_legal_moves())

  def test_knight_can_jump_over_wall(self):
    board = [row[:] for row in self.empty_board]
    board[5][5] = "#" # Wall at f3
    board = self.create_board(board)
    board.board.set_piece_at(chess.E1, chess.Piece(chess.KNIGHT, chess.WHITE))
    move = chess.Move.from_uci("e1d3") # Knight jumps over f2
    board.board.turn = chess.WHITE
    self.assertIn(move, board.generate_legal_moves())

  def test_knight_cannot_land_on_wall(self):
    board = [row[:] for row in self.empty_board]
    board[2][2] = "#" # Wall at c6
    board = self.create_board(board)
    board.board.set_piece_at(chess.D4, chess.Piece(chess.KNIGHT, chess.WHITE))
    move = chess.Move.from_uci("d4c6")
    board.board.turn = chess.WHITE
    self.assertNotIn(move, board.generate_legal_moves())

  def test_pawn_blocked_by_wall_in_front(self):
    board = [row[:] for row in self.empty_board]
    board[5][4] = "#" # Wall at e3
    board = self.create_board(board)
    board.board.set_piece_at(chess.E2, chess.Piece(chess.PAWN, chess.WHITE))
    move = chess.Move.from_uci("e2e3")
    board.board.turn = chess.WHITE
    self.assertNotIn(move, board.generate_legal_moves())

  def test_pawn_cannot_capture_onto_wall(self):
    board = [row[:] for row in self.empty_board]
    board[5][3] = "#" # Wall at d3
    board = self.create_board(board)
    board.board.set_piece_at(chess.E2, chess.Piece(chess.PAWN, chess.WHITE))
    move = chess.Move.from_uci("e2d3")
    board.board.turn = chess.WHITE
    self.assertNotIn(move, board.generate_legal_moves())

  def test_king_cannot_step_onto_wall(self):
    board = [row[:] for row in self.empty_board]
    board[7][5] = "#" # Wall at f1
    board = self.create_board(board)
    board.board.set_piece_at(chess.E1, chess.Piece(chess.KING, chess.WHITE))
    move = chess.Move.from_uci("e1f1")
    board.board.turn = chess.WHITE
    self.assertNotIn(move, board.generate_legal_moves())


## ###############################################################
## TESTS ENTRY POINT
## ###############################################################
if __name__ == "__main__":
  unittest.main()


## END OF TESTS