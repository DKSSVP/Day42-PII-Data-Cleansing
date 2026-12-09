
from backend.pii_cleanser import PIICleanser
from backend import groq_service


def test_groq_receives_only_sanitized_data(monkeypatch):

    original_text = (
        "Name: Prasad, "
        "Employee ID: Example-IT-123456, "
        "Email: prasad@example.com, "
        "Phone: 9123456789, "
        "Aadhaar: 123456789012, "
        "PAN: ABCDE1234F"
    )

    cleanser = PIICleanser()

    sanitized_text, _ = cleanser.mask_pii(original_text)

    captured_request = {}

    class MockResponse:

        def raise_for_status(self):
            pass

        def json(self):
            return {
                "choices": [
                    {
                        "message": {
                            "content": "Privacy analysis successful."
                        }
                    }
                ]
            }

    def mock_post(url, headers, json, timeout):

        captured_request["url"] = url
        captured_request["headers"] = headers
        captured_request["payload"] = json

        return MockResponse()

    monkeypatch.setattr(
        groq_service.requests,
        "post",
        mock_post
    )

    monkeypatch.setattr(
        groq_service,
        "GROQ_API_KEY",
        "test-api-key"
    )

    summary = groq_service.generate_privacy_summary(
        sanitized_text
    )

    outgoing_payload = str(captured_request["payload"])

    # Sanitized information must reach Groq.
    assert "[NAME_MASKED]" in outgoing_payload
    assert "[EMAIL_MASKED]" in outgoing_payload
    assert "[PHONE_MASKED]" in outgoing_payload
    assert "[AADHAAR_MASKED]" in outgoing_payload
    assert "[PAN_MASKED]" in outgoing_payload

    # Original PII must never reach Groq.
    assert "Prasad" not in outgoing_payload
    assert "Example-IT-123456" not in outgoing_payload
    assert "prasad@example.com" not in outgoing_payload
    assert "9123456789" not in outgoing_payload
    assert "123456789012" not in outgoing_payload
    assert "ABCDE1234F" not in outgoing_payload

    assert summary == "Privacy analysis successful."