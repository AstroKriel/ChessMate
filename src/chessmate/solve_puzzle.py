## { MODULE

##
## === DEPENDENCIES
##

## stdlib
from collections.abc import Callable

## local
from . import encode_position
from . import make_board

##
## === CONSTANTS
##

MATE_SCORE: int = 100_000

_NEG_INFINITY_SCORE: int = -(MATE_SCORE * 2)

## standard chess piece values; the king has zero value because losing it is
## already represented by `MATE_SCORE` at terminal nodes.
_PIECE_VALUES: dict[str, int] = {
    "P": 100,
    "N": 320,
    "B": 330,
    "R": 500,
    "Q": 900,
    "K": 0,
}

##
## === CANCELLATION
##

class _SearchCancelled(Exception):
    """Raised inside `_negamax` when the optional `should_cancel` callback returns `True`."""


##
## === VALIDATION
##

def ensure_positive_plies(
    *,
    plies: int,
) -> None:
    """Raise `ValueError` unless `plies` is at least 1."""
    if plies < 1:
        raise ValueError(
            f"`plies` must be at least 1; got {plies}."
        )


##
## === PUBLIC SEARCH
##

def solve_mate_in(
    board: make_board.WallBoard,
    *,
    plies: int,
    should_cancel: Callable[[], bool] | None = None,
) -> list[str] | None:
    """
    Search for a forced mate within `plies` half-moves.

    Returns the principal variation (a list of UCI moves) when a forced mate
    exists for the side to move; returns `None` when no forced mate is found
    within the budget or when `should_cancel` returns `True` during the search.
    """
    ensure_positive_plies(plies=plies)
    try:
        score, principal_variation = _negamax(
            board=board,
            depth=plies,
            alpha=-MATE_SCORE,
            beta=MATE_SCORE,
            ply=0,
            should_cancel=should_cancel,
        )
    except _SearchCancelled:
        return None
    if score >= MATE_SCORE - plies:
        return principal_variation
    return None


def solve_best_line(
    board: make_board.WallBoard,
    *,
    depth: int,
    should_cancel: Callable[[], bool] | None = None,
) -> tuple[int, list[str]]:
    """Run alpha-beta negamax to `depth` plies; return `(score, principal_variation)` from the side-to-move's perspective; returns `(0, [])` if cancelled mid-search."""
    ensure_positive_plies(plies=depth)
    try:
        return _negamax(
            board=board,
            depth=depth,
            alpha=-MATE_SCORE,
            beta=MATE_SCORE,
            ply=0,
            should_cancel=should_cancel,
        )
    except _SearchCancelled:
        return 0, []


##
## === INTERNAL SEARCH
##

def _negamax(
    *,
    board: make_board.WallBoard,
    depth: int,
    alpha: int,
    beta: int,
    ply: int,
    should_cancel: Callable[[], bool] | None = None,
) -> tuple[int, list[str]]:
    if should_cancel is not None and should_cancel():
        raise _SearchCancelled()
    if board.is_checkmate:
        return -MATE_SCORE + ply, []
    if board.is_stalemate:
        return 0, []
    if depth == 0:
        return _evaluate_material(board=board), []
    best_score = _NEG_INFINITY_SCORE
    best_principal_variation: list[str] = []
    for move in board.legal_moves:
        child = board.push(move=move)
        child_score, child_principal_variation = _negamax(
            board=child,
            depth=depth - 1,
            alpha=-beta,
            beta=-alpha,
            ply=ply + 1,
            should_cancel=should_cancel,
        )
        score = -child_score
        if score > best_score:
            best_score = score
            best_principal_variation = [move, *child_principal_variation]
        if score > alpha:
            alpha = score
        if alpha >= beta:
            break
    return best_score, best_principal_variation


def _evaluate_material(
    *,
    board: make_board.WallBoard,
) -> int:
    board_fen = board.fen.split(" ", 1)[0]
    score_white = 0
    for character in board_fen:
        piece_value = _PIECE_VALUES.get(character.upper())
        if piece_value is None:
            continue
        if character.isupper():
            score_white += piece_value
        else:
            score_white -= piece_value
    if board.side_to_move == encode_position.Side.WHITE:
        return score_white
    return -score_white

## } MODULE
