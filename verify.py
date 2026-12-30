
import pathlib
import json
import hashlib
import tempfile

from decompress import decompress_file


def sha256_file(path):
    h = hashlib.sha256()

    with open(path, "rb") as f:
        for chunk in iter(
            lambda: f.read(1024 * 1024), b""
        ):
            h.update(chunk)

    return h.hexdigest()


def verify_file(compressed_path):
    compressed_path = pathlib.Path(compressed_path)

    if not compressed_path.is_file():
        raise FileNotFoundError(compressed_path)

    manifest_path = pathlib.Path(
        str(compressed_path) + ".dfc.json"
    )

    if not manifest_path.is_file():
        raise FileNotFoundError(manifest_path)

    with open(manifest_path, "r") as f:
        manifest = json.load(f)

    with tempfile.TemporaryDirectory(
        dir=compressed_path.parent
    ) as temp_dir:

        restored_path = pathlib.Path(
            temp_dir
        ) / "restored.tmp"

        decompress_file(
            compressed_path,
            str(restored_path)
        )

        restored_hash = sha256_file(restored_path)
        expected_hash = manifest["sha256"]

        restored_size = restored_path.stat().st_size
        expected_size = manifest["orig_bytes"]

        hash_matches = restored_hash == expected_hash
        size_matches = restored_size == expected_size

        return {
            "verified": hash_matches and size_matches,
            "hash_matches": hash_matches,
            "size_matches": size_matches,
            "restored_size": restored_size,
            "expected_size": expected_size
        }


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print("Usage: python verify.py <compressed_file>")

    else:
        try:
            result = verify_file(sys.argv[1])

            print("\nVERIFICATION RESULTS")
            print("--------------------")
            print(
                "SHA-256 matches:",
                result["hash_matches"]
            )
            print(
                "File size matches:",
                result["size_matches"]
            )
            print(
                "Restored size:",
                result["restored_size"]
            )
            print(
                "Expected size:",
                result["expected_size"]
            )
            print(
                "Overall verification:",
                "PASSED" if result["verified"] else "FAILED"
            )

        except (OSError, ValueError, KeyError) as error:
            print("Error:", error)
