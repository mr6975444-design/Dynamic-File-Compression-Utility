
import argparse
import csv
import pathlib
import tempfile
import time

from compress import compress_file
from decompress import decompress_file


def run_benchmark(
    source,
    mode,
    temp_path,
    run_number,
    dictionary_path=None
):
    label = mode

    if dictionary_path:
        label = f"{mode} + dictionary"

    compressed_path = (
        temp_path / f"run_{run_number}_{mode}.zst"
    )

    restored_path = (
        temp_path / f"run_{run_number}_restored"
    )

    start = time.perf_counter()

    compression = compress_file(
        str(source),
        dst=str(compressed_path),
        mode=mode,
        dictionary_path=dictionary_path
    )

    compression_time = time.perf_counter() - start

    start = time.perf_counter()

    decompress_file(
        str(compressed_path),
        str(restored_path)
    )

    decompression_time = time.perf_counter() - start

    original_size = compression["orig_bytes"]
    compressed_size = compression["out_bytes"]

    ratio = compressed_size / max(1, original_size)
    saved = (1 - ratio) * 100

    return {
        "mode": label,
        "original_size": original_size,
        "compressed_size": compressed_size,
        "ratio": ratio,
        "saved": saved,
        "compression_time": compression_time,
        "decompression_time": decompression_time
    }


def benchmark_file(filename, modes, dictionary_path=None):
    source = pathlib.Path(filename)

    if not source.is_file():
        raise FileNotFoundError(filename)

    results = []

    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = pathlib.Path(temp_dir)

        run_number = 1

        for mode in modes:
            results.append(
                run_benchmark(
                    source,
                    mode,
                    temp_path,
                    run_number
                )
            )

            run_number += 1

        if dictionary_path:
            results.append(
                run_benchmark(
                    source,
                    "auto",
                    temp_path,
                    run_number,
                    dictionary_path
                )
            )

    return results


def save_csv_report(results, output_path):
    fields = [
        "mode",
        "original_size",
        "compressed_size",
        "ratio",
        "saved",
        "compression_time",
        "decompression_time"
    ]

    output = pathlib.Path(output_path)

    if output.exists():
        raise FileExistsError(
            f"Report already exists: {output}"
        )

    with output.open("x", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fields
        )

        writer.writeheader()
        writer.writerows(results)

    return str(output)


def main():
    parser = argparse.ArgumentParser(
        description="DFC Compression Benchmark"
    )

    parser.add_argument("file")

    parser.add_argument(
        "--modes",
        nargs="+",
        choices=["auto", "fast", "balanced", "max"],
        default=["auto", "fast", "balanced", "max"]
    )

    parser.add_argument(
        "--dictionary",
        help="Path to a trained Zstandard dictionary"
    )

    parser.add_argument(
        "--csv",
        help="Save benchmark results to a CSV file"
    )

    args = parser.parse_args()

    try:
        results = benchmark_file(
            args.file,
            args.modes,
            args.dictionary
        )

        print("\nDFC COMPRESSION BENCHMARK")
        print("=" * 75)

        for result in results:
            print(f"\nMode: {result['mode']}")
            print("-" * 35)
            print("Original size:", result["original_size"], "bytes")
            print("Compressed size:", result["compressed_size"], "bytes")
            print("Compression ratio:", round(result["ratio"], 4))
            print("Space saved:", round(result["saved"], 2), "%")
            print(
                "Compression time:",
                round(result["compression_time"], 6),
                "seconds"
            )
            print(
                "Decompression time:",
                round(result["decompression_time"], 6),
                "seconds"
            )

        if args.csv:
            report = save_csv_report(
                results,
                args.csv
            )

            print("\nCSV report saved:", report)

        print("\nBenchmark completed successfully.")

    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
