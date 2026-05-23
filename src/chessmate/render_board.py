## { MODULE

##
## === DEPENDENCIES
##

## local
from . import encode_position
from . import make_board

##
## === CONSTANTS
##

_ANSI_RESET: str = "\033[0m"
_ANSI_FROM_BG: str = "\033[43m"  ## yellow background for the from-square
_ANSI_TO_BG: str = "\033[42m"    ## green background for the to-square

_DISPLAY_EMPTY: str = "."
_DISPLAY_WALL: str = "#"

_FILE_HEADER: str = "   a b c d e f g h  "

##
## === RENDERING
##

def render(
    board: make_board.WallBoard,
    *,
    last_move: str | None = None,
) -> str:
    """Render `board` as an ANSI-coloured ASCII grid; highlight `last_move`'s from/to squares when provided."""
    grid = board.as_grid()
    display_cells: list[list[str]] = [
        [_display_cell(cell=cell) for cell in row]
        for row in grid
    ]
    if last_move is not None:
        _apply_highlights(
            display_cells=display_cells,
            last_move=last_move,
        )
    body_lines = [
        _format_rank_line(
            rank_index=rank_index,
            row=row,
        )
        for rank_index, row in enumerate(display_cells)
    ]
    return "\n".join([_FILE_HEADER, *body_lines, _FILE_HEADER])


def _display_cell(
    *,
    cell: str,
) -> str:
    if cell == encode_position.EMPTY_CELL:
        return _DISPLAY_EMPTY
    if cell == encode_position.WALL_CELL:
        return _DISPLAY_WALL
    return cell


def _format_rank_line(
    *,
    rank_index: int,
    row: list[str],
) -> str:
    rank_label = encode_position.GRID_SIZE - rank_index
    return f" {rank_label} {' '.join(row)} {rank_label}"


def _apply_highlights(
    *,
    display_cells: list[list[str]],
    last_move: str,
) -> None:
    from_rank_index, from_file_index = _parse_square(square=last_move[0:2])
    to_rank_index, to_file_index = _parse_square(square=last_move[2:4])
    display_cells[from_rank_index][from_file_index] = (
        f"{_ANSI_FROM_BG}{display_cells[from_rank_index][from_file_index]}{_ANSI_RESET}"
    )
    display_cells[to_rank_index][to_file_index] = (
        f"{_ANSI_TO_BG}{display_cells[to_rank_index][to_file_index]}{_ANSI_RESET}"
    )


def _parse_square(
    *,
    square: str,
) -> tuple[int, int]:
    file_index = ord(square[0]) - ord("a")
    rank_index = encode_position.GRID_SIZE - int(square[1])
    return rank_index, file_index

## } MODULE
