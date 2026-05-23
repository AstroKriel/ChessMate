## { U-TEST

##
## === DEPENDENCIES
##

## stdlib
import unittest

## local
from chessmate import encode_position
from chessmate import make_board
from chessmate import solve_puzzle
from utests import build_grid

##
## === TEST SUITE
##

class TestSolvePuzzle_MateInOne(unittest.TestCase):

    def test_back_rank_mate_found(
        self,
    ):
        ## white to play Ra8 mate; pawn shield on f7/g7/h7 keeps black king on h8.
        grid = build_grid.make_grid_from_pieces(
            pieces={
                "a1": "R",
                "h8": "k",
                "f7": "p", "g7": "p", "h7": "p",
                "e1": "K",
            },
        )
        board = make_board.WallBoard.from_grid(
            grid,
            side_to_move=encode_position.Side.WHITE,
        )
        principal_variation = solve_puzzle.solve_mate_in(
            board=board,
            plies=1,
        )
        self.assertEqual(
            principal_variation,
            ["a1a8"],
        )

    def test_mate_in_one_with_wall_blocking_king_escape(
        self,
    ):
        ## walls on g7 and h7 replace the pawn shield; Ra8 still mates.
        grid = build_grid.make_grid_from_pieces(
            pieces={
                "a1": "R",
                "h8": "k",
                "g7": "#", "h7": "#",
                "h1": "K",
            },
        )
        board = make_board.WallBoard.from_grid(
            grid,
            side_to_move=encode_position.Side.WHITE,
        )
        principal_variation = solve_puzzle.solve_mate_in(
            board=board,
            plies=1,
        )
        self.assertEqual(
            principal_variation,
            ["a1a8"],
        )

    def test_wall_in_attacker_path_kills_the_mate(
        self,
    ):
        ## wall on a4 blocks the rook from reaching a8; no mate-in-1 exists.
        grid = build_grid.make_grid_from_pieces(
            pieces={
                "a1": "R",
                "h8": "k",
                "f7": "p", "g7": "p", "h7": "p",
                "a4": "#",
                "e1": "K",
            },
        )
        board = make_board.WallBoard.from_grid(
            grid,
            side_to_move=encode_position.Side.WHITE,
        )
        principal_variation = solve_puzzle.solve_mate_in(
            board=board,
            plies=1,
        )
        self.assertIsNone(
            principal_variation,
        )


class TestSolvePuzzle_MateInTwo(unittest.TestCase):

    def test_two_rook_ladder_mate(
        self,
    ):
        ## two rooks on a1 and b1; black king on h8 with no pieces.
        ## white to play; one of: 1.Rb7 then 2.Ra8#, or similar two-rook ladder.
        grid = build_grid.make_grid_from_pieces(
            pieces={
                "a1": "R", "b1": "R",
                "h8": "k",
                "e1": "K",
            },
        )
        board = make_board.WallBoard.from_grid(
            grid,
            side_to_move=encode_position.Side.WHITE,
        )
        principal_variation = solve_puzzle.solve_mate_in(
            board=board,
            plies=3,
        )
        self.assertIsNotNone(
            principal_variation,
        )
        assert principal_variation is not None  ## for the type checker
        self.assertEqual(
            len(principal_variation),
            3,
        )


class TestSolvePuzzle_Validation(unittest.TestCase):

    def test_zero_plies_raises(
        self,
    ):
        grid = build_grid.make_grid_from_pieces(
            pieces={"e1": "K", "e8": "k"},
        )
        board = make_board.WallBoard.from_grid(
            grid,
            side_to_move=encode_position.Side.WHITE,
        )
        with self.assertRaises(
            ValueError,
        ):
            solve_puzzle.solve_mate_in(
                board=board,
                plies=0,
            )


class TestSolvePuzzle_BestLine(unittest.TestCase):

    def test_winning_material_is_preferred(
        self,
    ):
        ## white to play; the only winning capture is to take the hanging black queen on d5.
        ## the search at depth 2 should prefer to capture it.
        grid = build_grid.make_grid_from_pieces(
            pieces={
                "e1": "K", "e8": "k",
                "d1": "R",
                "d5": "q",
            },
        )
        board = make_board.WallBoard.from_grid(
            grid,
            side_to_move=encode_position.Side.WHITE,
        )
        score, principal_variation = solve_puzzle.solve_best_line(
            board=board,
            depth=2,
        )
        self.assertTrue(
            len(principal_variation) > 0,
        )
        self.assertEqual(
            principal_variation[0],
            "d1d5",
        )
        self.assertGreater(
            score,
            0,
        )


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
