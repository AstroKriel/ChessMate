import chess
import random
from chess.engine import SimpleEngine
engine = SimpleEngine.popen_uci("/Users/necoturb/Documents/Codes/ChessMate/stockfish/stockfish-macos-m1-apple-silicon")

def matrix_to_fen_and_walls(matrix):
    """Convert a matrix with '-' (empty) and '#' (wall) to FEN and wall positions"""
    fen_rows = []
    walls = set()
    
    for rank_idx, row in enumerate(matrix):  # Matrix 0 = rank 8
        fen_parts = []
        empty_count = 0
        
        for file_idx, cell in enumerate(row):
            if cell == "-":
                empty_count += 1
            elif cell == "#":
                walls.add(chess.square(file_idx, 7 - rank_idx))
                empty_count += 1  # Treat wall as empty for FEN
            else:
                if empty_count > 0:
                    fen_parts.append(str(empty_count))
                    empty_count = 0
                fen_parts.append(cell)
        
        if empty_count > 0:
            fen_parts.append(str(empty_count))
        
        fen_rows.append("".join(fen_parts))
    
    return "/".join(fen_rows) + " w - - 0 1", walls


class ChessGame:
    def __init__(self, matrix, human_color=chess.WHITE):
        self.board = CustomBoard(matrix)
        self.human_color = human_color
        self.engine = self._init_engine()
        
    def _init_engine(self):
        try:
            return SimpleEngine.popen_uci("stockfish")
        except:
            print("Stockfish is not available.")
            return None  # Fallback to random moves if Stockfish not available

    def play(self):
        while not self.board.board.is_game_over():
            print("\nCurrent Board:")
            print(self.board)
            
            if self.board.board.turn == self.human_color:
                self._human_turn()
            else:
                self._engine_turn()
                
        self._game_over()
        
    def _human_turn(self):
        legal_moves = self.board.generate_legal_moves()
        print("\nYour legal moves:", [move.uci() for move in legal_moves])
        
        while True:
            try:
                move = input("Your move: ")
                chess_move = self.board.board.parse_uci(move)
                if chess_move in legal_moves:
                    self.board.board.push(chess_move)
                    break
                else:
                    print("Illegal move (blocked by wall or invalid)!")
            except:
                print("Invalid move format!")

    def _engine_turn(self):
        print("\nEngine thinking...")
        legal_moves = self.board.generate_legal_moves()
        
        if self.engine:
            result = self.engine.play(self.board.board, 
                                    chess.engine.Limit(time=0.5),
                                    root_moves=legal_moves)
            move = result.move
        else:
            move = random.choice(list(legal_moves))
            
        print(f"Engine plays: {move.uci()}")
        self.board.board.push(move)

    def _game_over(self):
        print("\nGame Over!")
        print("Result:", self.board.board.result())
        if self.engine:
            self.engine.quit()

# Modified CustomBoard with "-" walls
class CustomBoard:
    def __init__(self, matrix):
        self.fen, self.walls = matrix_to_fen_and_walls(matrix)
        self.board = chess.Board(self.fen)
        
    def is_wall(self, square):
        return square in self.walls
    
    def generate_legal_moves(self):
        legal_moves = []
        for move in self.board.legal_moves:
            if self._is_move_valid(move):
                legal_moves.append(move)
        return legal_moves
    
    def _is_move_valid(self, move):
        if self.is_wall(move.to_square):
            return False
        piece = self.board.piece_at(move.from_square)
        if piece and piece.piece_type in [chess.ROOK, chess.BISHOP, chess.QUEEN]:
            path = chess.SquareSet.between(move.from_square, move.to_square)
            return not any(self.is_wall(sq) for sq in path)
        return True
    
    def __str__(self):
        # ANSI color codes
        YELLOW_BG = '\033[43m'  # From square
        GREEN_BG = '\033[42m'   # To square (non-capture)
        RED_BG = '\033[41m'     # To square (capture)
        RESET = '\033[0m'
        
        board_str = self.board.__str__()
        lines = board_str.split("\n")
        files = "  a b c d e f g h  "
        last_move = self.board.move_stack[-1] if self.board.move_stack else None

        board_chars = [line.split(" ") for line in lines]

        if last_move:
            from_rank = 7 - (last_move.from_square // 8)
            from_file = last_move.from_square % 8
            to_rank = 7 - (last_move.to_square // 8)
            to_file = last_move.to_square % 8
            
            # Highlight FROM square (yellow)
            if board_chars[from_rank][from_file] != "#":
                board_chars[from_rank][from_file] = f"{YELLOW_BG}{board_chars[from_rank][from_file]}{RESET}"
            
            # Highlight TO square (red for capture, green otherwise)
            is_capture = self.board.is_capture(last_move)
            to_color = RED_BG if is_capture else GREEN_BG
            if board_chars[to_rank][to_file] != "#":
                board_chars[to_rank][to_file] = f"{to_color}{board_chars[to_rank][to_file]}{RESET}"

        # Add walls as '#'
        for square in self.walls:
            rank = 7 - (square // 8)
            file_idx = square % 8
            board_chars[rank][file_idx] = "#"

        # Rebuild lines with rank numbers and files
        lines = [" ".join(row) for row in board_chars]
        lines = [f"{8 - i} {line} {8 - i}" for i, line in enumerate(lines)]
        lines.insert(0, files)
        lines.append(files)
        return "\n".join(lines)


def main():
    matrix = [
        [ "#", "#", "#", "#", "#", "#", "#", "#" ],
        [ "#", "#", "#", "#", "#", "#", "#", "#" ],
        [ "#", "#", "#", "#", "#", "#", "#", "#" ],
        [ "r", "n", "b", "q", "k", "#", "#", "#" ],
        [ "p", "p", "p", "p", "p", "#", "#", "#" ],
        [ "-", "#", "#", "#", "-", "#", "#", "#" ],
        [ "P", "P", "P", "P", "P", "#", "#", "#" ],
        [ "R", "N", "B", "Q", "K", "#", "#", "#" ],
    ]
    
    color = input("Play as (w/b): ").lower()
    human_color = chess.WHITE if color == "w" else chess.BLACK
    
    game = ChessGame(matrix, human_color)
    game.play()

if __name__ == "__main__":
    main()
