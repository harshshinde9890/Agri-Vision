"""
Small Gemini API connection test for AgriVision.

Run this file from the backend directory:
    python test_gemin.py

It reads GEMINI_API_KEY and GEMINI_MODEL from the existing backend/.env
through app.core.config.settings. It never prints the API key.
"""

import sys

try:
    from app.core.config import settings
except Exception as exc:
    print("Could not load backend settings from app.core.config.")
    print(f"Error: {type(exc).__name__}: {exc}")
    print("Run this script from the backend directory.")
    sys.exit(1)


def main():
    api_key = settings.gemini_api_key
    model_name = settings.gemini_model

    if not api_key or not api_key.strip():
        print("FAILED: GEMINI_API_KEY was not found in backend/.env.")
        print("Add GEMINI_API_KEY=your_gemini_developer_api_key to backend/.env.")
        sys.exit(1)

    print("Gemini API key loaded from backend settings: YES")
    print(f"Configured model: {model_name}")
    print("API key value: hidden")

    try:
        from google import genai
    except ImportError:
        print("\nFAILED: Google GenAI SDK is not installed.")
        print("Install it in your active backend virtual environment:")
        print("    python -m pip install -U google-genai")
        sys.exit(1)

    try:
        client = genai.Client(api_key=api_key)

        print("\nSending a small test prompt to Gemini...")
        response = client.models.generate_content(
            model=model_name,
            contents="Reply with exactly this sentence: Gemini API connection successful.",
        )

        answer = (response.text or "").strip()

        if not answer:
            print("FAILED: Gemini returned an empty response.")
            print("Check the model response and backend logs.")
            sys.exit(1)

        print("\nSUCCESS: Gemini API request completed.")
        print("Gemini response:")
        print(answer)

    except Exception as exc:
        print("\nFAILED: Gemini API request did not complete.")
        print(f"Error type: {type(exc).__name__}")
        print(f"Error details: {exc}")
        print("\nDo not share your API key. Check that the key is a valid")
        print("Gemini Developer API key, is enabled, and has available quota.")
        sys.exit(1)


if __name__ == "__main__":
    main()
