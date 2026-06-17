from typing import Protocol

import httpx
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from src.core.config import Config


class MessageSender(Protocol):
   

    def send(self, phone: str, message: str) -> bool: ...


class ZAPIClient:
    def __init__(self, config: Config) -> None:
        self._base_url = (
            f"https://api.z-api.io/instances/{config.zapi_instance_id}"
            f"/token/{config.zapi_token}"
        )
        # Client-Token header is required by Z-API for security
        self._headers = {"Client-Token": config.zapi_client_token}
        self._timeout = config.request_timeout
        self._retry_attempts = config.retry_attempts
        self._retry_min_wait = config.retry_min_wait
        self._retry_max_wait = config.retry_max_wait

    def send(self, phone: str, message: str) -> bool:
        send_fn = retry(
            retry=retry_if_exception_type(httpx.RequestError),
            stop=stop_after_attempt(self._retry_attempts),
            wait=wait_exponential(
                min=self._retry_min_wait, max=self._retry_max_wait
            ),
            reraise=True,
        )(self._post)

        return send_fn(phone, message)

    def _post(self, phone: str, message: str) -> bool:
        if not phone or not phone.strip():
            raise ValueError("phone must not be empty.")
        if not message or not message.strip():
            raise ValueError("message must not be empty.")


        url = f"{self._base_url}/send-text"
        payload = {"phone": phone, "message": message}

        response = httpx.post(
            url, json=payload, headers=self._headers, timeout=self._timeout
        )

        if response.status_code == 200:
            return True

        # 5xx → raise so tenacity retries; 4xx → return False (won't fix itself)
        if response.status_code >= 500:
            response.raise_for_status()

        return False
