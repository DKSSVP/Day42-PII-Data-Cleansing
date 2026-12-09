
import re

from backend.pii_cleanser import PIICleanser
from backend.groq_service import generate_privacy_summary


def get_required_input(prompt: str, pattern: str, error_message: str) -> str:
    """Accept input only when it is non-empty and matches the required format."""

    while True:
        value = input(prompt).strip()

        if not value:
            print("This field is required. Please enter a value.")
            continue

        if not re.fullmatch(pattern, value, re.IGNORECASE):
            print(error_message)
            continue

        return value


def main():

    print("\n===================================")
    print("       PII DATA CLEANSING")
    print("===================================")

    print("\nEnter Employee Information")

    name = get_required_input(
        "Enter Employee Name: ",
        r"[A-Za-z][A-Za-z .'-]*",
        "Invalid name. Enter a name containing letters only."
    )

    employee_id = get_required_input(
        "Enter Employee ID: ",
        r"(?:EMP[-_ ]?\d{3,}|[A-Z]{4,}-[A-Z]{2}-\d{6})",
        "Invalid Employee ID. Example: EMP-10245 or Example-IT-123456."
    )

    email = get_required_input(
        "Enter Email Address: ",
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        "Invalid email address. Enter a valid email address."
    )

    phone = get_required_input(
        "Enter Phone Number: ",
        r"(?:(?:\+91|91|0)[\s-]?)?[6-9]\d{9}",
        "Invalid phone number. Enter a valid 10-digit Indian mobile number."
    )

    aadhaar = get_required_input(
        "Enter Aadhaar Number: ",
        r"\d{4}(?:[\s-]?\d{4}){2}",
        "Invalid Aadhaar number. Enter exactly 12 digits."
    )

    pan = get_required_input(
        "Enter PAN Number: ",
        r"[A-Z]{5}\d{4}[A-Z]",
        "Invalid PAN number. Example: ABCDE1234F."
    )

    employee_text = (
        f"Name: {name}, "
        f"Employee ID: {employee_id}, "
        f"Email: {email}, "
        f"Phone: {phone}, "
        f"Aadhaar: {aadhaar}, "
        f"PAN: {pan}"
    )

    cleanser = PIICleanser()

    # Step 1: Detect and mask PII locally.
    sanitized_text, detected_types = cleanser.mask_pii(
        employee_text
    )

    # Step 2: Display sanitized information.
    print("\n--- SANITIZATION RESULT ---")
    print(sanitized_text)

    print("\n--- DETECTED PII CATEGORIES ---")

    if detected_types:
        for pii_type in detected_types:
            print(pii_type)
    else:
        print("No PII detected.")

    # Step 3: Send only sanitized information to Groq.
    print("\n--- GROQ AI PRIVACY ANALYSIS ---")

    try:
        summary = generate_privacy_summary(sanitized_text)
        print(summary)

    except (RuntimeError, ValueError, TypeError) as error:
        print(f"AI processing failed: {error}")


if __name__ == "__main__":
    main()