## { MODULE

##
## === DEPENDENCIES
##

## stdlib
import threading
import time

from dataclasses import dataclass
from dataclasses import field
from importlib import resources
from typing import TypeAlias

## third-party
import pygame

## local
from . import encode_position
from . import make_board
from . import session_log
from . import solve_puzzle

##
## === TYPE ALIASES
##

Color: TypeAlias = tuple[int, int, int]
Rect: TypeAlias = pygame.Rect

##
## === CONSTANTS
##

## --- layout
CELL_SIZE: int = 64
BOARD_PIXELS: int = CELL_SIZE * encode_position.GRID_SIZE
LABEL_GUTTER: int = 22  # space reserved around the board for rank/file labels
BOARD_ORIGIN_X: int = 16 + LABEL_GUTTER
BOARD_ORIGIN_Y: int = 16 + LABEL_GUTTER

PALETTE_ORIGIN_X: int = BOARD_ORIGIN_X + BOARD_PIXELS + LABEL_GUTTER + 8
PALETTE_ORIGIN_Y: int = BOARD_ORIGIN_Y
PALETTE_CELL_SIZE: int = 56
PALETTE_COLS: int = 2

CONTROLS_ORIGIN_Y: int = BOARD_ORIGIN_Y + BOARD_PIXELS + LABEL_GUTTER + 8
CONTROLS_HEIGHT: int = 44
STATUS_ORIGIN_Y: int = CONTROLS_ORIGIN_Y + CONTROLS_HEIGHT + 8
STATUS_HEIGHT: int = 36

WINDOW_WIDTH: int = PALETTE_ORIGIN_X + PALETTE_COLS * PALETTE_CELL_SIZE + 32
WINDOW_HEIGHT: int = STATUS_ORIGIN_Y + STATUS_HEIGHT + 16

FPS: int = 30

## --- colours
COLOUR_LIGHT_SQUARE: Color = (240, 217, 181)
COLOUR_DARK_SQUARE: Color = (181, 136, 99)
COLOUR_WALL: Color = (60, 60, 60)
COLOUR_WALL_CROSS: Color = (180, 180, 180)
COLOUR_BACKGROUND: Color = (40, 40, 45)
COLOUR_PANEL: Color = (55, 55, 62)
COLOUR_BUTTON: Color = (80, 80, 90)
COLOUR_BUTTON_HOVER: Color = (110, 110, 125)
COLOUR_BUTTON_TEXT: Color = (235, 235, 235)
COLOUR_SELECTED_OUTLINE: Color = (100, 200, 255)
COLOUR_HIGHLIGHT_FROM: Color = (100, 149, 237)  # cornflowerblue
COLOUR_HIGHLIGHT_TO: Color = (65, 105, 225)  # royalblue
COLOUR_WHITE_PIECE: Color = (250, 250, 250)
COLOUR_BLACK_PIECE: Color = (20, 20, 25)
COLOUR_STATUS_TEXT: Color = (220, 220, 220)
COLOUR_STATUS_ERROR: Color = (240, 130, 130)
COLOUR_BOARD_LABEL: Color = (170, 170, 175)

## --- Unicode chess pieces (U+2654 .. U+265F); bundled DejaVu Sans renders them.
_PIECE_GLYPHS: dict[str, str] = {
    "K": "♔",
    "Q": "♕",
    "R": "♖",
    "B": "♗",
    "N": "♘",
    "P": "♙",
    "k": "♚",
    "q": "♛",
    "r": "♜",
    "b": "♝",
    "n": "♞",
    "p": "♟",
}

## --- palette layout: 6 rows x 2 columns of pieces, then walls and empty
_PALETTE_CHARACTERS: list[str] = [
    "K", "k",
    "Q", "q",
    "R", "r",
    "B", "b",
    "N", "n",
    "P", "p",
    encode_position.WALL_CELL, encode_position.EMPTY_CELL,
]

## --- bundled font (covers Latin text + Unicode chess pieces; ships with the package)
_BUNDLED_FONT_NAME: str = "DejaVuSans.ttf"

## icon glyphs fill the cell; letter glyphs render at ~75% of `CELL_SIZE`.
_LETTER_FONT_SIZE: int = int(CELL_SIZE * 0.65)

_DEFAULT_MATE_IN: int = 2
_MAX_MATE_IN: int = 10

##
## === STATE
##

@dataclass
class _GuiState:
    grid: encode_position.Grid
    selected_character: str
    side_to_move: encode_position.Side
    mate_in: int
    principal_variation: list[str] | None
    pv_step_index: int
    status_message: str
    is_error: bool
    use_letter_pieces: bool = False
    solve_thread: threading.Thread | None = None
    cancel_event: threading.Event = field(default_factory=threading.Event)
    solve_progress: solve_puzzle.SearchProgress | None = None
    session_logger: session_log.SessionLogger | None = None
    button_rects: dict[str, Rect] = field(default_factory=dict)
    palette_rects: dict[str, Rect] = field(default_factory=dict)


def _make_initial_state() -> _GuiState:
    return _GuiState(
        grid=_make_default_grid(),
        selected_character="K",
        side_to_move=encode_position.Side.WHITE,
        mate_in=_DEFAULT_MATE_IN,
        principal_variation=None,
        pv_step_index=0,
        status_message="left-click to place; right-click to erase; press SOLVE when ready.",
        is_error=False,
    )


def _make_default_grid() -> encode_position.Grid:
    return [
        [encode_position.EMPTY_CELL] * encode_position.GRID_SIZE
        for _ in range(encode_position.GRID_SIZE)
    ]


##
## === COORDINATE HELPERS
##

def _grid_to_screen(
    *,
    side_to_move: encode_position.Side,
    rank_index: int,
    file_index: int,
) -> tuple[int, int]:
    """
    Convert grid (rank_index, file_index), where rank_index 0 is rank 8 and
    file_index 0 is file `a`, into on-screen (row, col). When black is to
    move, the board flips 180 degrees so the mover's first rank is at the bottom.
    """
    if side_to_move == encode_position.Side.BLACK:
        return (
            encode_position.GRID_SIZE - 1 - rank_index,
            encode_position.GRID_SIZE - 1 - file_index,
        )
    return rank_index, file_index


def _grid_cell_at_pixel(
    *,
    pixel_x: int,
    pixel_y: int,
    side_to_move: encode_position.Side,
) -> tuple[int, int] | None:
    if not (BOARD_ORIGIN_X <= pixel_x < BOARD_ORIGIN_X + BOARD_PIXELS):
        return None
    if not (BOARD_ORIGIN_Y <= pixel_y < BOARD_ORIGIN_Y + BOARD_PIXELS):
        return None
    screen_col = (pixel_x - BOARD_ORIGIN_X) // CELL_SIZE
    screen_row = (pixel_y - BOARD_ORIGIN_Y) // CELL_SIZE
    ## the mapping is its own inverse; flipping twice returns to grid coords.
    return _grid_to_screen(
        side_to_move=side_to_move,
        rank_index=screen_row,
        file_index=screen_col,
    )


def _uci_to_grid_cell(
    *,
    uci_square: str,
) -> tuple[int, int]:
    file_index = ord(uci_square[0]) - ord("a")
    rank_index = encode_position.GRID_SIZE - int(uci_square[1])
    return rank_index, file_index


##
## === DERIVED VIEW STATE
##

def _grid_to_display(
    *,
    state: _GuiState,
) -> tuple[encode_position.Grid, str | None]:
    """Return the grid to draw and the optional last-move UCI for highlighting."""
    if state.principal_variation is None or state.pv_step_index == 0:
        return state.grid, None
    try:
        base_board = make_board.WallBoard.from_grid(
            state.grid,
            side_to_move=state.side_to_move,
        )
    except ValueError:
        return state.grid, None
    board = base_board
    for move in state.principal_variation[: state.pv_step_index]:
        board = board.push(move=move)
    last_move = state.principal_variation[state.pv_step_index - 1]
    return board.as_grid(), last_move


##
## === DRAWING
##

def _draw_frame(
    *,
    screen: pygame.Surface,
    state: _GuiState,
    icon_font: pygame.font.Font,
    letter_font: pygame.font.Font,
    text_font: pygame.font.Font,
) -> None:
    screen.fill(COLOUR_BACKGROUND)
    active_piece_font = letter_font if state.use_letter_pieces else icon_font
    display_grid, last_move = _grid_to_display(state=state)
    _draw_board(
        screen=screen,
        grid=display_grid,
        piece_font=active_piece_font,
        last_move=last_move,
        use_letters=state.use_letter_pieces,
        side_to_move=state.side_to_move,
    )
    _draw_board_labels(
        screen=screen,
        text_font=text_font,
        side_to_move=state.side_to_move,
    )
    _draw_palette(
        screen=screen,
        state=state,
        piece_font=active_piece_font,
        text_font=text_font,
    )
    _draw_controls(
        screen=screen,
        state=state,
        text_font=text_font,
    )
    _draw_status(
        screen=screen,
        state=state,
        text_font=text_font,
    )


def _draw_board(
    *,
    screen: pygame.Surface,
    grid: encode_position.Grid,
    piece_font: pygame.font.Font,
    last_move: str | None,
    use_letters: bool,
    side_to_move: encode_position.Side,
) -> None:
    highlight_cells = _highlight_cells_for(last_move=last_move)
    for rank_index, row in enumerate(grid):
        for file_index, cell in enumerate(row):
            screen_row, screen_col = _grid_to_screen(
                side_to_move=side_to_move,
                rank_index=rank_index,
                file_index=file_index,
            )
            cell_rect = pygame.Rect(
                BOARD_ORIGIN_X + screen_col * CELL_SIZE,
                BOARD_ORIGIN_Y + screen_row * CELL_SIZE,
                CELL_SIZE,
                CELL_SIZE,
            )
            base_colour = _square_colour(
                rank_index=rank_index,
                file_index=file_index,
                cell=cell,
            )
            pygame.draw.rect(screen, base_colour, cell_rect)
            if cell == encode_position.WALL_CELL:
                _draw_wall_cross(screen=screen, rect=cell_rect)
            highlight = highlight_cells.get((rank_index, file_index))
            if highlight is not None:
                pygame.draw.rect(screen, highlight, cell_rect, width=4)
            _draw_piece_glyph(
                screen=screen,
                rect=cell_rect,
                cell=cell,
                piece_font=piece_font,
                use_letters=use_letters,
            )


def _highlight_cells_for(
    *,
    last_move: str | None,
) -> dict[tuple[int, int], Color]:
    if last_move is None or len(last_move) < 4:
        return {}
    from_cell = _uci_to_grid_cell(uci_square=last_move[0:2])
    to_cell = _uci_to_grid_cell(uci_square=last_move[2:4])
    return {
        from_cell: COLOUR_HIGHLIGHT_FROM,
        to_cell: COLOUR_HIGHLIGHT_TO,
    }


def _draw_board_labels(
    *,
    screen: pygame.Surface,
    text_font: pygame.font.Font,
    side_to_move: encode_position.Side,
) -> None:
    """Draw file letters above/below and rank numbers left/right of the board."""
    top_y = BOARD_ORIGIN_Y - LABEL_GUTTER // 2
    bottom_y = BOARD_ORIGIN_Y + BOARD_PIXELS + LABEL_GUTTER // 2
    left_x = BOARD_ORIGIN_X - LABEL_GUTTER // 2
    right_x = BOARD_ORIGIN_X + BOARD_PIXELS + LABEL_GUTTER // 2
    for file_index in range(encode_position.GRID_SIZE):
        file_letter = chr(ord("a") + file_index)
        _, screen_col = _grid_to_screen(
            side_to_move=side_to_move,
            rank_index=0,
            file_index=file_index,
        )
        centre_x = BOARD_ORIGIN_X + screen_col * CELL_SIZE + CELL_SIZE // 2
        _blit_label(
            screen=screen,
            text_font=text_font,
            text=file_letter,
            centre=(centre_x, top_y),
        )
        _blit_label(
            screen=screen,
            text_font=text_font,
            text=file_letter,
            centre=(centre_x, bottom_y),
        )
    for rank_index in range(encode_position.GRID_SIZE):
        rank_number = str(encode_position.GRID_SIZE - rank_index)
        screen_row, _ = _grid_to_screen(
            side_to_move=side_to_move,
            rank_index=rank_index,
            file_index=0,
        )
        centre_y = BOARD_ORIGIN_Y + screen_row * CELL_SIZE + CELL_SIZE // 2
        _blit_label(
            screen=screen,
            text_font=text_font,
            text=rank_number,
            centre=(left_x, centre_y),
        )
        _blit_label(
            screen=screen,
            text_font=text_font,
            text=rank_number,
            centre=(right_x, centre_y),
        )


def _blit_label(
    *,
    screen: pygame.Surface,
    text_font: pygame.font.Font,
    text: str,
    centre: tuple[int, int],
) -> None:
    text_surface = text_font.render(text, True, COLOUR_BOARD_LABEL)
    text_rect = text_surface.get_rect(center=centre)
    screen.blit(text_surface, text_rect)


def _square_colour(
    *,
    rank_index: int,
    file_index: int,
    cell: str,
) -> Color:
    if cell == encode_position.WALL_CELL:
        return COLOUR_WALL
    if (rank_index + file_index) % 2 == 0:
        return COLOUR_LIGHT_SQUARE
    return COLOUR_DARK_SQUARE


def _draw_wall_cross(
    *,
    screen: pygame.Surface,
    rect: pygame.Rect,
) -> None:
    """Draw a diagonal cross spanning the wall cell to make it visually unambiguous."""
    inset = max(4, rect.width // 5)
    line_width = max(2, rect.width // 16)
    pygame.draw.line(
        screen,
        COLOUR_WALL_CROSS,
        (rect.left + inset, rect.top + inset),
        (rect.right - inset, rect.bottom - inset),
        line_width,
    )
    pygame.draw.line(
        screen,
        COLOUR_WALL_CROSS,
        (rect.left + inset, rect.bottom - inset),
        (rect.right - inset, rect.top + inset),
        line_width,
    )


def _draw_piece_glyph(
    *,
    screen: pygame.Surface,
    rect: pygame.Rect,
    cell: str,
    piece_font: pygame.font.Font,
    use_letters: bool,
) -> None:
    if cell not in _PIECE_GLYPHS:
        return
    glyph = cell if use_letters else _PIECE_GLYPHS[cell]
    is_white_piece = cell.isupper()
    fill_colour = COLOUR_WHITE_PIECE if is_white_piece else COLOUR_BLACK_PIECE
    outline_colour = COLOUR_BLACK_PIECE if is_white_piece else COLOUR_WHITE_PIECE
    glyph_surface = _render_outlined_text(
        font=piece_font,
        text=glyph,
        fill_colour=fill_colour,
        outline_colour=outline_colour,
    )
    glyph_rect = glyph_surface.get_rect(center=rect.center)
    screen.blit(glyph_surface, glyph_rect)


def _render_outlined_text(
    *,
    font: pygame.font.Font,
    text: str,
    fill_colour: Color,
    outline_colour: Color,
) -> pygame.Surface:
    fill_surface = font.render(text, True, fill_colour)
    outline_surface = font.render(text, True, outline_colour)
    width, height = fill_surface.get_size()
    combined = pygame.Surface((width + 2, height + 2), pygame.SRCALPHA)
    for delta_x, delta_y in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        combined.blit(outline_surface, (1 + delta_x, 1 + delta_y))
    combined.blit(fill_surface, (1, 1))
    return combined


def _draw_palette(
    *,
    screen: pygame.Surface,
    state: _GuiState,
    piece_font: pygame.font.Font,
    text_font: pygame.font.Font,
) -> None:
    state.palette_rects.clear()
    for index, character in enumerate(_PALETTE_CHARACTERS):
        row = index // PALETTE_COLS
        col = index % PALETTE_COLS
        cell_rect = pygame.Rect(
            PALETTE_ORIGIN_X + col * PALETTE_CELL_SIZE,
            PALETTE_ORIGIN_Y + row * PALETTE_CELL_SIZE,
            PALETTE_CELL_SIZE,
            PALETTE_CELL_SIZE,
        )
        state.palette_rects[character] = cell_rect
        _draw_palette_cell(
            screen=screen,
            rect=cell_rect,
            character=character,
            is_selected=(character == state.selected_character),
            piece_font=piece_font,
            text_font=text_font,
            use_letters=state.use_letter_pieces,
        )


def _draw_palette_cell(
    *,
    screen: pygame.Surface,
    rect: pygame.Rect,
    character: str,
    is_selected: bool,
    piece_font: pygame.font.Font,
    text_font: pygame.font.Font,
    use_letters: bool,
) -> None:
    base_colour: Color
    if character == encode_position.WALL_CELL:
        base_colour = COLOUR_WALL
    elif character == encode_position.EMPTY_CELL:
        base_colour = COLOUR_PANEL
    elif character.isupper():
        ## white piece on a dark cell; the white glyph reads as "white piece"
        base_colour = COLOUR_DARK_SQUARE
    else:
        ## black piece on a light cell; the black glyph reads as "black piece"
        base_colour = COLOUR_LIGHT_SQUARE
    pygame.draw.rect(screen, base_colour, rect)
    if is_selected:
        pygame.draw.rect(screen, COLOUR_SELECTED_OUTLINE, rect, width=3)
    if character == encode_position.EMPTY_CELL:
        label_surface = text_font.render("erase", True, COLOUR_BUTTON_TEXT)
        label_rect = label_surface.get_rect(center=rect.center)
        screen.blit(label_surface, label_rect)
        return
    if character == encode_position.WALL_CELL:
        label_surface = text_font.render("wall", True, COLOUR_BUTTON_TEXT)
        label_rect = label_surface.get_rect(center=rect.center)
        screen.blit(label_surface, label_rect)
        return
    _draw_piece_glyph(
        screen=screen,
        rect=rect,
        cell=character,
        piece_font=piece_font,
        use_letters=use_letters,
    )


def _draw_controls(
    *,
    screen: pygame.Surface,
    state: _GuiState,
    text_font: pygame.font.Font,
) -> None:
    state.button_rects.clear()
    button_specs = _build_button_specs(state=state)
    cursor_x = BOARD_ORIGIN_X
    for button_id, label, width in button_specs:
        button_rect = pygame.Rect(
            cursor_x,
            CONTROLS_ORIGIN_Y,
            width,
            CONTROLS_HEIGHT,
        )
        state.button_rects[button_id] = button_rect
        pygame.draw.rect(screen, COLOUR_BUTTON, button_rect)
        label_surface = text_font.render(label, True, COLOUR_BUTTON_TEXT)
        label_rect = label_surface.get_rect(center=button_rect.center)
        screen.blit(label_surface, label_rect)
        cursor_x += width + 8


def _build_button_specs(
    *,
    state: _GuiState,
) -> list[tuple[str, str, int]]:
    side_label = "side: white" if state.side_to_move == encode_position.Side.WHITE else "side: black"
    solve_label = "cancel" if _is_solving(state=state) else "SOLVE"
    view_label = "letters" if state.use_letter_pieces else "icons"
    return [
        ("toggle_side", side_label, 110),
        ("mate_in_dec", "−", 36),
        ("mate_in_show", f"mate in: {state.mate_in}", 100),
        ("mate_in_inc", "+", 36),
        ("solve", solve_label, 80),
        ("toggle_view", view_label, 70),
        ("clear", "reset", 60),
        ("step_back", "<<", 48),
        ("step_forward", ">>", 48),
    ]


def _is_solving(
    *,
    state: _GuiState,
) -> bool:
    return state.solve_thread is not None and state.solve_thread.is_alive()


def _draw_status(
    *,
    screen: pygame.Surface,
    state: _GuiState,
    text_font: pygame.font.Font,
) -> None:
    status_rect = pygame.Rect(
        BOARD_ORIGIN_X,
        STATUS_ORIGIN_Y,
        WINDOW_WIDTH - 2 * BOARD_ORIGIN_X,
        STATUS_HEIGHT,
    )
    pygame.draw.rect(screen, COLOUR_PANEL, status_rect)
    if _is_solving(state=state) and state.solve_progress is not None:
        message = _format_progress_message(progress=state.solve_progress)
        text_colour = COLOUR_STATUS_TEXT
    else:
        message = state.status_message
        text_colour = COLOUR_STATUS_ERROR if state.is_error else COLOUR_STATUS_TEXT
    label_surface = text_font.render(message, True, text_colour)
    label_rect = label_surface.get_rect(
        midleft=(status_rect.left + 12, status_rect.centery),
    )
    screen.blit(label_surface, label_rect)


##
## === EVENT HANDLING
##

def _handle_mouse_down(
    *,
    state: _GuiState,
    event: pygame.event.Event,
) -> None:
    pixel_x, pixel_y = event.pos
    is_right_click = event.button == 3
    cell = _grid_cell_at_pixel(
        pixel_x=pixel_x,
        pixel_y=pixel_y,
        side_to_move=state.side_to_move,
    )
    if cell is not None:
        _on_board_click(state=state, cell=cell, is_right_click=is_right_click)
        return
    for character, rect in state.palette_rects.items():
        if rect.collidepoint(pixel_x, pixel_y):
            state.selected_character = character
            return
    for button_id, rect in state.button_rects.items():
        if rect.collidepoint(pixel_x, pixel_y):
            _on_control_click(state=state, button_id=button_id)
            return


def _on_board_click(
    *,
    state: _GuiState,
    cell: tuple[int, int],
    is_right_click: bool,
) -> None:
    rank_index, file_index = cell
    character = (
        encode_position.EMPTY_CELL
        if is_right_click
        else state.selected_character
    )
    state.grid[rank_index][file_index] = character
    _exit_solution_view(state=state)


def _on_control_click(
    *,
    state: _GuiState,
    button_id: str,
) -> None:
    if button_id == "toggle_side":
        state.side_to_move = (
            encode_position.Side.BLACK
            if state.side_to_move == encode_position.Side.WHITE
            else encode_position.Side.WHITE
        )
        _exit_solution_view(state=state)
        return
    if button_id == "mate_in_dec":
        state.mate_in = max(1, state.mate_in - 1)
        return
    if button_id == "mate_in_inc":
        state.mate_in = min(_MAX_MATE_IN, state.mate_in + 1)
        return
    if button_id == "solve":
        if _is_solving(state=state):
            state.cancel_event.set()
            return
        _start_solver_thread(state=state)
        return
    if button_id == "clear":
        state.grid = _make_default_grid()
        _exit_solution_view(state=state)
        state.status_message = "board reset."
        state.is_error = False
        return
    if button_id == "toggle_view":
        state.use_letter_pieces = not state.use_letter_pieces
        return
    if button_id == "step_back":
        if state.principal_variation is not None and state.pv_step_index > 0:
            state.pv_step_index -= 1
        return
    if button_id == "step_forward":
        if state.principal_variation is not None and state.pv_step_index < len(state.principal_variation):
            state.pv_step_index += 1
        return


def _exit_solution_view(
    *,
    state: _GuiState,
) -> None:
    state.principal_variation = None
    state.pv_step_index = 0


def _start_solver_thread(
    *,
    state: _GuiState,
) -> None:
    search_plies = 2 * state.mate_in - 1
    try:
        board = make_board.WallBoard.from_grid(
            state.grid,
            side_to_move=state.side_to_move,
        )
    except ValueError as error:
        state.principal_variation = None
        state.pv_step_index = 0
        state.status_message = f"invalid position: {error}"
        state.is_error = True
        if state.session_logger is not None:
            state.session_logger.log_solve(
                fen="<invalid>",
                side_to_move=state.side_to_move.value,
                mate_in_requested=state.mate_in,
                search_plies=search_plies,
                result=session_log.SolveResult.INVALID_POSITION,
                elapsed_seconds=0.0,
                error_message=str(error),
            )
        return
    state.cancel_event.clear()
    state.status_message = "thinking... (click cancel to stop)"
    state.is_error = False
    state.principal_variation = None
    state.pv_step_index = 0
    state.solve_progress = solve_puzzle.SearchProgress()
    state.solve_thread = threading.Thread(
        target=_solve_in_background,
        kwargs={
            "state": state,
            "board": board,
            "plies": search_plies,
            "mate_in": state.mate_in,
        },
        daemon=True,
    )
    state.solve_thread.start()


def _solve_in_background(
    *,
    state: _GuiState,
    board: make_board.WallBoard,
    plies: int,
    mate_in: int,
) -> None:
    progress = state.solve_progress
    start_time = time.monotonic()
    try:
        principal_variation = solve_puzzle.solve_mate_in(
            board=board,
            plies=plies,
            should_cancel=state.cancel_event.is_set,
            progress=progress,
        )
    except Exception as error:  # noqa: BLE001 - defensive; thread must not crash silently
        state.principal_variation = None
        state.pv_step_index = 0
        state.status_message = f"solver crashed: {error}"
        state.is_error = True
        _log_solve_outcome(
            state=state,
            board=board,
            mate_in=mate_in,
            plies=plies,
            result=session_log.SolveResult.ERROR,
            elapsed_seconds=time.monotonic() - start_time,
            principal_variation=None,
            error_message=str(error),
        )
        return
    elapsed_seconds = time.monotonic() - start_time
    if state.cancel_event.is_set():
        state.principal_variation = None
        state.pv_step_index = 0
        state.status_message = "search cancelled."
        state.is_error = False
        _log_solve_outcome(
            state=state,
            board=board,
            mate_in=mate_in,
            plies=plies,
            result=session_log.SolveResult.CANCELLED,
            elapsed_seconds=elapsed_seconds,
            principal_variation=None,
        )
        return
    if principal_variation is None:
        state.principal_variation = None
        state.pv_step_index = 0
        state.status_message = _format_no_mate_message(
            mate_in=mate_in,
            progress=progress,
        )
        state.is_error = False
        _log_solve_outcome(
            state=state,
            board=board,
            mate_in=mate_in,
            plies=plies,
            result=session_log.SolveResult.NO_MATE,
            elapsed_seconds=elapsed_seconds,
            principal_variation=None,
        )
        return
    state.principal_variation = principal_variation
    state.pv_step_index = 0
    pv_text = " ".join(principal_variation)
    full_moves = (len(principal_variation) + 1) // 2
    nodes_searched = progress.nodes if progress is not None else 0
    state.status_message = (
        f"mate in {full_moves}: {pv_text}  |  {nodes_searched:,} nodes  |  use << / >> to step."
    )
    state.is_error = False
    _log_solve_outcome(
        state=state,
        board=board,
        mate_in=mate_in,
        plies=plies,
        result=session_log.SolveResult.MATE_FOUND,
        elapsed_seconds=elapsed_seconds,
        principal_variation=principal_variation,
    )


def _log_solve_outcome(
    *,
    state: _GuiState,
    board: make_board.WallBoard,
    mate_in: int,
    plies: int,
    result: session_log.SolveResult,
    elapsed_seconds: float,
    principal_variation: list[str] | None,
    error_message: str | None = None,
) -> None:
    if state.session_logger is None:
        return
    progress = state.solve_progress
    state.session_logger.log_solve(
        fen=board.fen,
        side_to_move=state.side_to_move.value,
        mate_in_requested=mate_in,
        search_plies=plies,
        result=result,
        elapsed_seconds=elapsed_seconds,
        principal_variation=principal_variation,
        best_score=progress.best_score if progress is not None else None,
        best_principal_variation=(
            list(progress.best_principal_variation) if progress is not None else None
        ),
        nodes_searched=progress.nodes if progress is not None else 0,
        completed_depth=progress.completed_depth if progress is not None else 0,
        error_message=error_message,
    )


def _format_no_mate_message(
    *,
    mate_in: int,
    progress: solve_puzzle.SearchProgress | None,
) -> str:
    """Compose the post-search "no mate" status, including the best line actually found."""
    base = f"no forced mate in {mate_in} moves."
    if progress is None or not progress.best_principal_variation:
        return base
    best_pv = " ".join(progress.best_principal_variation)
    score = progress.best_score
    score_text = _format_score(score=score)
    return (
        f"{base}  best (depth {progress.completed_depth}): {best_pv} [{score_text}]  |  "
        f"{progress.nodes:,} nodes."
    )


def _format_score(
    *,
    score: int | None,
) -> str:
    if score is None:
        return "?"
    if score > solve_puzzle.MATE_THRESHOLD:
        return f"M{solve_puzzle.MATE_SCORE - score}"
    if score < -solve_puzzle.MATE_THRESHOLD:
        return f"-M{solve_puzzle.MATE_SCORE + score}"
    return f"{score:+d}"


def _format_progress_message(
    *,
    progress: solve_puzzle.SearchProgress,
) -> str:
    """Build the live status line shown while the solver thread is running."""
    parts: list[str] = [
        f"thinking... depth {progress.current_depth}/{progress.target_depth}",
        f"{progress.nodes:,} nodes",
    ]
    if progress.completed_depth > 0 and progress.best_principal_variation:
        pv_preview = " ".join(progress.best_principal_variation[:6])
        if len(progress.best_principal_variation) > 6:
            pv_preview += " ..."
        parts.append(
            f"best (d{progress.completed_depth}): {pv_preview} [{_format_score(score=progress.best_score)}]"
        )
    parts.append("(click cancel to stop)")
    return "  |  ".join(parts)


def _reap_finished_solver_thread(
    *,
    state: _GuiState,
) -> None:
    if state.solve_thread is None:
        return
    if state.solve_thread.is_alive():
        return
    state.solve_thread.join()
    state.solve_thread = None


##
## === FONT LOADING
##

def _load_bundled_font(
    *,
    size: int,
) -> pygame.font.Font:
    """Load the bundled `DejaVuSans.ttf` at the given pixel size."""
    font_resource = resources.files("chessmate").joinpath("fonts", _BUNDLED_FONT_NAME)
    with resources.as_file(font_resource) as font_path:
        return pygame.font.Font(str(font_path), size)


##
## === MAIN LOOP
##

def launch() -> None:
    """Launch the pygame puzzle editor; blocks until the window is closed."""
    pygame.init()
    pygame.display.set_caption("ChessMate")
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    icon_font = _load_bundled_font(size=CELL_SIZE - 10)
    letter_font = _load_bundled_font(size=_LETTER_FONT_SIZE)
    text_font = _load_bundled_font(size=14)
    clock = pygame.time.Clock()
    state = _make_initial_state()
    state.session_logger = session_log.SessionLogger.create_default()
    state.session_logger.log_session_start()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.MOUSEBUTTONDOWN:
                _handle_mouse_down(state=state, event=event)
        _draw_frame(
            screen=screen,
            state=state,
            icon_font=icon_font,
            letter_font=letter_font,
            text_font=text_font,
        )
        pygame.display.flip()
        _reap_finished_solver_thread(state=state)
        _ = clock.tick(FPS)

## } MODULE
