import logging
from typing import Any, MutableMapping


class TransactionAdapter(logging.LoggerAdapter):

    def __init__(self, logger: logging.Logger, transaction_id: str) -> None:
        super().__init__(logger, {})
        self.transaction_id = transaction_id

    def process(
        self, msg: str, kwargs: MutableMapping[str, Any]
    ) -> tuple[str, MutableMapping[str, Any]]:
        return f"transaction_id={self.transaction_id} | {msg}", kwargs


def setup_logging(level: int = logging.INFO) -> None:
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s | %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )


def get_logger(name: str, transaction_id: str) -> TransactionAdapter:
    return TransactionAdapter(logging.getLogger(name), transaction_id)
