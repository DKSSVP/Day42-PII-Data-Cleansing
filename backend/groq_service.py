
import os
import requests

from pathlib import Path
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"


def generate_privacy_summary(sanitized_text: str) -> str:
    """
    Send sanitized employee information to Groq
    and generate a privacy summary.
    """

    if not GROQ_API_KEY:
        raise RuntimeError(
            "Groq API key is missing. Configure GROQ_API_KEY in .env."
        )

    if not isinstance(sanitized_text, str):
        raise TypeError("Input must be a string.")

    if not sanitized_text.strip():
        raise ValueError("Sanitized text cannot be empty.")

    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a privacy-aware employee data assistant. "
                    "Analyze only the sanitized information provided. "
                    "Never attempt to identify or reconstruct masked "
                    "personal information. Explain which PII categories "
                    "have been protected."
                )
            },
            {
                "role": "user",
                "content": (
                    "Review the following sanitized employee information "
                    "and provide a short privacy summary:\n"
                    f"{sanitized_text}"
                )
            }
        ],
        "temperature": 0.2
    }

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(
            GROQ_API_URL,
            headers=headers,
            json=payload,
            timeout=60
        )

        response.raise_for_status()

        result = response.json()

        summary = result["choices"][0]["message"]["content"]

        if not isinstance(summary, str) or not summary.strip():
            raise RuntimeError(
                "Groq returned an empty privacy summary."
            )

        return summary.strip()

    except requests.RequestException:
        raise RuntimeError(
            "Unable to communicate with Groq API. "
            "Check the API connection and configuration."
        )

    except (KeyError, IndexError, TypeError, ValueError):
        raise RuntimeError(
            "Groq returned an unexpected response."
        )