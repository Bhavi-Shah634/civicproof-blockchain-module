
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class ProjectRecord:
    """Represents a registered CivicProof project."""

    project_id: str
    project_name: str
    department: str
    description: str
    status: str
    created_at: datetime


@dataclass(frozen=True)
class DocumentRecord:
    """Represents a logical document registered under a project."""

    project_id: str
    document_id: str
    filename: str
    sha256_hash: str
    file_size: int
    status: str
    uploaded_at: datetime
    duplicate_matches: tuple

