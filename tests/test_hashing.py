
import pytest

from blockchain.hashing.hash_engine import calculate_sha256


def test_same_file_produces_same_hash(tmp_path):
    file_path = tmp_path / "document.txt"
    file_path.write_text("CivicProof evidence document")

    first_hash = calculate_sha256(str(file_path))
    second_hash = calculate_sha256(str(file_path))

    assert first_hash == second_hash


def test_modified_file_produces_different_hash(tmp_path):
    file_path = tmp_path / "document.txt"

    file_path.write_text("Original document")
    original_hash = calculate_sha256(str(file_path))

    file_path.write_text("Modified document")
    modified_hash = calculate_sha256(str(file_path))

    assert original_hash != modified_hash


def test_hash_is_64_characters(tmp_path):
    file_path = tmp_path / "document.txt"
    file_path.write_text("Testing SHA-256")

    file_hash = calculate_sha256(str(file_path))

    assert len(file_hash) == 64


def test_missing_file_raises_error():
    with pytest.raises(FileNotFoundError):
        calculate_sha256("nonexistent_document.pdf")


def test_empty_file_can_be_hashed(tmp_path):
    file_path = tmp_path / "empty.txt"
    file_path.write_bytes(b"")

    file_hash = calculate_sha256(str(file_path))

    assert len(file_hash) == 64

