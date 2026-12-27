
import hashlib
from pathlib import Path


def calculate_sha256(file_path: str, chunk_size: int = 1024 * 1024) -> str:
    """
    Calculate the SHA-256 hash of a file.

    Reads the file in chunks instead of loading the entire
    file into memory.

    Args:
        file_path: Path of the file.
        chunk_size: Number of bytes read at a time.

    Returns:
        SHA-256 hash as a hexadecimal string.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if not path.is_file():
        raise ValueError(f"Not a regular file: {file_path}")

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    sha256 = hashlib.sha256()

    with path.open("rb") as file:
        while True:
            chunk = file.read(chunk_size)

            if not chunk:
                break

            sha256.update(chunk)

    return sha256.hexdigest()

