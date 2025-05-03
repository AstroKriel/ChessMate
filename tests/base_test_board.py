## ###############################################################
## DEPENDENCIES
## ###############################################################
import unittest
from chessmate.board import CustomBoard


## ###############################################################
## BASE CLASS
## ###############################################################
class BaseTestBoard(unittest.TestCase):

  def setUp(self):
    self.empty_board = [
      [
          "-"
          for _ in range(8)
      ] for _ in range(8)
    ]

  def create_board(self, board):
    return CustomBoard(board)


## END OF TEST CLASS