## { MODULE

##
## === DEPENDENCIES
##

## local
from chessmate import encode_position

##
## === FIXTURES
##

def make_empty_grid() -> encode_position.Grid:
    """Return an 8x8 grid populated entirely with empty cells."""
    return [
        [encode_position.EMPTY_CELL] * encode_position.GRID_SIZE
        for _ in range(encode_position.GRID_SIZE)
    ]


def make_grid_from_pieces(
    pieces: dict[str, str],
) -> encode_position.Grid:
    """
    Build an 8x8 grid from a `{algebraic_square: character}` mapping.

    Unspecified squares default to empty. Characters follow the grid conventions:
    `K`/`Q`/`R`/`B`/`N`/`P` for white pieces, lowercase for black, `#` for walls.
    """
    grid = make_empty_grid()
    for algebraic_square, character in pieces.items():
        place_character(
            grid=grid,
            algebraic_square=algebraic_square,
            character=character,
        )
    return grid


def place_character(
    *,
    grid: encode_position.Grid,
    algebraic_square: str,
    character: str,
) -> None:
    """Place `character` at `algebraic_square` (e.g. `e4`) by mutating `grid` in place."""
    rank_index, file_index = parse_square_indices(
        algebraic_square=algebraic_square,
    )
    grid[rank_index][file_index] = character


def parse_square_indices(
    *,
    algebraic_square: str,
) -> tuple[int, int]:
    """Return `(rank_index, file_index)` for an algebraic square like `e4`."""
    file_index = ord(algebraic_square[0]) - ord("a")
    rank_index = encode_position.GRID_SIZE - int(algebraic_square[1])
    return rank_index, file_index

## } MODULE
