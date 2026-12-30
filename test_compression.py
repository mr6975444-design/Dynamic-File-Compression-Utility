
import hashlib

from compress import compress_file
from decompress import decompress_file
from verify import verify_file


def create_test_file(tmp_path):
    original = tmp_path / "test.txt"
    original.write_text(
        "Dynamic File Compression Utility\n" * 100
    )
    return original


def test_compress_and_verify(tmp_path):
    original = create_test_file(tmp_path)

    result = compress_file(str(original))

    compressed = result["output"]

    assert compressed.endswith(".zst")
    assert result["orig_bytes"] > 0
    assert result["out_bytes"] > 0

    verification = verify_file(compressed)

    assert verification["verified"] is True


def test_decompress_matches_original(tmp_path):
    original = create_test_file(tmp_path)

    result = compress_file(str(original))

    restored = tmp_path / "restored.txt"

    decompress_file(result["output"], str(restored))

    original_hash = hashlib.sha256(
        original.read_bytes()
    ).hexdigest()

    restored_hash = hashlib.sha256(
        restored.read_bytes()
    ).hexdigest()

    assert original_hash == restored_hash


def test_empty_file(tmp_path):
    original = tmp_path / "empty.txt"
    original.write_bytes(b"")

    result = compress_file(str(original))

    verification = verify_file(result["output"])

    assert verification["verified"] is True
