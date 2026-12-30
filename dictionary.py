
import pathlib
import zstandard as zstd


def train_dictionary(
    sample_files,
    output_path="dictionaries/dfc_dictionary.dict",
    dictionary_size=8192
):
    """
    Train a Zstandard compression dictionary
    using a collection of sample files.
    """

    if len(sample_files) < 2:
        raise ValueError(
            "At least two sample files are required."
        )

    samples = []

    for filename in sample_files:
        path = pathlib.Path(filename)

        if not path.is_file():
            raise FileNotFoundError(filename)

        data = path.read_bytes()

        if data:
            samples.append(data)

    if len(samples) < 2:
        raise ValueError(
            "At least two non-empty sample files are required."
        )

    total_size = sum(len(sample) for sample in samples)

    if total_size < dictionary_size:
        raise ValueError(
            f"Training data is too small. "
            f"Need at least {dictionary_size} bytes, "
            f"but received {total_size} bytes."
        )

    output = pathlib.Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    try:
        dictionary = zstd.train_dictionary(
            dictionary_size,
            samples
        )

        output.write_bytes(dictionary.as_bytes())

    except zstd.ZstdError as error:
        raise ValueError(
            f"Dictionary training failed: {error}"
        ) from error

    return {
        "dictionary": str(output),
        "dictionary_size": output.stat().st_size,
        "sample_count": len(samples),
        "training_data_size": total_size
    }


def load_dictionary(dictionary_path):
    """
    Load an existing Zstandard dictionary.
    """

    path = pathlib.Path(dictionary_path)

    if not path.is_file():
        raise FileNotFoundError(dictionary_path)

    return zstd.ZstdCompressionDict(
        path.read_bytes()
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="DFC Dictionary Training Utility"
    )

    parser.add_argument(
        "samples",
        nargs="+",
        help="Sample files used for dictionary training"
    )

    parser.add_argument(
        "--output",
        default="dictionaries/dfc_dictionary.dict"
    )

    parser.add_argument(
        "--size",
        type=int,
        default=8192
    )

    args = parser.parse_args()

    try:
        result = train_dictionary(
            args.samples,
            args.output,
            args.size
        )

        print("\nDICTIONARY TRAINING COMPLETED")
        print("-----------------------------")
        print("Dictionary:", result["dictionary"])
        print("Dictionary size:", result["dictionary_size"])
        print("Training files:", result["sample_count"])
        print("Training data:", result["training_data_size"])

    except (OSError, ValueError) as error:
        parser.exit(1, f"Error: {error}\n")
