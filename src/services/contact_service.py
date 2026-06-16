from dataclasses import dataclass, field

from src.clients.supabase_client import ContactRepository
from src.clients.zapi_client import MessageSender
from src.core.config import Config
from src.core.logger import TransactionAdapter
from src.models.contact import Contact
from src.models.message_template import build_greeting


@dataclass
class ExecutionResult:
    sent: list[str] = field(default_factory=list)
    failed: list[str] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)

    @property
    def total(self) -> int:
        return len(self.sent) + len(self.failed) + len(self.skipped)


class ContactService:
    def __init__(
        self,
        config: Config,
        repository: ContactRepository,
        sender: MessageSender,
        logger: TransactionAdapter,
    ) -> None:
        self._config = config
        self._repository = repository
        self._sender = sender
        self._log = logger
        self._processed: set[str] = set()  # idempotency guard

    def run(self) -> ExecutionResult:
        result = ExecutionResult()

        self._log.info("Fetching contacts from Supabase.")
        contacts = self._repository.fetch(limit=self._config.max_contacts)

        if not contacts:
            self._log.warning("No contacts found.")
            return result

        self._log.info("Found %d contact(s).", len(contacts))

        for contact in contacts:
            self._process(contact, result)

        self._log.info(
            "Execution complete. sent=%d failed=%d skipped=%d",
            len(result.sent),
            len(result.failed),
            len(result.skipped),
        )
        return result

    def _process(self, contact: Contact, result: ExecutionResult) -> None:
        if contact.phone in self._processed:
            self._log.warning(
                "Skipping duplicate contact: name=%s phone=%s",
                contact.name,
                contact.phone,
            )
            result.skipped.append(contact.name)
            return

        self._processed.add(contact.phone)
        message = build_greeting(contact)
        self._log.info("Sending message to %s (%s).", contact.name, contact.phone)

        try:
            success = self._sender.send(phone=contact.phone, message=message)
        except Exception as exc:
            self._log.error(
                "Network error sending to %s: %s", contact.name, exc
            )
            result.failed.append(contact.name)
            return

        if success:
            self._log.info("Message sent successfully to %s.", contact.name)
            result.sent.append(contact.name)
        else:
            self._log.error(
                "API rejected message for %s (non-5xx response).", contact.name
            )
            result.failed.append(contact.name)
