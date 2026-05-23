# ChessMate

`chessmate` is a small puzzle editor and mate solver for **wall chess**: standard chess on an 8x8 board with static walls added to selected squares. Walls are not pieces. Nothing can occupy them, capture them, or move through them. Adding even a few walls opens up new tactical puzzles that do not exist in regular chess (a wall behind a king cuts off an escape, a wall blocking a key diagonal kills a refutation, and so on), and this tool lets you build those positions and search for forced mates.

Under the hood, legal move generation runs through [Fairy-Stockfish](https://github.com/ianfab/Fairy-Stockfish) via [pyffish](https://github.com/ianfab/pyffish) under a custom `wallchess` variant. The GUI is built with [pygame-ce](https://pyga.me/). The mate search is an alpha-beta negamax with iterative deepening, a transposition table, and capture-first move ordering.

---

## Getting setup

Before you start, you will need [uv](https://docs.astral.sh/uv/).

Clone the repo and sync the environment:

```bash
git clone git@github.com:AstroKriel/ChessMate.git
cd ChessMate
uv sync
```

Then launch the GUI:

```bash
uv run main.py
```

The window opens with an empty board and an editor palette down the right-hand side.

---

## Using the GUI

Edit the position with the mouse, then drive the solver from the controls along the bottom.

### Editing the position

Pick a character from the palette on the right, then click on the board.

| Action | Effect |
|---|---|
| Left-click a cell | Place the selected character there |
| Right-click a cell | Erase the cell back to empty (same as picking `erase` first) |
| Palette `wall` | Mark a cell as a static wall |
| Palette `erase` | Switch to erase mode |
| Palette piece | Place that piece next time you left-click |

The board flips 180 degrees when you toggle side-to-move, so the mover's first rank is always at the bottom.

### Bottom controls

| Control | Effect |
|---|---|
| `side: <colour>` | Toggle who is to move |
| `-` and `+` | Decrement and increment the requested mate-in number (range `1..10`) |
| `mate in: <n>` | Read-only label showing the current target; the solver searches `2n-1` plies |
| `SOLVE` | Kick off the search on a background thread; the same button becomes `cancel` while the search is running |
| `letters` and `icons` | Swap between Unicode chess glyphs and ASCII letters for the pieces |
| `reset` | Clear the board |
| `<<` and `>>` | After a mate is found, step backward and forward through the principal variation; the board redraws at each step with the last move highlighted |

While the solver runs, the status bar shows the current depth, total nodes searched, and the best line found so far. If the search finishes without finding a mate in the requested number of moves, the status line also reports the best line the search did find together with its score, so an empty result is debuggable rather than just `None`.

---

## The solver

`solve_puzzle.py` is a textbook iterative-deepening alpha-beta negamax with the usual extras.

| Feature | Purpose |
|---|---|
| Iterative deepening | Search depth `1`, then `2`, then `3`, and so on up to the requested depth; return early as soon as a forced mate within the current depth is proven |
| Transposition table | `dict[fen -> (depth, score, bound, best_move)]` keyed on the position FEN, with exact, lower, and upper bound semantics; the TT-best move is tried first when re-visiting a position |
| Move ordering | TT-best first, then captures sorted by descending captured-piece value, then quiet moves; better ordering means more alpha-beta cutoffs |
| Mate-score normalisation | Mate distances are encoded relative to the current node, not relative to the root, so TT entries are position-invariant and survive across iterations |
| `SearchProgress` | Mutable dataclass updated continuously by the search (nodes, current depth, completed depth, best score, best principal variation); the GUI reads from it for the live status bar, and any other caller can pass one in to follow along |

The TT is keyed on the FEN rather than on a Zobrist hash, which trades a small amount of speed for a much simpler implementation; the same position reached by different move orders still gets reused. Mate distance is stored relative to the node so the same TT entry can be probed from any iterative-deepening pass without rescaling.

---

## Session log

Every GUI launch starts a new session and appends to `sessions.log` in the working directory. The file is git-ignored. Each line is one JSON record.

| Event | Emitted when |
|---|---|
| `session_start` | The GUI launches |
| `solve` | A `SOLVE`-button press finishes (one record per press, regardless of outcome) |

A `solve` record carries the fields below. Empty or non-applicable fields are omitted from the line.

| Field | Description |
|---|---|
| `timestamp` | UTC ISO-8601 time the record was written |
| `session_id` | Random short ID shared across records from the same launch |
| `fen` | Position the solver was given (or `<invalid>` if the grid was rejected) |
| `side_to_move` | `w` or `b` |
| `mate_in_requested` | The mate-in number set on the GUI |
| `search_plies` | The depth passed to the solver (`2 * mate_in_requested - 1`) |
| `result` | One of `mate_found`, `no_mate`, `cancelled`, `invalid_position`, `error` |
| `elapsed_seconds` | Wall-clock seconds the search took |
| `nodes_searched` | Negamax nodes visited |
| `completed_depth` | Deepest iterative-deepening iteration that ran to completion |
| `principal_variation` | UCI moves of the mating line (only on `mate_found`) |
| `mate_distance_plies` | Length of the principal variation (only on `mate_found`) |
| `best_score` | Best score the search returned, side-to-move POV |
| `best_principal_variation` | Best line the search returned at its deepest completed depth |
| `error_message` | Error text (only on `error` or `invalid_position`) |

To list every position where the solver came back empty, along with the best line it did find:

```bash
jq -c 'select(.event == "solve" and .result == "no_mate")' sessions.log
```

---

## Run test suites

Tests live in `utests/` and cover the encoding, board wrapper, solver, and renderer.

Run the full suite from the repo root:

```bash
uv run pytest
```

---

## File structure

```
ChessMate/
├── src/
│   └── chessmate/
│       ├── encode_position.py    # FEN <-> grid encoding; wall (`*`) and piece char validation
│       ├── register_variant.py   # registers the `wallchess` variant with Fairy-Stockfish
│       ├── make_board.py         # `WallBoard` wrapper over pyffish (legal moves, check, push)
│       ├── solve_puzzle.py       # iterative-deepening alpha-beta negamax with TT and move ordering
│       ├── render_board.py       # ANSI terminal renderer (used by `run_session.py`)
│       ├── run_session.py        # scripted CLI session (no GUI) for batch use
│       ├── run_gui.py            # pygame puzzle editor and mate solver UI
│       ├── session_log.py        # append-only JSONL session log
│       └── fonts/                # bundled DejaVu Sans (covers Unicode chess glyphs)
├── utests/                       # unit tests
├── main.py                       # entrypoint; `uv run main.py` launches the GUI
├── pyproject.toml                # project metadata and dependencies
├── uv.lock                       # pinned dependency versions
├── .gitignore
└── README.md                     # this file
```

---

## License

See [LICENSE](./LICENSE).
