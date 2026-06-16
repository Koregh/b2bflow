import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    supabase_url: str
    supabase_key: str
    supabase_table: str

    zapi_instance_id: str
    zapi_token: str
    zapi_client_token: str

    max_contacts: int
    request_timeout: float
    retry_attempts: int
    retry_min_wait: float
    retry_max_wait: float

    @classmethod
    def from_env(cls) -> "Config":
        missing: list[str] = []

        def require(key: str) -> str:
            value = os.getenv(key, "").strip()
            if not value:
                missing.append(key)
            return value

        config = cls(
            supabase_url=require("SUPABASE_URL"),
            supabase_key=require("SUPABASE_KEY"),
            supabase_table=os.getenv("SUPABASE_TABLE", "contacts"),
            zapi_instance_id=require("ZAPI_INSTANCE_ID"),
            zapi_token=require("ZAPI_TOKEN"),
            zapi_client_token=require("ZAPI_CLIENT_TOKEN"),
            max_contacts=int(os.getenv("MAX_CONTACTS", "3")),
            request_timeout=float(os.getenv("REQUEST_TIMEOUT", "10")),
            retry_attempts=int(os.getenv("RETRY_ATTEMPTS", "3")),
            retry_min_wait=float(os.getenv("RETRY_MIN_WAIT", "1")),
            retry_max_wait=float(os.getenv("RETRY_MAX_WAIT", "8")),
        )

        if missing:
            raise EnvironmentError(
                f"Missing required environment variables: {', '.join(missing)}"
            )

        return config
