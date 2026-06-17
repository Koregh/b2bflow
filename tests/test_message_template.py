from src.models.contact import Contact
from src.models.message_template import build_greeting


def test_builds_exact_expected_message():
    contact = Contact(name="Maria", phone="5511999990001")
    assert build_greeting(contact) == "Olá, Maria tudo bem com você?"


def test_uses_sanitized_name_with_accent():
    contact = Contact(name="João  ", phone="5511999990002")
    assert build_greeting(contact) == "Olá, João tudo bem com você?"


def test_does_not_mutate_contact():
    contact = Contact(name="Ana", phone="5511999990003")
    build_greeting(contact)
    assert contact.name == "Ana"