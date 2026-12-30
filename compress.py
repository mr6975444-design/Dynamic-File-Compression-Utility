
import gzip
import bz2
import lzma
import brotli
import zstandard as zstd

import hashlib
import json
import pathlib
import shutil

from strategy import choose_strategy
from dictionary import load_dictionary


def sha256_file(path):
    h = hashlib.sha256()

    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)

    return h.hexdigest()


def compress_file(
    src,
    dst=None,
    mode="auto",
    dictionary_path=None
):
    path = pathlib.Path(src)

    if not path.is_file():
        raise FileNotFoundError(src)

    plan = choose_strategy(src, mode)

    if dictionary_path and plan.codec != "zstd":
        raise ValueError(
            "Dictionary compression currently requires Zstandard."
        )

    extensions = {
        "zstd": ".zst",
        "gzip": ".gz",
        "bz2": ".bz2",
        "lzma": ".xz",
        "brotli": ".br",
        "store": ".store"
    }

    if plan.codec not in extensions:
        raise ValueError(f"Unsupported codec: {plan.codec}")

    if dst is None:
        dst = str(path) + extensions[plan.codec]

    dst = str(dst)
    output_path = pathlib.Path(dst)

    if output_path.resolve() == path.resolve():
        raise ValueError("Output cannot overwrite the source file")

    if output_path.exists():
        raise FileExistsError(
            f"Output file already exists: {dst}"
        )

    manifest_path = dst + ".dfc.json"

    if pathlib.Path(manifest_path).exists():
        raise FileExistsError(
            f"Manifest already exists: {manifest_path}"
        )

    chunk_size = plan.chunk or 1024 * 1024

    dictionary = None

    if dictionary_path:
        dictionary = load_dictionary(dictionary_path)

    try:
        with open(src, "rb") as fi, open(dst, "xb") as fo:

            if plan.store:
                shutil.copyfileobj(fi, fo, length=chunk_size)

            elif plan.codec == "zstd":
                compressor = zstd.ZstdCompressor(
                    level=plan.level,
                    dict_data=dictionary
                )

                with compressor.stream_writer(
                    fo,
                    closefd=False
                ) as writer:

                    for chunk in iter(
                        lambda: fi.read(chunk_size), b""
                    ):
                        writer.write(chunk)

            elif plan.codec == "gzip":
                with gzip.GzipFile(
                    fileobj=fo,
                    mode="wb",
                    compresslevel=plan.level
                ) as writer:

                    for chunk in iter(
                        lambda: fi.read(chunk_size), b""
                    ):
                        writer.write(chunk)

            elif plan.codec == "bz2":
                compressor = bz2.BZ2Compressor(
                    compresslevel=plan.level
                )

                for chunk in iter(
                    lambda: fi.read(chunk_size), b""
                ):
                    fo.write(compressor.compress(chunk))

                fo.write(compressor.flush())

            elif plan.codec == "lzma":
                compressor = lzma.LZMACompressor(
                    preset=plan.level
                )

                for chunk in iter(
                    lambda: fi.read(chunk_size), b""
                ):
                    fo.write(compressor.compress(chunk))

                fo.write(compressor.flush())

            elif plan.codec == "brotli":
                compressor = brotli.Compressor(
                    quality=min(11, plan.level)
                )

                for chunk in iter(
                    lambda: fi.read(chunk_size), b""
                ):
                    fo.write(compressor.process(chunk))

                fo.write(compressor.finish())

            else:
                raise ValueError(
                    f"Unsupported codec: {plan.codec}"
                )

        manifest = {
            "source": str(path),
            "output": dst,
            "codec": plan.codec,
            "level": plan.level,
            "chunk": plan.chunk,
            "dict_id": (
                dictionary.dict_id()
                if dictionary is not None
                else None
            ),
            "dictionary_path": (
                str(dictionary_path)
                if dictionary_path
                else None
            ),
            "sha256": sha256_file(src),
            "orig_bytes": path.stat().st_size,
            "out_bytes": output_path.stat().st_size
        }

        with open(manifest_path, "x") as f:
            json.dump(manifest, f, indent=4)

        return manifest

    except Exception:
        output_path.unlink(missing_ok=True)
        pathlib.Path(manifest_path).unlink(missing_ok=True)
        raise


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Dynamic File Compression Utility"
    )

    parser.add_argument("file")
    parser.add_argument(
        "--mode",
        choices=["auto", "fast", "balanced", "max"],
        default="auto"
    )
    parser.add_argument(
        "--dictionary",
        help="Path to a trained Zstandard dictionary"
    )
    parser.add_argument(
        "--output",
        help="Optional output filename"
    )

    args = parser.parse_args()

    try:
        result = compress_file(
            args.file,
            dst=args.output,
            mode=args.mode,
            dictionary_path=args.dictionary
        )

        print("\nCOMPRESSION COMPLETED")
        print("---------------------")
        print("Codec:", result["codec"])
        print("Dictionary ID:", result["dict_id"])
        print("Original size:", result["orig_bytes"])
        print("Compressed size:", result["out_bytes"])
        print("Output:", result["output"])

    except (OSError, ValueError) as error:
        parser.exit(1, f"Error: {error}\n")
