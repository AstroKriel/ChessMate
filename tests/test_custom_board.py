import unittest
import chess
from chessmate.board import CustomBoard

class TestCustomBoard(unittest.TestCase):
  def setUp(self):
    ## empty board
    self.empty_board = [["-" for _ in range(8)] for _ in range(8)]
    
  def create_board(self, board):
    return CustomBoard(board)

  ## --------------------------
  ## Wall Interaction Tests
  ## --------------------------
  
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

  ## --------------------------
  ## Display Tests
  ## --------------------------

  def test_display_with_multiple_walls(self):
    board = [row[:] for row in self.empty_board]
    board[2][2] = "#"
    board[3][3] = "#"
    board[4][4] = "#"
    board = self.create_board(board)
    board_str = str(board)
    self.assertIsInstance(board_str, str)
    self.assertIn("#", board_str)

  ## --------------------------
  ## Special Edge Cases
  ## --------------------------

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


if __name__ == "__main__":
  unittest.main()


## end