import logging
import os
from contextlib import contextmanager
from pathlib import Path
from typing import Generator

logger = logging.getLogger(__name__)

LOCK_FILE = Path(".b2bflow.lock")


def _is_process_running(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except (ProcessLookupError, PermissionError):
        return False


def _acquire() -> bool:
    if LOCK_FILE.exists():
        try:
            pid = int(LOCK_FILE.read_text().strip())
            if _is_process_running(pid):
                logger.warning(
                    "Another instance is already running (PID %d). Aborting.", pid
                )
                return False
            logger.info("Removing stale lock file from PID %d.", pid)
            LOCK_FILE.unlink()
        except (ValueError, OSError):
            LOCK_FILE.unlink(missing_ok=True)

    LOCK_FILE.write_text(str(os.getpid()))
    return True


def _release() -> None:
    LOCK_FILE.unlink(missing_ok=True)


@contextmanager
def execution_lock() -> Generator[None, None, None]:
    if not _acquire():
        raise RuntimeError("Could not acquire execution lock.")
    try:
        yield
    finally:
        _release()
