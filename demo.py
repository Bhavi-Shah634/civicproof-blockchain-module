
from blockchain.hashing.hash_engine import calculate_sha256


def main():
    file_path = input("Enter the file path: ").strip()

    try:
        file_hash = calculate_sha256(file_path)

        print("\n========== CIVICPROOF HASH ENGINE ==========")
        print(f"File: {file_path}")
        print(f"SHA-256: {file_hash}")
        print(f"Hash length: {len(file_hash)} characters")
        print("============================================")

    except (FileNotFoundError, ValueError) as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()

