
import RNS

from rtranslator.network.identity_manager import IdentityManager
from rtranslator.network.client import TranslationClient
from rtranslator.core.models import TranslationRequest


def main():
    # Initialize Reticulum
    RNS.Reticulum()

    # Load local identity
    identity = IdentityManager().load_or_create()

    # Initialize client
    client = TranslationClient(identity)

    # Server destination hash
    destination_hash = input("Server Destination Hash: ").strip()

    # Create translation request
    request = TranslationRequest(
        text="Hello, how are you?",
        source_language="auto",
        target_language="it",
    )

    try:
        response = client.translate(
            destination_hash,
            request,
        )

        print("\nOriginal:", response.original_text)
        print("Detected language:", response.source_language)
        print("Translated:", response.translated_text)

    except Exception as error:
        print(f"\nTranslation failed: {error}")


if __name__ == "__main__":
    main()
