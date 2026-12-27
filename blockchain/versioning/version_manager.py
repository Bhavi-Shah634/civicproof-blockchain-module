
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from blockchain.hashing.hash_engine import calculate_sha256


@dataclass(frozen=True)
class VersionRecord:
    project_id: str
    document_id: str
    version_number: int
    filename: str
    sha256_hash: str
    file_size: int
    created_at: datetime


class VersionManager:
    """
    Maintains immutable version history for registered documents.
    Uses the Stage 3 RegistryService for project/document validation.
    """

    def __init__(self, registry_service):
        self.registry = registry_service
        self._versions: dict[tuple[str, str], list[VersionRecord]] = {}

    def _get_document(self, project_id, document_id):
        return self.registry.get_document(project_id, document_id)

    def _validate_file(self, file_path):
        path = Path(file_path)

        if not path.exists() or not path.is_file():
            raise FileNotFoundError(f"Document not found: {file_path}")

        return path

    def add_initial_version(
        self, project_id: str, document_id: str, file_path: str
    ) -> VersionRecord:

        document = self._get_document(project_id, document_id)
        key = (project_id, document_id)

        if key in self._versions:
            raise ValueError("Initial version already exists.")

        path = self._validate_file(file_path)
        file_hash = calculate_sha256(str(path))

        if file_hash != document.sha256_hash:
            raise ValueError(
                "File hash does not match the registered document."
            )

        version = VersionRecord(
            project_id=project_id,
            document_id=document_id,
            version_number=1,
            filename=path.name,
            sha256_hash=file_hash,
            file_size=path.stat().st_size,
            created_at=datetime.now(timezone.utc)
        )

        self._versions[key] = [version]

        return version

    def add_new_version(
        self, project_id: str, document_id: str, file_path: str
    ) -> VersionRecord:

        self._get_document(project_id, document_id)

        key = (project_id, document_id)

        if key not in self._versions:
            raise ValueError(
                "Initial version must be registered first."
            )

        path = self._validate_file(file_path)
        file_hash = calculate_sha256(str(path))

        history = self._versions[key]
        latest = history[-1]

        if file_hash == latest.sha256_hash:
            raise ValueError(
                "Document content is unchanged. New version not created."
            )

        version = VersionRecord(
            project_id=project_id,
            document_id=document_id,
            version_number=latest.version_number + 1,
            filename=path.name,
            sha256_hash=file_hash,
            file_size=path.stat().st_size,
            created_at=datetime.now(timezone.utc)
        )

        history.append(version)

        return version

    def get_latest_version(
        self, project_id: str, document_id: str
    ) -> VersionRecord:

        history = self.get_version_history(project_id, document_id)

        return history[-1]

    def get_version_history(
        self, project_id: str, document_id: str
    ) -> list[VersionRecord]:

        key = (project_id, document_id)

        if key not in self._versions:
            raise KeyError("No version history found for this document.")

        return list(self._versions[key])

    def verify_version(
        self,
        project_id: str,
        document_id: str,
        version_number: int,
        file_path: str
    ) -> bool:

        history = self.get_version_history(project_id, document_id)

        matching_version = next(
            (
                version for version in history
                if version.version_number == version_number
            ),
            None
        )

        if matching_version is None:
            raise KeyError(f"Version {version_number} not found.")

        path = self._validate_file(file_path)
        current_hash = calculate_sha256(str(path))

        return current_hash == matching_version.sha256_hash

