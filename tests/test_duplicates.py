
import pytest

from blockchain.duplicate_detection.duplicate_detector import (
    DuplicateDetector
)


def test_identical_files_are_detected(tmp_path):
    file1 = tmp_path / "report.pdf"
    file2 = tmp_path / "final_report.pdf"

    file1.write_bytes(b"CivicProof government evidence")
    file2.write_bytes(b"CivicProof government evidence")

    detector = DuplicateDetector()

    _, first_duplicates = detector.register_file(
        "P001", "D001", str(file1)
    )

    _, second_duplicates = detector.register_file(
        "P002", "D008", str(file2)
    )

    assert first_duplicates == []
    assert len(second_duplicates) == 1
    assert second_duplicates[0].project_id == "P001"
    assert second_duplicates[0].document_id == "D001"


def test_different_content_is_not_duplicate(tmp_path):
    file1 = tmp_path / "report1.txt"
    file2 = tmp_path / "report2.txt"

    file1.write_text("Original evidence")
    file2.write_text("Modified evidence")

    detector = DuplicateDetector()

    detector.register_file("P001", "D001", str(file1))

    _, duplicates = detector.register_file(
        "P001", "D002", str(file2)
    )

    assert duplicates == []


def test_duplicate_across_different_projects(tmp_path):
    file1 = tmp_path / "project1.txt"
    file2 = tmp_path / "project2.txt"

    file1.write_text("Same evidence")
    file2.write_text("Same evidence")

    detector = DuplicateDetector()

    detector.register_file("P001", "D001", str(file1))

    _, duplicates = detector.register_file(
        "P002", "D001", str(file2)
    )

    assert len(duplicates) == 1
    assert duplicates[0].project_id == "P001"


def test_duplicate_registration_preserves_new_reference():
    detector = DuplicateDetector()

    test_hash = "a" * 64

    detector.register_evidence("P001", "D001", test_hash)

    duplicates = detector.register_evidence(
        "P002", "D002", test_hash
    )

    assert len(duplicates) == 1
    assert detector.total_registered_references() == 2


def test_same_reference_is_not_registered_twice():
    detector = DuplicateDetector()

    test_hash = "b" * 64

    detector.register_evidence("P001", "D001", test_hash)
    detector.register_evidence("P001", "D001", test_hash)

    assert detector.total_registered_references() == 1


def test_invalid_hash_is_rejected():
    detector = DuplicateDetector()

    with pytest.raises(ValueError):
        detector.register_evidence("P001", "D001", "invalid-hash")


def test_empty_project_id_is_rejected():
    detector = DuplicateDetector()

    with pytest.raises(ValueError):
        detector.register_evidence("", "D001", "a" * 64)

