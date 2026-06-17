from src.models.contact import Contact


def build_greeting(contact: Contact) -> str:
    return f"Olá, {contact.name} tudo bem com você?"