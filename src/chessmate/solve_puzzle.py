## { MODULE

##
## === DEPENDENCIES
##

## stdlib
from collections.abc import Callable
from dataclasses import dataclass
from dataclasses import field

## local
from . import encode_position
from . import make_board

##
## === CONSTANTS
##

MATE_SCORE: int = 100_000

## scores whose magnitude exceeds this threshold encode a forced mate
## (with the distance-to-mate baked into the difference from `MATE_SCORE`).
MATE_THRESHOLD: int = MATE_SCORE - 1000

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

## transposition-table bound kinds.
_BOUND_EXACT: int = 0
_BOUND_UPPER: int = -1  ## search failed low; stored score is an upper bound on the true score
_BOUND_LOWER: int = +1  ## search failed high (beta cutoff); stored score is a lower bound

##
## === PROGRESS
##

@dataclass
class SearchProgress:
    """
    Mutable progress snapshot, updated by the solver thread and readable by an
    observer (e.g. the GUI) without locking — int and list slot writes are
    atomic under the CPython GIL, so transient skew is harmless for display.
    """
    target_depth: int = 0           ## the deepest depth this search will reach
    current_depth: int = 0          ## the depth currently being searched
    completed_depth: int = 0        ## the deepest depth fully completed so far
    nodes: int = 0                  ## negamax nodes visited (cumulative across depths)
    best_score: int | None = None   ## best score from the last completed depth, side-to-move POV
    best_principal_variation: list[str] = field(default_factory=list)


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
    progress: SearchProgress | None = None,
) -> list[str] | None:
    """
    Search for a forced mate within `plies` half-moves.

    Returns the principal variation (a list of UCI moves) when a forced mate
    exists for the side to move; returns `None` when no forced mate is found
    within the budget or when `should_cancel` returns `True` before any depth
    completes.
    """
    ensure_positive_plies(plies=plies)
    score, principal_variation = _iterative_deepening(
        board=board,
        max_depth=plies,
        should_cancel=should_cancel,
        progress=progress,
    )
    if score >= MATE_SCORE - plies:
        return principal_variation
    return None


def solve_best_line(
    board: make_board.WallBoard,
    *,
    depth: int,
    should_cancel: Callable[[], bool] | None = None,
    progress: SearchProgress | None = None,
) -> tuple[int, list[str]]:
    """
    Run iterative-deepening alpha-beta negamax up to `depth` plies; return
    `(score, principal_variation)` from the side-to-move's perspective. On
    cancellation, returns the best result from the deepest fully-completed
    depth — or `(0, [])` if no depth completed before cancellation.
    """
    ensure_positive_plies(plies=depth)
    return _iterative_deepening(
        board=board,
        max_depth=depth,
        should_cancel=should_cancel,
        progress=progress,
    )


##
## === ITERATIVE DEEPENING
##

def _iterative_deepening(
    *,
    board: make_board.WallBoard,
    max_depth: int,
    should_cancel: Callable[[], bool] | None,
    progress: SearchProgress | None,
) -> tuple[int, list[str]]:
    transposition_table: dict[str, _TTEntry] = {}
    best_score: int = 0
    best_principal_variation: list[str] = []
    if progress is not None:
        progress.target_depth = max_depth
        progress.completed_depth = 0
        progress.current_depth = 0
        progress.nodes = 0
        progress.best_score = None
        progress.best_principal_variation = []
    for depth in range(1, max_depth + 1):
        if progress is not None:
            progress.current_depth = depth
        try:
            score, principal_variation = _negamax(
                board=board,
                depth=depth,
                alpha=-MATE_SCORE,
                beta=MATE_SCORE,
                transposition_table=transposition_table,
                should_cancel=should_cancel,
                progress=progress,
            )
        except _SearchCancelled:
            return best_score, best_principal_variation
        best_score = score
        best_principal_variation = principal_variation
        if progress is not None:
            progress.completed_depth = depth
            progress.best_score = score
            progress.best_principal_variation = principal_variation
        ## bail out as soon as a forced mate within `depth` plies is found —
        ## deeper searches cannot improve on it.
        if score >= MATE_SCORE - depth:
            return best_score, best_principal_variation
    return best_score, best_principal_variation


##
## === TRANSPOSITION TABLE
##

@dataclass
class _TTEntry:
    depth: int                  ## remaining-depth this entry was searched to
    score: int                  ## score from the side-to-move's perspective at that position
    bound: int                  ## `_BOUND_EXACT` / `_BOUND_LOWER` / `_BOUND_UPPER`
    best_move: str | None       ## best move found, used for PV reconstruction and move ordering


def _reconstruct_principal_variation(
    *,
    board: make_board.WallBoard,
    transposition_table: dict[str, _TTEntry],
    max_length: int,
) -> list[str]:
    """Follow `best_move` chain in the TT until exhausted, broken, or cyclic."""
    principal_variation: list[str] = []
    current = board
    visited_fens: set[str] = set()
    for _ in range(max_length):
        if current.fen in visited_fens:
            break
        visited_fens.add(current.fen)
        entry = transposition_table.get(current.fen)
        if entry is None or entry.best_move is None:
            break
        principal_variation.append(entry.best_move)
        current = current.push(move=entry.best_move)
    return principal_variation


##
## === NEGAMAX
##

def _negamax(
    *,
    board: make_board.WallBoard,
    depth: int,
    alpha: int,
    beta: int,
    transposition_table: dict[str, _TTEntry],
    should_cancel: Callable[[], bool] | None,
    progress: SearchProgress | None,
) -> tuple[int, list[str]]:
    if should_cancel is not None and should_cancel():
        raise _SearchCancelled()
    if progress is not None:
        progress.nodes += 1
    if board.is_checkmate:
        return -MATE_SCORE, []
    if board.is_stalemate:
        return 0, []
    if depth == 0:
        return _evaluate_material(board=board), []
    original_alpha = alpha
    tt_entry = transposition_table.get(board.fen)
    tt_best_move: str | None = tt_entry.best_move if tt_entry is not None else None
    if tt_entry is not None and tt_entry.depth >= depth:
        if tt_entry.bound == _BOUND_EXACT:
            return tt_entry.score, _reconstruct_principal_variation(
                board=board,
                transposition_table=transposition_table,
                max_length=depth,
            )
        if tt_entry.bound == _BOUND_LOWER and tt_entry.score >= beta:
            return tt_entry.score, _reconstruct_principal_variation(
                board=board,
                transposition_table=transposition_table,
                max_length=depth,
            )
        if tt_entry.bound == _BOUND_UPPER and tt_entry.score <= alpha:
            return tt_entry.score, _reconstruct_principal_variation(
                board=board,
                transposition_table=transposition_table,
                max_length=depth,
            )
    ordered_moves = _order_moves(
        board=board,
        moves=board.legal_moves,
        tt_best_move=tt_best_move,
    )
    best_score = _NEG_INFINITY_SCORE
    best_principal_variation: list[str] = []
    best_move: str | None = None
    for move in ordered_moves:
        child = board.push(move=move)
        child_score, child_principal_variation = _negamax(
            board=child,
            depth=depth - 1,
            alpha=-beta,
            beta=-alpha,
            transposition_table=transposition_table,
            should_cancel=should_cancel,
            progress=progress,
        )
        score = _negate_with_mate_distance(child_score=child_score)
        if score > best_score:
            best_score = score
            best_principal_variation = [move, *child_principal_variation]
            best_move = move
        if score > alpha:
            alpha = score
        if alpha >= beta:
            break
    if best_score <= original_alpha:
        bound = _BOUND_UPPER
    elif best_score >= beta:
        bound = _BOUND_LOWER
    else:
        bound = _BOUND_EXACT
    transposition_table[board.fen] = _TTEntry(
        depth=depth,
        score=best_score,
        bound=bound,
        best_move=best_move,
    )
    return best_score, best_principal_variation


def _negate_with_mate_distance(
    *,
    child_score: int,
) -> int:
    """
    Negate `child_score` (negamax flip) and shift any mate-score's distance by
    one ply, so that "mate-in-K from current node" is consistent across nodes.
    """
    score = -child_score
    if score > MATE_THRESHOLD:
        return score - 1
    if score < -MATE_THRESHOLD:
        return score + 1
    return score


##
## === MOVE ORDERING
##

def _order_moves(
    *,
    board: make_board.WallBoard,
    moves: tuple[str, ...],
    tt_best_move: str | None,
) -> list[str]:
    """
    Sort `moves` so the most promising are tried first: the TT-best move (if
    any), then captures by descending captured-piece value, then quiet moves.
    Better ordering means more alpha-beta cutoffs.
    """
    grid = board.as_grid()
    is_white_to_move = board.side_to_move == encode_position.Side.WHITE
    def move_priority(move: str) -> int:
        if move == tt_best_move:
            return 1_000_000
        return _capture_value(
            grid=grid,
            move=move,
            is_white_to_move=is_white_to_move,
        )
    return sorted(moves, key=move_priority, reverse=True)


def _capture_value(
    *,
    grid: encode_position.Grid,
    move: str,
    is_white_to_move: bool,
) -> int:
    """Return the value of the piece captured by `move`, or 0 if `move` is quiet."""
    to_file = ord(move[2]) - ord("a")
    to_rank = encode_position.GRID_SIZE - int(move[3])
    target_cell = grid[to_rank][to_file]
    if target_cell == encode_position.EMPTY_CELL:
        return 0
    if target_cell == encode_position.WALL_CELL:
        return 0
    ## a legal move's target should be an opponent piece (or empty); same-colour
    ## targets shouldn't appear, but guard regardless.
    if target_cell.isupper() == is_white_to_move:
        return 0
    return _PIECE_VALUES.get(target_cell.upper(), 0)


##
## === EVALUATION
##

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
