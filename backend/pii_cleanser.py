
import re
from typing import Dict, List, Tuple


class PIICleanser:

    PATTERNS = {
        "EMAIL": re.compile(
            r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
        ),

        "PHONE": re.compile(
            r"(?<!\d)(?:\+91[\s-]?|91[\s-]?|0)?[6-9]\d{9}(?!\d)"
        ),

        "AADHAAR": re.compile(
            r"(?<!\d)\d{4}(?:[\s-]?\d{4}){2}(?!\d)"
        ),

        "PAN": re.compile(
            r"\b[A-Z]{5}\d{4}[A-Z]\b",
            re.IGNORECASE
        ),

        "EMPLOYEE_ID": re.compile(
            r"\b(?:EMP[-_ ]?\d{3,}|[A-Z]{4,}-[A-Z]{2}-\d{6})\b",
            re.IGNORECASE
        ),

        "NAME": re.compile(
            r"(?i)\bName\s*:\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)"
        )
    }

    def detect_pii(self, text: str) -> List[Dict[str, object]]:

        if not isinstance(text, str):
            raise TypeError("Input must be a string.")

        detected = []

        for pii_type, pattern in self.PATTERNS.items():

            for match in pattern.finditer(text):

                if pii_type == "NAME":
                    start = match.start(1)
                    end = match.end(1)
                else:
                    start = match.start()
                    end = match.end()

                detected.append({
                    "type": pii_type,
                    "start": start,
                    "end": end
                })

        detected.sort(key=lambda item: item["start"])

        return detected

    def mask_pii(self, text: str) -> Tuple[str, List[str]]:

        detected = self.detect_pii(text)

        sanitized_text = text
        detected_types = []

        for item in reversed(detected):

            start = item["start"]
            end = item["end"]
            pii_type = item["type"]

            placeholder = f"[{pii_type}_MASKED]"

            sanitized_text = (
                sanitized_text[:start]
                + placeholder
                + sanitized_text[end:]
            )

            detected_types.append(pii_type)

        detected_types.reverse()

        return sanitized_text, detected_types


if __name__ == "__main__":

    sample_text = (
        "Name: Prasad, "
        "Employee ID: Example-IT-123456, "
        "Email: prasad@example.com, "
        "Phone: +91 9876543210, "
        "Aadhaar: 1234 5678 9012, "
        "PAN: ABCDE1234F"
    )

    cleanser = PIICleanser()

    sanitized_text, detected_types = cleanser.mask_pii(
        sample_text
    )

    print("\nOriginal Text:")
    print(sample_text)

    print("\nDetected PII Categories:")
    for pii_type in detected_types:
        print(pii_type)

    print("\nSanitized Text:")
    print(sanitized_text)