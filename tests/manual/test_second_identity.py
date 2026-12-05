
from pathlib import Path
import RNS

identity_path = (
    Path.home() / ".rtranslator" / "test_identity_2"
)

# Initialize Reticulum
RNS.Reticulum()

# Create a separate identity
identity = RNS.Identity()

# Save identity
identity_path.parent.mkdir(
    parents=True,
    exist_ok=True,
    mode=0o700,
)

if not identity.to_file(str(identity_path)):
    raise RuntimeError("Unable to save test identity")

identity_path.chmod(0o600)

print("Second client Identity Hash:")
print(identity.hash.hex())
