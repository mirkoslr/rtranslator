"""Handle text file reading and writing operations."""
from pathlib import Path

class FileHandler:

    def read_file(self, file_path: str) -> str:
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        if not path.is_file():
            raise ValueError(f"Not a file: {file_path}")

        return path.read_text(encoding="utf-8")

    def write_file(self, file_path: str, content: str) -> None:
        path = Path(file_path)

        path.write_text(content, encoding="utf-8")