
from pathlib import Path

from blockchain.registry.registry_service import RegistryService
from blockchain.versioning import VersionManager


def main():
    registry = RegistryService()

    registry.create_project(
        "P001",
        "Smart Road Development",
        "Public Works Department"
    )

    sample_dir = Path("sample_files")
    sample_dir.mkdir(exist_ok=True)

    original_file = sample_dir / "road_report_v1.txt"
    original_file.write_text(
        "Original road construction report.",
        encoding="utf-8"
    )

    registry.register_document(
        "P001", "D001", str(original_file)
    )

    manager = VersionManager(registry)

    first = manager.add_initial_version(
        "P001", "D001", str(original_file)
    )

    revised_file = sample_dir / "road_report_v2.txt"
    revised_file.write_text(
        "Updated road construction report with revised measurements.",
        encoding="utf-8"
    )

    second = manager.add_new_version(
        "P001", "D001", str(revised_file)
    )

    print("\n========== CIVICPROOF VERSION MANAGER ==========")

    print(f"\nProject ID: {first.project_id}")
    print(f"Document ID: {first.document_id}")

    print("\nVERSION HISTORY")

    for version in manager.get_version_history("P001", "D001"):
        print(f"\nVersion: {version.version_number}")
        print(f"Filename: {version.filename}")
        print(f"SHA-256: {version.sha256_hash}")
        print(f"File Size: {version.file_size} bytes")

    print("\nLATEST VERSION")
    print(f"Version Number: {second.version_number}")

    print("\nINTEGRITY VERIFICATION")
    print(
        "Version 1:",
        manager.verify_version(
            "P001", "D001", 1, str(original_file)
        )
    )

    print("\n========== DEMO COMPLETED ==========")


if __name__ == "__main__":
    main()

