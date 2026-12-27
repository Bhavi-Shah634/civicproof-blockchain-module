
from blockchain.duplicate_detection.duplicate_detector import (
    DuplicateDetector
)


def main():
    detector = DuplicateDetector()

    print("\n========== CIVICPROOF DUPLICATE DETECTOR ==========")

    # First evidence upload
    hash1, duplicates1 = detector.register_file(
        project_id="P001",
        document_id="D001",
        file_path="sample_files/evidence.txt"
    )

    print("\nFIRST UPLOAD")
    print("Project ID: P001")
    print("Document ID: D001")
    print("SHA-256:", hash1)
    print("Duplicates found:", len(duplicates1))

    # Second evidence upload: same content, different filename
    hash2, duplicates2 = detector.register_file(
        project_id="P002",
        document_id="D008",
        file_path="sample_files/evidence_copy.txt"
    )

    print("\nSECOND UPLOAD")
    print("Project ID: P002")
    print("Document ID: D008")
    print("SHA-256:", hash2)
    print("Duplicates found:", len(duplicates2))

    for duplicate in duplicates2:
        print("\nExisting matching evidence:")
        print("Project ID:", duplicate.project_id)
        print("Document ID:", duplicate.document_id)

    print("\nTotal registered references:",
          detector.total_registered_references())

    print("\n===================================================")


if __name__ == "__main__":
    main()

