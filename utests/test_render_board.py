## { U-TEST

##
## === DEPENDENCIES
##

## stdlib
import unittest

## local
from chessmate import encode_position
from chessmate import make_board
from chessmate import render_board
from utests import build_grid

##
## === TEST SUITE
##

class TestRenderBoard_Output(unittest.TestCase):

    def test_walls_render_as_hash_characters(
        self,
    ):
        grid = build_grid.make_grid_from_pieces(
            pieces={"e1": "K", "e8": "k", "d4": "#"},
        )
        board = make_board.WallBoard.from_grid(
            grid,
            side_to_move=encode_position.Side.WHITE,
        )
        output = render_board.render(board=board)
        self.assertIn(
            "#",
            output,
        )

    def test_pieces_appear_in_output(
        self,
    ):
        grid = build_grid.make_grid_from_pieces(
            pieces={"e1": "K", "e8": "k"},
        )
        board = make_board.WallBoard.from_grid(
            grid,
            side_to_move=encode_position.Side.WHITE,
        )
        output = render_board.render(board=board)
        self.assertIn(
            "K",
            output,
        )
        self.assertIn(
            "k",
            output,
        )

    def test_file_header_present(
        self,
    ):
        grid = build_grid.make_grid_from_pieces(
            pieces={"e1": "K", "e8": "k"},
        )
        board = make_board.WallBoard.from_grid(
            grid,
            side_to_move=encode_position.Side.WHITE,
        )
        output = render_board.render(board=board)
        self.assertIn(
            "a b c d e f g h",
            output,
        )

    def test_last_move_highlights_with_ansi(
        self,
    ):
        grid = build_grid.make_grid_from_pieces(
            pieces={"e1": "K", "e8": "k", "a1": "R"},
        )
        board = make_board.WallBoard.from_grid(
            grid,
            side_to_move=encode_position.Side.WHITE,
        )
        output = render_board.render(
            board=board,
            last_move="a1a4",
        )
        self.assertIn(
            "\033[",
            output,
        )


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
