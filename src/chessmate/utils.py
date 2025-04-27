import chess


def matrix_to_fen_and_walls(matrix):
  """Convert a matrix with "-" (empty) and "#" (wall) to FEN and wall positions"""
  fen_rows = []
  walls = set()
  for rank_idx, row in enumerate(matrix):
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


## end