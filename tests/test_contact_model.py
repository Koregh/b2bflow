import pytest
from pydantic import ValidationError

from src.models.contact import Contact


class TestPhoneSanitization:
    def test_strips_formatting(self):
        c = Contact(name="Ana", phone="(11) 99999-1234")
        assert c.phone == "5511999991234"

    def test_already_international(self):
        c = Contact(name="Ana", phone="5511999991234")
        assert c.phone == "5511999991234"

    def test_strips_plus_sign(self):
        c = Contact(name="Ana", phone="+5511999991234")
        assert c.phone == "5511999991234"

    def test_ten_digit_gets_country_code(self):
        c = Contact(name="Ana", phone="1199991234")
        assert c.phone == "551199991234"

    def test_empty_phone_raises(self):
        with pytest.raises(ValidationError):
            Contact(name="Ana", phone="")

    def test_non_digit_only_raises(self):
        with pytest.raises(ValidationError):
            Contact(name="Ana", phone="---")


class TestNameValidation:
    def test_strips_whitespace(self):
        c = Contact(name="  João  ", phone="5511999991234")
        assert c.name == "João"

    def test_empty_name_raises(self):
        with pytest.raises(ValidationError):
            Contact(name="   ", phone="5511999991234")
