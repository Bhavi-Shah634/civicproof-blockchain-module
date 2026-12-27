
from dataclasses import dataclass
import re

from blockchain.hashing.hash_engine import calculate_sha256


@dataclass(frozen=True)
class EvidenceReference:
    """Identifies a document associated with a project."""

    project_id: str
    document_id: str


class DuplicateDetector:
    """
    Detects identical evidence using SHA-256 hashes.

    This first version uses an in-memory index.
    A database-backed registry will replace it in a later stage.
    """

    def __init__(self):
        self._hash_index: dict[str, list[EvidenceReference]] = {}

    @staticmethod
    def _validate_hash(file_hash: str) -> str:
        normalized_hash = file_hash.lower()

        if not re.fullmatch(r"[a-f0-9]{64}", normalized_hash):
            raise ValueError("Invalid SHA-256 hash.")

        return normalized_hash

    def find_duplicates(self, file_hash: str) -> list[EvidenceReference]:
        """Find previously registered documents with the same hash."""

        normalized_hash = self._validate_hash(file_hash)

        return list(self._hash_index.get(normalized_hash, []))

    def register_evidence(
        self,
        project_id: str,
        document_id: str,
        file_hash: str
    ) -> list[EvidenceReference]:
        """
        Check for existing identical evidence, then register the reference.

        Returns previously registered references with the same hash.
        The new reference is preserved even when a duplicate is found.
        """

        if not project_id.strip():
            raise ValueError("Project ID cannot be empty.")

        if not document_id.strip():
            raise ValueError("Document ID cannot be empty.")

        normalized_hash = self._validate_hash(file_hash)

        reference = EvidenceReference(
            project_id=project_id,
            document_id=document_id
        )

        existing_records = self._hash_index.setdefault(
            normalized_hash, []
        )

        duplicates = list(existing_records)

        # Avoid registering the exact same project-document reference twice.
        if reference not in existing_records:
            existing_records.append(reference)

        return duplicates

    def register_file(
        self,
        project_id: str,
        document_id: str,
        file_path: str
    ) -> tuple[str, list[EvidenceReference]]:
        """Calculate a file's hash and register its evidence reference."""

        file_hash = calculate_sha256(file_path)

        duplicates = self.register_evidence(
            project_id=project_id,
            document_id=document_id,
            file_hash=file_hash
        )

        return file_hash, duplicates

    def total_registered_references(self) -> int:
        """Return the number of unique project-document references."""

        return sum(len(records) for records in self._hash_index.values())

