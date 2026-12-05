"""Manage the list of authorized Reticulum identities."""
import RNS
from pathlib import Path

class AccessControl:

    def __init__(self, file_path=None):
        if file_path is None:
            file_path = (
                Path.home()
                / ".rtranslator"
                / "allowed_identities"
            )

        self.file_path = Path(file_path)

    def load_allowed_clients(self):
        if not self.file_path.exists():
            return []

        allowed_clients = []
        expected_length = (
            RNS.Identity.TRUNCATED_HASHLENGTH // 8
        )

        with self.file_path.open(
            "r",
            encoding="utf-8",
        ) as file:
            for line_number, line in enumerate(file, start=1):
                value = line.strip()

                if not value or value.startswith("#"):
                    continue

                try:
                    identity_hash = bytes.fromhex(value)
                except ValueError:
                    raise ValueError(
                        f"Invalid identity hash at line {line_number}"
                    )

                if len(identity_hash) != expected_length:
                    raise ValueError(
                        f"Invalid identity hash length at line {line_number}"
                    )

                allowed_clients.append(identity_hash)

        return allowed_clients
