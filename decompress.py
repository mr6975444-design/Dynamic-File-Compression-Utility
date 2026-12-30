
import pathlib
import json
import shutil
import gzip
import bz2
import lzma
import brotli
import zstandard as zstd

from dictionary import load_dictionary


def decompress_file(src, dst=None):
    src = pathlib.Path(src)

    if not src.is_file():
        raise FileNotFoundError(src)

    manifest_path = pathlib.Path(str(src) + ".dfc.json")

    if not manifest_path.is_file():
        raise FileNotFoundError(
            "Compression manifest not found"
        )

    with open(manifest_path, "r") as f:
        manifest = json.load(f)

    codec = manifest["codec"]

    if dst is None:
        dst = pathlib.Path(manifest["source"]).name

        if pathlib.Path(dst).resolve() == src.resolve():
            dst = src.stem + ".restored"

    dst = pathlib.Path(dst)

    if dst.resolve() == src.resolve():
        raise ValueError(
            "Output cannot overwrite compressed file"
        )

    if dst.exists():
        raise FileExistsError(
            f"Restored output already exists: {dst}"
        )

    dictionary = None
    dictionary_path = manifest.get("dictionary_path")

    if dictionary_path:
        dictionary = load_dictionary(dictionary_path)

        expected_id = manifest.get("dict_id")

        if (
            expected_id is not None
            and dictionary.dict_id() != expected_id
        ):
            raise ValueError(
                "Dictionary ID does not match manifest"
            )

    chunk_size = 1024 * 1024

    try:
        with open(src, "rb") as fi, open(dst, "xb") as fo:

            if codec == "store":
                shutil.copyfileobj(
                    fi, fo, length=chunk_size
                )

            elif codec == "zstd":
                decompressor = zstd.ZstdDecompressor(
                    dict_data=dictionary
                )

                with decompressor.stream_reader(fi) as reader:
                    shutil.copyfileobj(
                        reader, fo, length=chunk_size
                    )

            elif codec == "gzip":
                with gzip.GzipFile(
                    fileobj=fi, mode="rb"
                ) as reader:
                    shutil.copyfileobj(
                        reader, fo, length=chunk_size
                    )

            elif codec == "bz2":
                decompressor = bz2.BZ2Decompressor()

                for chunk in iter(
                    lambda: fi.read(chunk_size), b""
                ):
                    fo.write(decompressor.decompress(chunk))

                if not decompressor.eof:
                    raise ValueError("Incomplete BZ2 file")

            elif codec == "lzma":
                decompressor = lzma.LZMADecompressor()

                for chunk in iter(
                    lambda: fi.read(chunk_size), b""
                ):
                    fo.write(decompressor.decompress(chunk))

                if not decompressor.eof:
                    raise ValueError("Incomplete LZMA file")

            elif codec == "brotli":
                decompressor = brotli.Decompressor()

                for chunk in iter(
                    lambda: fi.read(chunk_size), b""
                ):
                    fo.write(decompressor.process(chunk))

                if not decompressor.is_finished():
                    raise ValueError("Incomplete Brotli file")

            else:
                raise ValueError(
                    f"Unsupported codec: {codec}"
                )

        expected_size = manifest.get("orig_bytes")

        if (
            expected_size is not None
            and dst.stat().st_size != expected_size
        ):
            raise ValueError(
                "Restored file size does not match manifest"
            )

        return str(dst)

    except Exception:
        dst.unlink(missing_ok=True)
        raise


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="DFC File Decompression Utility"
    )

    parser.add_argument("file")
    parser.add_argument("--output")

    args = parser.parse_args()

    try:
        restored = decompress_file(
            args.file,
            args.output
        )

        print("\nDECOMPRESSION COMPLETED")
        print("-----------------------")
        print("Restored file:", restored)

    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Error: {error}\n")
