
import argparse

from compress import compress_file
from decompress import decompress_file
from verify import verify_file


def main():
    parser = argparse.ArgumentParser(
        description="Dynamic File Compression Utility"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    # Compression command
    compress_parser = subparsers.add_parser(
        "compress",
        help="Compress a file"
    )

    compress_parser.add_argument("file")

    compress_parser.add_argument(
        "--mode",
        choices=["auto", "fast", "balanced", "max"],
        default="auto"
    )

    compress_parser.add_argument(
        "--dictionary",
        help="Path to a trained Zstandard dictionary"
    )

    compress_parser.add_argument(
        "--output",
        help="Optional output filename"
    )

    # Decompression command
    decompress_parser = subparsers.add_parser(
        "decompress",
        help="Decompress a file"
    )

    decompress_parser.add_argument("file")

    decompress_parser.add_argument(
        "--output",
        help="Restored output filename"
    )

    # Verification command
    verify_parser = subparsers.add_parser(
        "verify",
        help="Verify a compressed file"
    )

    verify_parser.add_argument("file")

    args = parser.parse_args()

    try:
        if args.command == "compress":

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

            ratio = (
                result["out_bytes"] /
                max(1, result["orig_bytes"])
            )

            print("Size ratio:", round(ratio, 3))
            print(
                "Space saved:",
                round((1 - ratio) * 100, 2),
                "%"
            )

        elif args.command == "decompress":

            output = decompress_file(
                args.file,
                args.output
            )

            print("\nDECOMPRESSION COMPLETED")
            print("-----------------------")
            print("Restored file:", output)

        elif args.command == "verify":

            result = verify_file(args.file)

            print("\nVERIFICATION RESULTS")
            print("--------------------")
            print("SHA-256 matches:", result["hash_matches"])
            print("File size matches:", result["size_matches"])

            print(
                "Overall:",
                "PASSED" if result["verified"] else "FAILED"
            )

            if not result["verified"]:
                raise SystemExit(1)

    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
