## { U-TEST

##
## === DEPENDENCIES
##

## stdlib
import unittest

## local
from chessmate import encode_position
from utests import build_grid

##
## === TEST SUITE
##

class TestEncodePosition_Roundtrip(unittest.TestCase):

    def test_empty_grid_with_kings_round_trips(
        self,
    ):
        original = build_grid.make_grid_from_pieces(
            pieces={"e1": "K", "e8": "k"},
        )
        fen = encode_position.encode_grid_to_fen(
            original,
            side_to_move=encode_position.Side.WHITE,
        )
        decoded, side = encode_position.decode_fen_to_grid(fen=fen)
        self.assertEqual(
            decoded,
            original,
        )
        self.assertEqual(
            side,
            encode_position.Side.WHITE,
        )

    def test_walls_round_trip_as_asterisks(
        self,
    ):
        original = build_grid.make_grid_from_pieces(
            pieces={"e1": "K", "e8": "k", "d4": "#", "d5": "#"},
        )
        fen = encode_position.encode_grid_to_fen(
            original,
            side_to_move=encode_position.Side.BLACK,
        )
        self.assertIn(
            encode_position.WALL_FEN_CHAR,
            fen,
        )
        decoded, side = encode_position.decode_fen_to_grid(fen=fen)
        self.assertEqual(
            decoded,
            original,
        )
        self.assertEqual(
            side,
            encode_position.Side.BLACK,
        )

    def test_side_to_move_encoded_in_fen(
        self,
    ):
        grid = build_grid.make_grid_from_pieces(
            pieces={"e1": "K", "e8": "k"},
        )
        white_fen = encode_position.encode_grid_to_fen(
            grid,
            side_to_move=encode_position.Side.WHITE,
        )
        black_fen = encode_position.encode_grid_to_fen(
            grid,
            side_to_move=encode_position.Side.BLACK,
        )
        self.assertIn(
            " w ",
            white_fen,
        )
        self.assertIn(
            " b ",
            black_fen,
        )


class TestEncodePosition_Validation(unittest.TestCase):

    def test_wrong_row_count_raises(
        self,
    ):
        grid = [
            [encode_position.EMPTY_CELL] * encode_position.GRID_SIZE
            for _ in range(7)
        ]
        with self.assertRaises(
            ValueError,
        ):
            encode_position.ensure_valid_grid(grid=grid)

    def test_wrong_column_count_raises(
        self,
    ):
        grid = build_grid.make_empty_grid()
        grid[0] = [encode_position.EMPTY_CELL] * 7
        with self.assertRaises(
            ValueError,
        ):
            encode_position.ensure_valid_grid(grid=grid)

    def test_invalid_cell_character_raises(
        self,
    ):
        grid = build_grid.make_grid_from_pieces(
            pieces={"e1": "K", "e8": "k"},
        )
        grid[3][3] = "X"
        with self.assertRaises(
            ValueError,
        ):
            encode_position.ensure_valid_grid(grid=grid)

    def test_missing_white_king_raises(
        self,
    ):
        grid = build_grid.make_grid_from_pieces(
            pieces={"e8": "k"},
        )
        with self.assertRaises(
            ValueError,
        ):
            encode_position.ensure_valid_grid(grid=grid)

    def test_missing_black_king_raises(
        self,
    ):
        grid = build_grid.make_grid_from_pieces(
            pieces={"e1": "K"},
        )
        with self.assertRaises(
            ValueError,
        ):
            encode_position.ensure_valid_grid(grid=grid)

    def test_two_white_kings_raises(
        self,
    ):
        grid = build_grid.make_grid_from_pieces(
            pieces={"e1": "K", "e2": "K", "e8": "k"},
        )
        with self.assertRaises(
            ValueError,
        ):
            encode_position.ensure_valid_grid(grid=grid)


class TestEncodePosition_FenFormat(unittest.TestCase):

    def test_starting_position_produces_standard_fen_board(
        self,
    ):
        grid = build_grid.make_grid_from_pieces(
            pieces={
                "a1": "R", "b1": "N", "c1": "B", "d1": "Q",
                "e1": "K", "f1": "B", "g1": "N", "h1": "R",
                "a2": "P", "b2": "P", "c2": "P", "d2": "P",
                "e2": "P", "f2": "P", "g2": "P", "h2": "P",
                "a7": "p", "b7": "p", "c7": "p", "d7": "p",
                "e7": "p", "f7": "p", "g7": "p", "h7": "p",
                "a8": "r", "b8": "n", "c8": "b", "d8": "q",
                "e8": "k", "f8": "b", "g8": "n", "h8": "r",
            },
        )
        fen = encode_position.encode_grid_to_fen(
            grid,
            side_to_move=encode_position.Side.WHITE,
        )
        self.assertTrue(
            fen.startswith("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w"),
        )

    def test_decode_rejects_fen_without_side_to_move(
        self,
    ):
        with self.assertRaises(
            ValueError,
        ):
            encode_position.decode_fen_to_grid(
                fen="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR",
            )


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
