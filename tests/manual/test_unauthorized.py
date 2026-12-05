import RNS

from rtranslator.core.models import TranslationRequest
from rtranslator.network.client import TranslationClient


def main():
    RNS.Reticulum()

    identity_path = (
        "~/.rtranslator/test_identity_2"
    )

    identity = RNS.Identity.from_file(
        __import__("os").path.expanduser(identity_path)
    )

    if identity is None:
        raise RuntimeError("Unable to load test identity")

    client = TranslationClient(identity)

    destination_hash = (
        "7fc4f75476df249ca5939ea0d3462458"
    )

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

        print("Unexpected success!")
        print(response.translated_text)

    except Exception as error:
        print("Request rejected or failed:")
        print(error)


if __name__ == "__main__":
    main()
