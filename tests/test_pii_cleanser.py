import pytest

from backend.pii_cleanser import PIICleanser


@pytest.fixture
def cleanser():
    return PIICleanser()


def test_detect_email(cleanser):
    text = "Contact prasad@example.com"
    detected = cleanser.detect_pii(text)

    assert any(item["type"] == "EMAIL" for item in detected)


def test_detect_phone(cleanser):
    text = "Phone +91 9876543210"
    detected = cleanser.detect_pii(text)

    assert any(item["type"] == "PHONE" for item in detected)


def test_detect_aadhaar(cleanser):
    text = "Aadhaar 1234 5678 9012"
    detected = cleanser.detect_pii(text)

    assert any(item["type"] == "AADHAAR" for item in detected)


def test_detect_pan(cleanser):
    text = "PAN ABCDE1234F"
    detected = cleanser.detect_pii(text)

    assert any(item["type"] == "PAN" for item in detected)


def test_detect_employee_id(cleanser):
    text = "Employee EMP-10245"
    detected = cleanser.detect_pii(text)

    assert any(item["type"] == "EMPLOYEE_ID" for item in detected)


def test_mask_all_pii(cleanser):
    text = (
        "Employee EMP-10245, email prasad@example.com, "
        "phone +91 9876543210, Aadhaar 1234 5678 9012, "
        "PAN ABCDE1234F."
    )

    sanitized_text, detected_types = cleanser.mask_pii(text)

    assert "[EMPLOYEE_ID_MASKED]" in sanitized_text
    assert "[EMAIL_MASKED]" in sanitized_text
    assert "[PHONE_MASKED]" in sanitized_text
    assert "[AADHAAR_MASKED]" in sanitized_text
    assert "[PAN_MASKED]" in sanitized_text

    assert len(detected_types) == 5

    assert "EMP-10245" not in sanitized_text
    assert "prasad@example.com" not in sanitized_text
    assert "9876543210" not in sanitized_text
    assert "1234 5678 9012" not in sanitized_text
    assert "ABCDE1234F" not in sanitized_text


def test_empty_input(cleanser):
    sanitized_text, detected_types = cleanser.mask_pii("")

    assert sanitized_text == ""
    assert detected_types == []


def test_invalid_input(cleanser):
    with pytest.raises(TypeError):
        cleanser.mask_pii(12345)