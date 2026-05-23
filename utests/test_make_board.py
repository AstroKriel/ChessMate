## { U-TEST

##
## === DEPENDENCIES
##

## stdlib
import unittest

## local
from chessmate import encode_position
from chessmate import make_board
from utests import build_grid

##
## === TEST SUITE
##

class TestMakeBoard_Construction(unittest.TestCase):

    def test_from_grid_constructs_valid_board(
        self,
    ):
        grid = build_grid.make_grid_from_pieces(
            pieces={"e1": "K", "e8": "k"},
        )
        board = make_board.WallBoard.from_grid(
            grid,
            side_to_move=encode_position.Side.WHITE,
        )
        self.assertEqual(
            board.side_to_move,
            encode_position.Side.WHITE,
        )

    def test_from_grid_propagates_validation_errors(
        self,
    ):
        grid = build_grid.make_empty_grid()
        with self.assertRaises(
            ValueError,
        ):
            make_board.WallBoard.from_grid(
                grid,
                side_to_move=encode_position.Side.WHITE,
            )

    def test_invalid_fen_raises(
        self,
    ):
        with self.assertRaises(
            ValueError,
        ):
            make_board.WallBoard(fen="not a real fen")

    def test_as_grid_round_trips(
        self,
    ):
        original = build_grid.make_grid_from_pieces(
            pieces={"e1": "K", "e8": "k", "d4": "#"},
        )
        board = make_board.WallBoard.from_grid(
            original,
            side_to_move=encode_position.Side.WHITE,
        )
        self.assertEqual(
            board.as_grid(),
            original,
        )


class TestMakeBoard_WallInteractions(unittest.TestCase):

    def _build_white_board(
        self,
        pieces: dict[str, str],
    ) -> make_board.WallBoard:
        return make_board.WallBoard.from_grid(
            build_grid.make_grid_from_pieces(pieces=pieces),
            side_to_move=encode_position.Side.WHITE,
        )

    def test_rook_cannot_pass_through_wall(
        self,
    ):
        board = self._build_white_board(
            pieces={"e1": "K", "e8": "k", "d1": "R", "d5": "#"},
        )
        self.assertNotIn(
            "d1d8",
            board.legal_moves,
        )
        self.assertIn(
            "d1d4",
            board.legal_moves,
        )

    def test_bishop_cannot_pass_through_wall(
        self,
    ):
        board = self._build_white_board(
            pieces={"e1": "K", "e8": "k", "c1": "B", "e3": "#"},
        )
        self.assertNotIn(
            "c1h6",
            board.legal_moves,
        )

    def test_queen_cannot_pass_through_wall_diagonal(
        self,
    ):
        board = self._build_white_board(
            pieces={"a1": "Q", "e1": "K", "e8": "k", "d4": "#"},
        )
        self.assertNotIn(
            "a1h8",
            board.legal_moves,
        )
        self.assertIn(
            "a1c3",
            board.legal_moves,
        )

    def test_knight_can_jump_over_wall(
        self,
    ):
        board = self._build_white_board(
            pieces={"e1": "K", "e8": "k", "f1": "N", "f3": "#"},
        )
        self.assertIn(
            "f1d2",
            board.legal_moves,
        )

    def test_knight_cannot_land_on_wall(
        self,
    ):
        board = self._build_white_board(
            pieces={"e1": "K", "e8": "k", "d4": "N", "c6": "#"},
        )
        self.assertNotIn(
            "d4c6",
            board.legal_moves,
        )

    def test_pawn_blocked_by_wall_in_front(
        self,
    ):
        board = self._build_white_board(
            pieces={"e1": "K", "e8": "k", "e2": "P", "e3": "#"},
        )
        self.assertNotIn(
            "e2e3",
            board.legal_moves,
        )
        self.assertNotIn(
            "e2e4",
            board.legal_moves,
        )

    def test_pawn_cannot_capture_onto_wall(
        self,
    ):
        board = self._build_white_board(
            pieces={"e1": "K", "e8": "k", "e2": "P", "d3": "#"},
        )
        self.assertNotIn(
            "e2d3",
            board.legal_moves,
        )

    def test_king_cannot_step_onto_wall(
        self,
    ):
        board = self._build_white_board(
            pieces={"e1": "K", "e8": "k", "f1": "#"},
        )
        self.assertNotIn(
            "e1f1",
            board.legal_moves,
        )


class TestMakeBoard_CheckDetection(unittest.TestCase):

    def test_wall_blocks_check_ray(
        self,
    ):
        ## black rook on e8 would check the white king on e1, but the wall on
        ## e5 sits between them; the white king is therefore safe.
        grid = build_grid.make_grid_from_pieces(
            pieces={"e1": "K", "h8": "k", "e8": "r", "e5": "#"},
        )
        board = make_board.WallBoard.from_grid(
            grid,
            side_to_move=encode_position.Side.WHITE,
        )
        self.assertFalse(
            board.is_check,
        )

    def test_no_wall_means_king_is_in_check(
        self,
    ):
        grid = build_grid.make_grid_from_pieces(
            pieces={"e1": "K", "h8": "k", "e8": "r"},
        )
        board = make_board.WallBoard.from_grid(
            grid,
            side_to_move=encode_position.Side.WHITE,
        )
        self.assertTrue(
            board.is_check,
        )


class TestMakeBoard_TerminalStates(unittest.TestCase):

    def test_back_rank_mate_is_detected(
        self,
    ):
        grid = build_grid.make_grid_from_pieces(
            pieces={
                "a8": "R",
                "h8": "k",
                "f7": "p", "g7": "p", "h7": "p",
                "e1": "K",
            },
        )
        board = make_board.WallBoard.from_grid(
            grid,
            side_to_move=encode_position.Side.BLACK,
        )
        self.assertTrue(
            board.is_game_over,
        )
        self.assertTrue(
            board.is_checkmate,
        )
        self.assertFalse(
            board.is_stalemate,
        )

    def test_stalemate_is_detected(
        self,
    ):
        ## classic K+Q vs K stalemate: black king on h8, white king on f7, queen on g6
        grid = build_grid.make_grid_from_pieces(
            pieces={"h8": "k", "f7": "K", "g6": "Q"},
        )
        board = make_board.WallBoard.from_grid(
            grid,
            side_to_move=encode_position.Side.BLACK,
        )
        self.assertTrue(
            board.is_game_over,
        )
        self.assertFalse(
            board.is_checkmate,
        )
        self.assertTrue(
            board.is_stalemate,
        )


class TestMakeBoard_PushReturnsNewBoard(unittest.TestCase):

    def test_push_does_not_mutate_original(
        self,
    ):
        grid = build_grid.make_grid_from_pieces(
            pieces={"e1": "K", "e8": "k", "a1": "R"},
        )
        original = make_board.WallBoard.from_grid(
            grid,
            side_to_move=encode_position.Side.WHITE,
        )
        next_board = original.push(move="a1a8")
        self.assertNotEqual(
            next_board.fen,
            original.fen,
        )
        self.assertEqual(
            original.side_to_move,
            encode_position.Side.WHITE,
        )
        self.assertEqual(
            next_board.side_to_move,
            encode_position.Side.BLACK,
        )

    def test_push_preserves_walls(
        self,
    ):
        grid = build_grid.make_grid_from_pieces(
            pieces={"e1": "K", "e8": "k", "a1": "R", "d4": "#"},
        )
        original = make_board.WallBoard.from_grid(
            grid,
            side_to_move=encode_position.Side.WHITE,
        )
        next_board = original.push(move="a1a2")
        self.assertIn(
            encode_position.WALL_FEN_CHAR,
            next_board.fen,
        )


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
