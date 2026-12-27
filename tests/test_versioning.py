
import pytest

from blockchain.registry.registry_service import RegistryService
from blockchain.versioning import VersionManager


@pytest.fixture
def setup_version_manager(tmp_path):
    registry = RegistryService()

    registry.create_project(
        "P001",
        "Road Development",
        "Public Works"
    )

    original_file = tmp_path / "report.txt"
    original_file.write_text("Original evidence", encoding="utf-8")

    registry.register_document(
        "P001",
        "D001",
        str(original_file)
    )

    manager = VersionManager(registry)

    return manager, original_file


def test_initial_version_is_created(setup_version_manager):
    manager, original_file = setup_version_manager

    version = manager.add_initial_version(
        "P001", "D001", str(original_file)
    )

    assert version.version_number == 1
    assert len(version.sha256_hash) == 64


def test_new_version_increments_number(setup_version_manager, tmp_path):
    manager, original_file = setup_version_manager

    manager.add_initial_version("P001", "D001", str(original_file))

    revised_file = tmp_path / "revised_report.txt"
    revised_file.write_text("Revised evidence", encoding="utf-8")

    version = manager.add_new_version(
        "P001", "D001", str(revised_file)
    )

    assert version.version_number == 2


def test_previous_version_is_preserved(setup_version_manager, tmp_path):
    manager, original_file = setup_version_manager

    first = manager.add_initial_version(
        "P001", "D001", str(original_file)
    )

    revised_file = tmp_path / "revised.txt"
    revised_file.write_text("Revised evidence", encoding="utf-8")

    manager.add_new_version("P001", "D001", str(revised_file))

    history = manager.get_version_history("P001", "D001")

    assert len(history) == 2
    assert history[0].sha256_hash == first.sha256_hash


def test_unchanged_file_does_not_create_version(setup_version_manager):
    manager, original_file = setup_version_manager

    manager.add_initial_version("P001", "D001", str(original_file))

    with pytest.raises(ValueError):
        manager.add_new_version("P001", "D001", str(original_file))


def test_latest_version_is_returned(setup_version_manager, tmp_path):
    manager, original_file = setup_version_manager

    manager.add_initial_version("P001", "D001", str(original_file))

    revised_file = tmp_path / "revised.txt"
    revised_file.write_text("Revised evidence", encoding="utf-8")

    manager.add_new_version("P001", "D001", str(revised_file))

    latest = manager.get_latest_version("P001", "D001")

    assert latest.version_number == 2


def test_version_integrity_verification(setup_version_manager):
    manager, original_file = setup_version_manager

    manager.add_initial_version("P001", "D001", str(original_file))

    assert manager.verify_version(
        "P001", "D001", 1, str(original_file)
    ) is True


def test_modified_file_fails_verification(setup_version_manager, tmp_path):
    manager, original_file = setup_version_manager

    manager.add_initial_version("P001", "D001", str(original_file))

    modified_file = tmp_path / "modified.txt"
    modified_file.write_text("Tampered evidence", encoding="utf-8")

    assert manager.verify_version(
        "P001", "D001", 1, str(modified_file)
    ) is False


def test_initial_version_cannot_be_registered_twice(setup_version_manager):
    manager, original_file = setup_version_manager

    manager.add_initial_version("P001", "D001", str(original_file))

    with pytest.raises(ValueError):
        manager.add_initial_version("P001", "D001", str(original_file))

