import logging
import re
from collections import Counter
from datetime import datetime
from time import perf_counter

from src.paths import LOGS_DIR



logger = logging.getLogger("MyApp")
logger.setLevel(logging.INFO)

_CASTLE_TOOK_RE = re.compile(r"^Castle (\S+) took (\d+)m (\d+)s$")
_SAVED_LEVEL_RE = re.compile(r"saved (\S+) level (\d+)")


class SummaryHandler(logging.Handler):
    """Collects per-session statistics from log records for an end-of-run summary."""

    def __init__(self) -> None:
        super().__init__()
        self.started_at = perf_counter()
        self.castle_counts: Counter[str] = Counter()
        self.castle_durations: list[int] = []
        self.levels: dict[str, int] = {}
        self.restarts = 0
        self.timeouts = 0
        self.invalid_tokens = 0
        self.warnings: Counter[str] = Counter()
        self.last_error: str | None = None

    def emit(self, record: logging.LogRecord) -> None:
        msg = record.getMessage()

        if match := _CASTLE_TOOK_RE.match(msg):
            name, mins, secs = match.groups()
            self.castle_counts[name] += 1
            self.castle_durations.append(int(mins) * 60 + int(secs))
        elif match := _SAVED_LEVEL_RE.search(msg):
            name, level = match.groups()
            self.levels[name] = int(level)

        if "unable to close. restart app." in msg:
            self.restarts += 1
        elif "loading timeout. restart app." in msg:
            self.timeouts += 1
        elif "invalid token." in msg:
            self.invalid_tokens += 1

        if record.levelno == logging.WARNING:
            self.warnings[msg] += 1
        elif record.levelno >= logging.ERROR:
            if record.exc_info and record.exc_info[1] is not None:
                exc_type = type(record.exc_info[1]).__name__
                exc_msg = str(record.exc_info[1]).splitlines()[0] if str(record.exc_info[1]) else ""
                self.last_error = f"{exc_type}: {exc_msg}" if exc_msg else exc_type
            else:
                self.last_error = msg

    def format_lines(self) -> list[str]:
        elapsed = int(perf_counter() - self.started_at)
        hours, rem = divmod(elapsed, 3600)
        mins, secs = divmod(rem, 60)
        duration = f"{hours}h {mins}m {secs}s" if hours else f"{mins}m {secs}s"

        total_castles = len(self.castle_durations)
        if total_castles:
            avg_s = round(sum(self.castle_durations) / total_castles)
            min_s = min(self.castle_durations)
            max_s = max(self.castle_durations)
            castle_stats = (
                f"{total_castles} (avg {avg_s}s, min {min_s}s, max {max_s}s) "
                f"| by castle: {dict(sorted(self.castle_counts.items()))}"
            )
        else:
            castle_stats = "0"

        lines = [
            "=== SESSION SUMMARY ===",
            f"Duration: {duration} | Castles: {castle_stats}",
            f"Levels: {dict(sorted(self.levels.items()))}" if self.levels else "Levels: none",
            f"Restarts: {self.restarts} | Timeouts: {self.timeouts} | Invalid tokens: {self.invalid_tokens}",
            f"Warnings ({sum(self.warnings.values())}): {dict(self.warnings.most_common())}"
            if self.warnings
            else "Warnings: 0",
            f"Last error: {self.last_error or 'none'}",
        ]
        return lines


_summary_handler: SummaryHandler | None = None


def setup_logger(instance_name: str) -> None:
    global _summary_handler
    if logger.handlers:
        return

    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%d-%m-%Y-%H.%M")
    log_filename = LOGS_DIR / f"{instance_name}-{timestamp}.log"

    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s", datefmt="%H:%M:%S")

    file_handler = logging.FileHandler(log_filename, encoding="utf-8")
    file_handler.setFormatter(formatter)
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    _summary_handler = SummaryHandler()

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    logger.addHandler(_summary_handler)


def log_summary() -> None:
    """Log aggregated session stats at shutdown without re-feeding them into SummaryHandler."""
    global _summary_handler
    if _summary_handler is None:
        return

    handler = _summary_handler
    _summary_handler = None
    logger.removeHandler(handler)
    for line in handler.format_lines():
        logger.info(line)
