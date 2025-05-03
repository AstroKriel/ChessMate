## ###############################################################
## DEPENDENCIES
## ###############################################################
import chess


## ###############################################################
## HELPER FUNCTION
## ###############################################################
def board_to_fen(board):
  """Convert a board with "-" (empty) and "#" (wall) to FEN and wall positions"""
  fen_rows = []
  walls = set()
  for rank_idx, row in enumerate(board):
    fen_parts = []
    empty_count = 0
    for file_idx, cell in enumerate(row):
      if cell == "-":
        empty_count += 1
      elif cell == "#":
        walls.add(chess.square(file_idx, 7 - rank_idx))
        empty_count += 1
      else:
        if empty_count > 0:
          fen_parts.append(str(empty_count))
          empty_count = 0
        fen_parts.append(cell)
    if empty_count > 0: fen_parts.append(str(empty_count))
    fen_rows.append("".join(fen_parts))
  return "/".join(fen_rows) + " w - - 0 1", walls


## ###############################################################
## CUSTOM BOARD CLASS
## ###############################################################
class CustomBoard:
  def __init__(self, board):
    self.fen, self.walls = board_to_fen(board)
    self.board = chess.Board(self.fen)
    
  def is_wall(self, square):
    return square in self.walls
  
  def generate_legal_moves(self):
    legal_moves = []
    for move in self.board.legal_moves:
      if self._is_move_valid(move):
        legal_moves.append(move)
    return legal_moves
  
  def _is_move_valid(self, move):
    if self.is_wall(move.to_square): return False
    piece = self.board.piece_at(move.from_square)
    if piece and piece.piece_type in [chess.ROOK, chess.BISHOP, chess.QUEEN]:
      path = chess.SquareSet.between(move.from_square, move.to_square)
      return not any(self.is_wall(sq) for sq in path)
    return True
  
  def __str__(self):
    # ANSI color codes
    YELLOW_BG = "\033[43m"
    GREEN_BG = "\033[42m"
    RED_BG = "\033[41m"
    RESET = "\033[0m"
    board_str = self.board.__str__()
    lines = board_str.split("\n")
    files = "  a b c d e f g h  "
    last_move = self.board.move_stack[-1] if self.board.move_stack else None
    board_chars = [line.split(" ") for line in lines]
    if last_move:
      from_rank = 7 - (last_move.from_square // 8)
      from_file = last_move.from_square % 8
      to_rank = 7 - (last_move.to_square // 8)
      to_file = last_move.to_square % 8
      if board_chars[from_rank][from_file] != "#":
        board_chars[from_rank][from_file] = f"{YELLOW_BG}{board_chars[from_rank][from_file]}{RESET}"
      is_capture = self.board.is_capture(last_move)
      to_color = RED_BG if is_capture else GREEN_BG
      if board_chars[to_rank][to_file] != "#":
        board_chars[to_rank][to_file] = f"{to_color}{board_chars[to_rank][to_file]}{RESET}"
    for square in self.walls:
      rank = 7 - (square // 8)
      file_idx = square % 8
      board_chars[rank][file_idx] = "#"
    lines = [" ".join(row) for row in board_chars]
    lines = [f"{8 - i} {line} {8 - i}" for i, line in enumerate(lines)]
    lines.insert(0, files)
    lines.append(files)
    return "\n".join(lines)


## END OF MODULE