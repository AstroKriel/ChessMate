## { MODULE

##
## === DEPENDENCIES
##

## stdlib
from dataclasses import dataclass
from functools import cached_property

## third-party
import pyffish

## local
from . import encode_position
from . import register_variant

##
## === VALIDATION
##

def ensure_valid_fen(
    fen: str,
) -> None:
    """Raise `ValueError` unless `fen` parses as a legal wall-chess position."""
    code = pyffish.validate_fen(fen, register_variant.WALL_VARIANT_NAME)
    if code != pyffish.FEN_OK:
        raise ValueError(
            f"`fen` is not a valid wall-chess position: pyffish returned {code}; got `{fen}`."
        )


##
## === BOARD
##

@dataclass(frozen=True)
class WallBoard:
    """
    An 8x8 chess position with static walls baked into the FEN.

    Walls are squares that no piece can occupy or pass through; they are encoded
    as `*` characters in the FEN and never change during play. All move generation,
    check detection, and terminal-state queries delegate to Fairy-Stockfish via
    pyffish under the registered `wallchess` variant.

    Fields
    ---
    - `fen`:
        Fairy-Stockfish extended FEN. Walls appear as `*` in the board portion;
        the side-to-move, castling, en-passant, and move-clock fields follow the
        standard chess FEN convention.
    """

    fen: str

    def __post_init__(
        self,
    ) -> None:
        ensure_valid_fen(fen=self.fen)

    @cached_property
    def side_to_move(self) -> encode_position.Side:
        """Side whose turn it is to move."""
        _, side = encode_position.decode_fen_to_grid(fen=self.fen)
        return side

    @cached_property
    def legal_moves(self) -> tuple[str, ...]:
        """UCI strings for every legal move from this position; empty if the game is over."""
        moves = pyffish.legal_moves(
            register_variant.WALL_VARIANT_NAME,
            self.fen,
            [],
        )
        return tuple(moves)

    @cached_property
    def is_check(self) -> bool:
        """`True` iff the side to move is in check."""
        return pyffish.gives_check(
            register_variant.WALL_VARIANT_NAME,
            self.fen,
            [],
        )

    @cached_property
    def is_game_over(self) -> bool:
        """`True` iff the side to move has no legal moves."""
        return len(self.legal_moves) == 0

    @cached_property
    def is_checkmate(self) -> bool:
        """`True` iff the side to move is checkmated."""
        return self.is_game_over and self.is_check

    @cached_property
    def is_stalemate(self) -> bool:
        """`True` iff the side to move has no legal moves and is not in check."""
        return self.is_game_over and not self.is_check

    def push(
        self,
        move: str,
    ) -> "WallBoard":
        """Return a new board with `move` (UCI string) played from this position."""
        new_fen = pyffish.get_fen(
            register_variant.WALL_VARIANT_NAME,
            self.fen,
            [move],
        )
        return WallBoard(fen=new_fen)

    def as_grid(self) -> encode_position.Grid:
        """Return the position as an 8x8 grid of cell characters."""
        grid, _ = encode_position.decode_fen_to_grid(fen=self.fen)
        return grid

    @classmethod
    def from_grid(
        cls,
        grid: encode_position.Grid,
        *,
        side_to_move: encode_position.Side,
    ) -> "WallBoard":
        """Construct a `WallBoard` from an 8x8 grid plus the side to move."""
        fen = encode_position.encode_grid_to_fen(
            grid,
            side_to_move=side_to_move,
        )
        return cls(fen=fen)

## } MODULE
