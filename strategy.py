
from dataclasses import dataclass
from detector import detect_file


# Store compression settings
@dataclass
class Plan:
    codec: str
    level: int
    chunk: int
    threads: int
    store: bool = False


# Select compression strategy
def choose_strategy(path, mode="auto"):

    # Get file information
    info = detect_file(path)

    magic = info["magic"]
    mime = info["mime"]
    entropy = info["entropy"]
    text_ratio = info["text_ratio"]

    # Already compressed formats
    if magic in {"gzip", "bz2", "xz", "zstd"}:
        return Plan("store", 0, 0, 0, True)

    # Fast mode
    if mode == "fast":
        return Plan("zstd", 3, 1024*1024, 0)

    # Maximum compression mode
    if mode == "max":
        return Plan("lzma", 7, 1024*1024, 0)

    # Balanced mode
    if mode == "balanced":
        return Plan("zstd", 5, 2*1024*1024, 0)

    # Analyze text content
    texty = text_ratio > 0.7 and entropy < 7.7

    # Text-based files
    if texty or mime in {
        "text/csv",
        "application/json"
    }:
        return Plan("zstd", 8, 4*1024*1024, 0)

    # Already compressed media
    if mime.startswith(("image/", "video/")):
        return Plan("store", 0, 0, 0, True)

    # Default strategy
    return Plan("zstd", 6, 2*1024*1024, 0)


# Test strategy selector
if __name__ == "__main__":

    import sys

    if len(sys.argv) < 2:
        print("Usage: python strategy.py <filename> [mode]")
    else:
        filename = sys.argv[1]
        mode = sys.argv[2] if len(sys.argv) > 2 else "auto"

        plan = choose_strategy(filename, mode)

        print("\nCOMPRESSION STRATEGY")
        print("--------------------")
        print("Codec:", plan.codec)
        print("Level:", plan.level)
        print("Chunk size:", plan.chunk)
        print("Threads:", plan.threads)
        print("Store without compression:", plan.store)
