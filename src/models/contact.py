import re

from pydantic import BaseModel, field_validator


class Contact(BaseModel):
    name: str
    phone: str

    @field_validator("phone")
    @classmethod
    def sanitize_phone(cls, value: str) -> str:
        digits = re.sub(r"\D", "", value)
        if not digits:
            raise ValueError("Phone number contains no digits.")
      # Attach Brazil country code if missing (10 to 11 digit local numbers), this code is used in Brazilian scenario
        if len(digits) in (10, 11):
            digits = "55" + digits
        return digits

    @field_validator("name")
    @classmethod
    def name_must_not_be_empty(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Contact name must not be empty.")
        return stripped
