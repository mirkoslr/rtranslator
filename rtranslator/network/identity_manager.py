"""Manage the Reticulum identity used by rTranslator."""
from pathlib import Path

import RNS

class IdentityManager:
    def __init__(self, identity_path=None):
        if identity_path is None:
            identity_path = (
                Path.home() / ".rtranslator" / "identity"
            )

        self.identity_path = Path(identity_path)
        self.identity = None

    def load_or_create(self):
        # Create application directory
        self.identity_path.parent.mkdir(
            parents=True,
            exist_ok=True,
            mode=0o700,
        )

        # Load existing identity
        if self.identity_path.exists():
            self.identity = RNS.Identity.from_file(
                str(self.identity_path)
            )

            if self.identity is None:
                raise RuntimeError(
                    "Unable to load Reticulum identity"
                )

            return self.identity

        # Generate new identity
        self.identity = RNS.Identity()

        # Save identity
        if not self.identity.to_file(str(self.identity_path)):
            raise RuntimeError(
                "Unable to save Reticulum identity"
            )

        # Protect private key
        self.identity_path.chmod(0o600)

        return self.identity
