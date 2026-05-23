## { MODULE

##
## === DEPENDENCIES
##

## stdlib
import json
import secrets
import sys
import threading

from dataclasses import dataclass
from dataclasses import field
from datetime import datetime
from datetime import timezone
from enum import Enum
from pathlib import Path
from typing import Any

##
## === CONSTANTS
##

DEFAULT_LOG_FILENAME: str = "sessions.log"

##
## === SOLVE RESULT
##

class SolveResult(str, Enum):
    """Outcome tag written to the `result` field of a `solve` record."""

    MATE_FOUND = "mate_found"
    NO_MATE = "no_mate"
    CANCELLED = "cancelled"
    INVALID_POSITION = "invalid_position"
    ERROR = "error"

##
## === SESSION LOGGER
##

@dataclass
class SessionLogger:
    """
    Append JSON-lines records to a session log file.

    Each record is one JSON object per line. Writes are guarded by a lock so
    concurrent appends from the solver thread and the UI thread don't interleave.
    Failures to write are reported on stderr and swallowed; the log is a
    debugging aid, never load-bearing.
    """

    log_path: Path
    session_id: str = field(default_factory=lambda: secrets.token_hex(4))
    _write_lock: threading.Lock = field(default_factory=threading.Lock)

    @classmethod
    def create_default(
        cls,
    ) -> "SessionLogger":
        """Construct a logger writing to `sessions.log` in the current working directory."""
        return cls(log_path=Path.cwd() / DEFAULT_LOG_FILENAME)

    def log_session_start(
        self,
    ) -> None:
        """Emit a `session_start` record marking GUI launch."""
        self._append(record={"event": "session_start"})

    def log_solve(
        self,
        *,
        fen: str,
        side_to_move: str,
        mate_in_requested: int,
        search_plies: int,
        result: SolveResult,
        elapsed_seconds: float,
        principal_variation: list[str] | None = None,
        best_score: int | None = None,
        best_principal_variation: list[str] | None = None,
        nodes_searched: int = 0,
        completed_depth: int = 0,
        error_message: str | None = None,
    ) -> None:
        """Emit a `solve` record summarising one SOLVE-button invocation."""
        record: dict[str, Any] = {
            "event": "solve",
            "fen": fen,
            "side_to_move": side_to_move,
            "mate_in_requested": mate_in_requested,
            "search_plies": search_plies,
            "result": result,
            "elapsed_seconds": round(elapsed_seconds, 3),
            "nodes_searched": nodes_searched,
            "completed_depth": completed_depth,
        }
        if principal_variation is not None:
            record["principal_variation"] = principal_variation
            record["mate_distance_plies"] = len(principal_variation)
        if best_score is not None:
            record["best_score"] = best_score
        if best_principal_variation:
            record["best_principal_variation"] = best_principal_variation
        if error_message is not None:
            record["error_message"] = error_message
        self._append(record=record)

    def _append(
        self,
        *,
        record: dict[str, Any],
    ) -> None:
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "session_id": self.session_id,
            **record,
        }
        line = json.dumps(record, ensure_ascii=False) + "\n"
        try:
            with self._write_lock:
                with self.log_path.open("a", encoding="utf-8") as log_file:
                    log_file.write(line)
        except OSError as error:
            ## the log is a debugging convenience; never crash the app over it.
            print(
                f"[chessmate] failed to write session log {self.log_path}: {error}",
                file=sys.stderr,
            )

## } MODULE
