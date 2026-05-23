## { MODULE

##
## === DEPENDENCIES
##

## local
from . import encode_position
from . import make_board
from . import render_board
from . import solve_puzzle

##
## === PUZZLE SESSION
##

def run_puzzle_session(
    grid: encode_position.Grid,
    *,
    side_to_move: encode_position.Side,
    plies: int,
) -> None:
    """Solve the wall-chess position described by `grid` and print the principal variation."""
    board = make_board.WallBoard.from_grid(
        grid,
        side_to_move=side_to_move,
    )
    print("initial position:")
    print(render_board.render(board=board))
    principal_variation = solve_puzzle.solve_mate_in(
        board=board,
        plies=plies,
    )
    if principal_variation is None:
        print(f"\nno forced mate within {plies} plies.")
        return
    pv_text = " ".join(principal_variation)
    print(f"\nforced mate in {len(principal_variation)} plies: {pv_text}")
    _walk_principal_variation(
        board=board,
        principal_variation=principal_variation,
    )


def _walk_principal_variation(
    *,
    board: make_board.WallBoard,
    principal_variation: list[str],
) -> None:
    current = board
    for move_index, move in enumerate(principal_variation, start=1):
        current = current.push(move=move)
        print(f"\nafter move {move_index} ({move}):")
        print(render_board.render(board=current, last_move=move))
    if current.is_checkmate:
        loser = current.side_to_move.name.lower()
        print(f"\ncheckmate; {loser} is mated.")

## } MODULE
