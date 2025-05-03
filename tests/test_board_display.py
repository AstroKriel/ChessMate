## ###############################################################
## DEPENDENCIES
## ###############################################################
import unittest
from base_test_board import BaseTestBoard


## ###############################################################
## TESTS
## ###############################################################
class TestBoardDisplay(BaseTestBoard):

  def test_display_with_multiple_walls(self):
    board = [row[:] for row in self.empty_board]
    board[2][2] = "#"
    board[3][3] = "#"
    board[4][4] = "#"
    board = self.create_board(board)
    board_str = str(board)
    self.assertIsInstance(board_str, str)
    self.assertIn("#", board_str)


## ###############################################################
## TESTS ENTRY POINT
## ###############################################################
if __name__ == "__main__":
  unittest.main()


## END OF TESTS