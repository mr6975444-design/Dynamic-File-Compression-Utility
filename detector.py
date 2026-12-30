
import mimetypes
import math
from collections import Counter

# File signatures
MAGIC = {
    b"\x1F\x8B": "gzip",
    b"\x42\x5A\x68": "bz2",
    b"\xFD\x37\x7A\x58\x5A\x00": "xz",
    b"\x28\xB5\x2F\xFD": "zstd",
    b"\xFF\xD8\xFF": "jpeg",
    b"\x89PNG\r\n\x1a\n": "png"
}


# Detect file type using magic bytes
def magic_type(path):

    with open(path, "rb") as f:
        head = f.read(16)

    for signature, file_type in MAGIC.items():

        if head.startswith(signature):
            return file_type

    return None


# Calculate entropy and text ratio
def sample_stats(path, n=256*1024):

    with open(path, "rb") as f:
        data = f.read(n)

    if not data:
        return {
            "entropy": 0,
            "text_ratio": 0,
            "nl": 0
        }

    counts = Counter(data)
    total = len(data)

    entropy = -sum(
        (count / total) * math.log2(count / total)
        for count in counts.values()
    )

    text_ratio = sum(
        32 <= b <= 126 or b in (9, 10, 13)
        for b in data
    ) / total

    return {
        "entropy": entropy,
        "text_ratio": text_ratio,
        "nl": data.count(b"\n")
    }


# Detect MIME type
def guess_mime(path):

    mime, _ = mimetypes.guess_type(path)

    return mime or "application/octet-stream"


# Complete detector
def detect_file(path):

    return {
        "magic": magic_type(path),
        "mime": guess_mime(path),
        **sample_stats(path)
    }


# Test the detector independently
if __name__ == "__main__":

    import sys

    if len(sys.argv) != 2:
        print("Usage: python detector.py <filename>")
    else:
        result = detect_file(sys.argv[1])

        print("\nFILE DETECTION RESULTS")
        print("---------------------")

        for key, value in result.items():
            print(f"{key}: {value}")
