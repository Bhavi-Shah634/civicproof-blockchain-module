
from datetime import datetime, timezone
from pathlib import Path

from blockchain.hashing.hash_engine import calculate_sha256
from blockchain.duplicate_detection.duplicate_detector import (
    DuplicateDetector
)

from blockchain.registry.models import (
    ProjectRecord,
    DocumentRecord
)


class RegistryService:
    """
    Manages CivicProof projects and their evidence documents.

    Prototype storage is in memory.
    Database persistence will be introduced later.
    """

    def __init__(self, duplicate_detector=None):
        self.projects: dict[str, ProjectRecord] = {}
        self.documents: dict[tuple[str, str], DocumentRecord] = {}

        self.duplicate_detector = (
            duplicate_detector or DuplicateDetector()
        )

    @staticmethod
    def _validate_identifier(value: str, field_name: str):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name} cannot be empty.")

    def create_project(
        self,
        project_id: str,
        project_name: str,
        department: str,
        description: str = ""
    ) -> ProjectRecord:

        self._validate_identifier(project_id, "Project ID")
        self._validate_identifier(project_name, "Project name")
        self._validate_identifier(department, "Department")

        if project_id in self.projects:
            raise ValueError("Project ID already exists.")

        project = ProjectRecord(
            project_id=project_id,
            project_name=project_name,
            department=department,
            description=description,
            status="REGISTERED",
            created_at=datetime.now(timezone.utc)
        )

        self.projects[project_id] = project

        return project

    def get_project(self, project_id: str) -> ProjectRecord:
        if project_id not in self.projects:
            raise KeyError(f"Project not found: {project_id}")

        return self.projects[project_id]

    def register_document(
        self,
        project_id: str,
        document_id: str,
        file_path: str
    ) -> DocumentRecord:

        self._validate_identifier(project_id, "Project ID")
        self._validate_identifier(document_id, "Document ID")

        if project_id not in self.projects:
            raise KeyError(f"Project not found: {project_id}")

        document_key = (project_id, document_id)

        if document_key in self.documents:
            raise ValueError(
                "Document ID already exists in this project."
            )

        path = Path(file_path)

        if not path.exists() or not path.is_file():
            raise FileNotFoundError(f"Document not found: {file_path}")

        file_hash = calculate_sha256(str(path))

        duplicate_matches = self.duplicate_detector.register_evidence(
            project_id=project_id,
            document_id=document_id,
            file_hash=file_hash
        )

        document = DocumentRecord(
            project_id=project_id,
            document_id=document_id,
            filename=path.name,
            sha256_hash=file_hash,
            file_size=path.stat().st_size,
            status="REGISTERED",
            uploaded_at=datetime.now(timezone.utc),
            duplicate_matches=tuple(duplicate_matches)
        )

        self.documents[document_key] = document

        return document

    def get_document(
        self,
        project_id: str,
        document_id: str
    ) -> DocumentRecord:

        document_key = (project_id, document_id)

        if document_key not in self.documents:
            raise KeyError(
                f"Document not found: {project_id}/{document_id}"
            )

        return self.documents[document_key]

    def list_project_documents(
        self,
        project_id: str
    ) -> list[DocumentRecord]:

        if project_id not in self.projects:
            raise KeyError(f"Project not found: {project_id}")

        return [
            document
            for (stored_project_id, _), document
            in self.documents.items()
            if stored_project_id == project_id
        ]

    def total_projects(self) -> int:
        return len(self.projects)

    def total_documents(self) -> int:
        return len(self.documents)

