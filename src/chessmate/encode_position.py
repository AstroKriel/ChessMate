## { MODULE

##
## === DEPENDENCIES
##

## stdlib
from enum import Enum
from typing import TypeAlias

##
## === TYPE ALIASES
##

Grid: TypeAlias = list[list[str]]

##
## === CONSTANTS
##

EMPTY_CELL: str = "-"
WALL_CELL: str = "#"
WALL_FEN_CHAR: str = "*"
GRID_SIZE: int = 8

VALID_PIECE_CHARS: frozenset[str] = frozenset("KQRBNPkqrbnp")
_VALID_CELL_CHARS: frozenset[str] = VALID_PIECE_CHARS | {EMPTY_CELL, WALL_CELL}


class Side(str, Enum):
    """Side to move; values match the FEN convention."""

    WHITE = "w"
    BLACK = "b"

    @classmethod
    def from_fen_char(
        cls,
        character: str,
    ) -> "Side":
        """Return the `Side` whose FEN character matches `character`; raises on unknown input."""
        try:
            return cls(character)
        except ValueError as error:
            raise ValueError(
                f"`side_to_move` must be one of {{`w`, `b`}}; got `{character}`."
            ) from error


##
## === VALIDATION
##

def ensure_valid_grid(
    grid: Grid,
) -> None:
    """Raise `ValueError` unless `grid` is an 8x8 board of valid cell characters with exactly one king per side."""
    if len(grid) != GRID_SIZE:
        raise ValueError(
            f"`grid` must have {GRID_SIZE} rows; got {len(grid)}."
        )
    for rank_index, row in enumerate(grid):
        if len(row) != GRID_SIZE:
            raise ValueError(
                f"`grid` row {rank_index} must have {GRID_SIZE} cells; got {len(row)}."
            )
        for file_index, cell in enumerate(row):
            if cell not in _VALID_CELL_CHARS:
                raise ValueError(
                    f"`grid` cell at rank {rank_index}, file {file_index} must be one of {sorted(_VALID_CELL_CHARS)}; got `{cell}`."
                )
    white_king_count = sum(cell == "K" for row in grid for cell in row)
    black_king_count = sum(cell == "k" for row in grid for cell in row)
    if white_king_count != 1:
        raise ValueError(
            f"`grid` must contain exactly one white king (`K`); found {white_king_count}."
        )
    if black_king_count != 1:
        raise ValueError(
            f"`grid` must contain exactly one black king (`k`); found {black_king_count}."
        )


##
## === ENCODING
##

def encode_grid_to_fen(
    grid: Grid,
    *,
    side_to_move: Side,
) -> str:
    """Convert an 8x8 `grid` into a Fairy-Stockfish FEN string with walls as `*`."""
    ensure_valid_grid(grid=grid)
    ranks_fen = [
        _encode_rank(row=row)
        for row in grid
    ]
    board_fen = "/".join(ranks_fen)
    return f"{board_fen} {side_to_move.value} - - 0 1"


def _encode_rank(
    *,
    row: list[str],
) -> str:
    cells: list[str] = []
    empty_run = 0
    for cell in row:
        if cell == EMPTY_CELL:
            empty_run += 1
            continue
        if empty_run > 0:
            cells.append(str(empty_run))
            empty_run = 0
        cells.append(WALL_FEN_CHAR if cell == WALL_CELL else cell)
    if empty_run > 0:
        cells.append(str(empty_run))
    return "".join(cells)


##
## === DECODING
##

def decode_fen_to_grid(
    fen: str,
) -> tuple[Grid, Side]:
    """Parse a FEN string into an 8x8 grid and the side to move."""
    parts = fen.split(" ")
    if len(parts) < 2:
        raise ValueError(
            f"`fen` must contain at least a board and side-to-move; got `{fen}`."
        )
    board_fen = parts[0]
    side_character = parts[1]
    ranks_fen = board_fen.split("/")
    if len(ranks_fen) != GRID_SIZE:
        raise ValueError(
            f"`fen` board must have {GRID_SIZE} ranks; got {len(ranks_fen)}."
        )
    grid: Grid = [
        _decode_rank(rank_fen=rank_fen)
        for rank_fen in ranks_fen
    ]
    side = Side.from_fen_char(character=side_character)
    return grid, side


def _decode_rank(
    *,
    rank_fen: str,
) -> list[str]:
    row: list[str] = []
    for character in rank_fen:
        if character.isdigit():
            row.extend([EMPTY_CELL] * int(character))
            continue
        if character == WALL_FEN_CHAR:
            row.append(WALL_CELL)
            continue
        row.append(character)
    if len(row) != GRID_SIZE:
        raise ValueError(
            f"decoded rank must have {GRID_SIZE} cells; got {len(row)} from `{rank_fen}`."
        )
    return row

## } MODULE
