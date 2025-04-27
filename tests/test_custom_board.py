import unittest
import chess
from chessmate.board import CustomBoard

class TestCustomBoard(unittest.TestCase):
  def setUp(self):
    # Basic empty board
    self.empty_matrix = [["-" for _ in range(8)] for _ in range(8)]
    
  def create_board(self, matrix):
    return CustomBoard(matrix)

  # --------------------------
  # Wall Interaction Tests
  # --------------------------
  
  def test_wall_on_destination_square(self):
    matrix = [row[:] for row in self.empty_matrix]
    matrix[3][4] = "#"  # Wall at e5
    board = self.create_board(matrix)
    board.board.set_piece_at(chess.E4, chess.Piece(chess.ROOK, chess.WHITE))
    move = chess.Move.from_uci("e4e5")
    board.board.turn = chess.WHITE
    self.assertNotIn(move, board.generate_legal_moves())

  def test_rook_cannot_pass_through_wall(self):
    matrix = [row[:] for row in self.empty_matrix]
    matrix[3][4] = "#"  # Wall at e5
    board = self.create_board(matrix)
    board.board.set_piece_at(chess.E1, chess.Piece(chess.ROOK, chess.WHITE))
    move = chess.Move.from_uci("e1e8")
    board.board.turn = chess.WHITE
    self.assertNotIn(move, board.generate_legal_moves())

  def test_bishop_cannot_pass_through_wall(self):
    matrix = [row[:] for row in self.empty_matrix]
    matrix[5][5] = "#"  # Wall at f3
    board = self.create_board(matrix)
    board.board.set_piece_at(chess.E2, chess.Piece(chess.BISHOP, chess.WHITE))
    move = chess.Move.from_uci("e2h5")
    board.board.turn = chess.WHITE
    self.assertNotIn(move, board.generate_legal_moves())

  def test_queen_cannot_pass_through_wall_straight(self):
    matrix = [row[:] for row in self.empty_matrix]
    matrix[2][3] = "#"  # Wall at d6
    board = self.create_board(matrix)
    board.board.set_piece_at(chess.D1, chess.Piece(chess.QUEEN, chess.WHITE))
    move = chess.Move.from_uci("d1d8")
    board.board.turn = chess.WHITE
    self.assertNotIn(move, board.generate_legal_moves())

  def test_queen_cannot_pass_through_wall_diagonal(self):
    matrix = [row[:] for row in self.empty_matrix]
    matrix[5][5] = "#"  # Wall at f3
    board = self.create_board(matrix)
    board.board.set_piece_at(chess.E2, chess.Piece(chess.QUEEN, chess.WHITE))
    move = chess.Move.from_uci("e2h5")
    board.board.turn = chess.WHITE
    self.assertNotIn(move, board.generate_legal_moves())

  def test_knight_can_jump_over_wall(self):
    matrix = [row[:] for row in self.empty_matrix]
    matrix[5][5] = "#"  # Wall at f3
    board = self.create_board(matrix)
    board.board.set_piece_at(chess.E1, chess.Piece(chess.KNIGHT, chess.WHITE))
    move = chess.Move.from_uci("e1d3")  # Knight jumps over f2
    board.board.turn = chess.WHITE
    self.assertIn(move, board.generate_legal_moves())

  def test_knight_cannot_land_on_wall(self):
    matrix = [row[:] for row in self.empty_matrix]
    matrix[2][2] = "#"  # Wall at c6
    board = self.create_board(matrix)
    board.board.set_piece_at(chess.D4, chess.Piece(chess.KNIGHT, chess.WHITE))
    move = chess.Move.from_uci("d4c6")
    board.board.turn = chess.WHITE
    self.assertNotIn(move, board.generate_legal_moves())

  def test_pawn_blocked_by_wall_in_front(self):
    matrix = [row[:] for row in self.empty_matrix]
    matrix[5][4] = "#"  # Wall at e3
    board = self.create_board(matrix)
    board.board.set_piece_at(chess.E2, chess.Piece(chess.PAWN, chess.WHITE))
    move = chess.Move.from_uci("e2e3")
    board.board.turn = chess.WHITE
    self.assertNotIn(move, board.generate_legal_moves())

  def test_pawn_cannot_capture_onto_wall(self):
    matrix = [row[:] for row in self.empty_matrix]
    matrix[5][3] = "#"  # Wall at d3
    board = self.create_board(matrix)
    board.board.set_piece_at(chess.E2, chess.Piece(chess.PAWN, chess.WHITE))
    move = chess.Move.from_uci("e2d3")
    board.board.turn = chess.WHITE
    self.assertNotIn(move, board.generate_legal_moves())

  def test_king_cannot_step_onto_wall(self):
    matrix = [row[:] for row in self.empty_matrix]
    matrix[7][5] = "#"  # Wall at f1
    board = self.create_board(matrix)
    board.board.set_piece_at(chess.E1, chess.Piece(chess.KING, chess.WHITE))
    move = chess.Move.from_uci("e1f1")
    board.board.turn = chess.WHITE
    self.assertNotIn(move, board.generate_legal_moves())

  # --------------------------
  # Display Tests
  # --------------------------

  def test_display_with_multiple_walls(self):
    matrix = [row[:] for row in self.empty_matrix]
    matrix[2][2] = "#"
    matrix[3][3] = "#"
    matrix[4][4] = "#"
    board = self.create_board(matrix)
    board_str = str(board)
    self.assertIsInstance(board_str, str)
    self.assertIn("#", board_str)

  # --------------------------
  # Special Edge Cases
  # --------------------------

  def test_no_legal_moves_when_board_full_of_walls(self):
    matrix = [["#" for _ in range(8)] for _ in range(8)]
    board = self.create_board(matrix)
    # Even if a move exists, there should be no place to move
    legal_moves = board.generate_legal_moves()
    self.assertEqual(len(legal_moves), 0)

  def test_wall_on_promotion_rank(self):
    matrix = [row[:] for row in self.empty_matrix]
    matrix[0][4] = "#"  # Wall at e8
    board = self.create_board(matrix)
    board.board.set_piece_at(chess.E7, chess.Piece(chess.PAWN, chess.WHITE))
    move = chess.Move.from_uci("e7e8q")  # Try to promote
    board.board.turn = chess.WHITE
    self.assertNotIn(move, board.generate_legal_moves())

  def test_wall_as_starting_square_invalid(self):
    matrix = [row[:] for row in self.empty_matrix]
    matrix[7][4] = "#"  # Wall at e1 (where king starts)
    board = self.create_board(matrix)
    # Normally the king is there, but here it should be wall
    piece = board.board.piece_at(chess.E1)
    self.assertIsNone(piece)  # Nothing should be there, because wall replaces it visually

  def test_king_cannot_move_into_check_through_wall(self):
    matrix = [
      ["-", "-", "-", "-", "-", "-", "-", "-"],
      ["-", "-", "-", "-", "-", "-", "-", "-"],
      ["-", "-", "-", "-", "r", "-", "-", "-"],
      ["-", "-", "-", "#", "-", "-", "-", "-"],  # Wall blocks rook
      ["-", "-", "-", "-", "K", "-", "-", "-"],
      ["-", "-", "-", "-", "-", "-", "-", "-"],
      ["-", "-", "-", "-", "-", "-", "-", "-"],
      ["-", "-", "-", "-", "-", "-", "-", "-"],
    ]
    board = self.create_board(matrix)
    king_moves = [move for move in board.generate_legal_moves() if board.board.piece_at(move.from_square).symbol() == "K"]
    # King should be able to move normally, no illegal moves because rook can't attack through wall
    for move in king_moves:
      self.assertFalse(board.board.is_into_check(move))

  def test_castling_blocked_by_wall(self):
    matrix = [
      ["r", "-", "-", "-", "k", "-", "-", "r"],
      ["#", "-", "-", "-", "-", "-", "-", "#"],  # Walls on b1 and g1
      ["-", "-", "-", "-", "-", "-", "-", "-"],
      ["-", "-", "-", "-", "-", "-", "-", "-"],
      ["-", "-", "-", "-", "-", "-", "-", "-"],
      ["-", "-", "-", "-", "-", "-", "-", "-"],
      ["P", "P", "P", "P", "P", "P", "P", "P"],
      ["R", "N", "B", "Q", "K", "B", "N", "R"],
    ]
    board = self.create_board(matrix)
    castling_moves = [move for move in board.generate_legal_moves() if board.board.is_castling(move)]
    # No castling allowed because of walls at b1 and g1
    self.assertEqual(len(castling_moves), 0)

  def test_en_passant_blocked_by_wall(self):
    matrix = [
      ["-", "-", "-", "-", "-", "-", "-", "-"],  # 8
      ["-", "-", "-", "p", "-", "-", "-", "-"],  # 7 <- black pawn on d7
      ["-", "-", "-", "-", "-", "-", "-", "-"],  # 6
      ["-", "-", "-", "-", "#", "P", "-", "-"],  # 5 <- wall on e5 and white pawn f5
      ["-", "-", "-", "-", "-", "-", "-", "-"],  # 4
      ["-", "-", "-", "-", "-", "-", "-", "-"],  # 3
      ["-", "-", "-", "-", "-", "-", "-", "-"],  # 2
      ["-", "-", "-", "-", "-", "-", "-", "-"],  # 1
    ]
    board = self.create_board(matrix)
    # Simulate last move: black pawn moves from d7 to d5
    board.board.push(chess.Move.from_uci("d7d5"))
    legal_moves = board.generate_legal_moves()
    # White cannot en passant capture to d6 because wall is in the way
    en_passant_moves = [move for move in legal_moves if board.board.is_en_passant(move)]
    self.assertEqual(len(en_passant_moves), 0)




if __name__ == "__main__":
  unittest.main()
