from typing import Protocol

from supabase import Client, create_client

from src.core.config import Config
from src.models.contact import Contact


class ContactRepository(Protocol):
    

    def fetch(self, limit: int) -> list[Contact]: ...


class SupabaseContactRepository:
    def __init__(self, config: Config) -> None:
        self._client: Client = create_client(config.supabase_url, config.supabase_key)
        self._table = config.supabase_table

    def fetch(self, limit: int) -> list[Contact]:
        response = (
            self._client.table(self._table)
            .select("name, phone")
            .limit(limit)
            .execute()
        )
        contacts: list[Contact] = []
        for row in response.data or []:
            try:
                contacts.append(Contact(**row))
            except Exception:
                # Skip invalid rows; the service layer logs the warning
                pass
        return contacts
