import sys

from dotenv import load_dotenv

from src.clients.supabase_client import SupabaseContactRepository
from src.clients.zapi_client import ZAPIClient
from src.core.config import Config
from src.core.lock import execution_lock
from src.core.logger import get_logger, setup_logging
from src.core.transaction import new_transaction_id
from src.services.contact_service import ContactService

load_dotenv()
setup_logging()


def main() -> None:
    # Configuration (fails fast on missing env vars) 
    try:
        config = Config.from_env()
    except EnvironmentError as exc:
        # Logger not yet initialised; plain print is intentional here
        print(f"FATAL | Configuration error: {exc}", file=sys.stderr)
        sys.exit(1)

    # Generate a unique ID to correlate logs across the entire execution
    transaction_id = new_transaction_id()
    log = get_logger(__name__, transaction_id)

    log.info("Starting b2bflow-messenger.")

    try:
        with execution_lock():
            repository = SupabaseContactRepository(config)
            sender = ZAPIClient(config)
            service = ContactService(config, repository, sender, log)
            service.run()
    except RuntimeError as exc:
        # Lock acquisition failed
        log.error("Execution blocked: %s", exc)
        sys.exit(1)
    except Exception as exc:
        log.exception("Unexpected error: %s", exc)
        sys.exit(1)

    log.info("Done.")


if __name__ == "__main__":
    main()
