import logging
from unittest.mock import MagicMock

import pytest

from src.clients.supabase_client import ContactRepository
from src.clients.zapi_client import MessageSender
from src.core.config import Config
from src.core.logger import TransactionAdapter
from src.models.contact import Contact
from src.services.contact_service import ContactService


# Fakes


class FakeRepository:
    def __init__(self, contacts: list[Contact]) -> None:
        self._contacts = contacts

    def fetch(self, limit: int) -> list[Contact]:
        return self._contacts[:limit]


class FakeSender:
    def __init__(self, should_succeed: bool = True) -> None:
        self.calls: list[tuple[str, str]] = []
        self.should_succeed = should_succeed

    def send(self, phone: str, message: str) -> bool:
        self.calls.append((phone, message))
        return self.should_succeed


class ErrorSender:
    def send(self, phone: str, message: str) -> bool:
        raise ConnectionError("Timeout")


def make_service(
    contacts: list[Contact],
    sender: MessageSender | None = None,
    config_overrides: dict | None = None,
) -> tuple[ContactService, FakeSender]:
    cfg = MagicMock(spec=Config)
    cfg.max_contacts = 3
    if config_overrides:
        for k, v in config_overrides.items():
            setattr(cfg, k, v)

    fake_sender = sender or FakeSender()
    log = TransactionAdapter(logging.getLogger("test"), "test-txn-id")

    service = ContactService(
        config=cfg,
        repository=FakeRepository(contacts),
        sender=fake_sender,
        logger=log,
    )
    return service, fake_sender


# Tests


class TestContactService:
    def _contacts(self, n: int) -> list[Contact]:
        return [
            Contact(name=f"User{i}", phone=f"5511900000{i:03d}") for i in range(n)
        ]

    def test_sends_message_to_all_contacts(self):
        service, sender = make_service(self._contacts(3))
        result = service.run()

        assert len(result.sent) == 3
        assert len(result.failed) == 0
        assert len(sender.calls) == 3

    def test_message_contains_contact_name(self):
        contacts = [Contact(name="Maria", phone="5511900000001")]
        service, sender = make_service(contacts)
        service.run()

        _, message = sender.calls[0]
        assert "Maria" in message

    def test_no_contacts_returns_empty_result(self):
        service, sender = make_service([])
        result = service.run()

        assert result.total == 0
        assert sender.calls == []

    def test_failed_send_recorded_in_result(self):
        service, sender = make_service(
            self._contacts(2), sender=FakeSender(should_succeed=False)
        )
        result = service.run()

        assert len(result.failed) == 2
        assert len(result.sent) == 0

    def test_network_error_records_failure(self):
        service, _ = make_service(self._contacts(1), sender=ErrorSender())
        result = service.run()

        assert len(result.failed) == 1

    def test_duplicate_phone_skipped(self):
        # Two contacts with same phone, only one should be sent
        contacts = [
            Contact(name="Alice", phone="5511900000001"),
            Contact(name="Alice Clone", phone="5511900000001"),
        ]
        service, sender = make_service(contacts)
        result = service.run()

        assert len(result.sent) == 1
        assert len(result.skipped) == 1
        assert len(sender.calls) == 1
