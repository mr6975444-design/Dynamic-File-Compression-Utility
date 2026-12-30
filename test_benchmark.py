
import csv
from pathlib import Path

import pytest

from benchmark import (
    benchmark_file,
    save_csv_report
)


def test_benchmark_returns_all_modes(tmp_path):
    source = tmp_path / "benchmark.txt"

    source.write_text(
        "Dynamic File Compression Utility\n" * 100
    )

    results = benchmark_file(
        str(source),
        ["auto", "fast", "balanced", "max"]
    )

    assert len(results) == 4

    expected_modes = {
        "auto",
        "fast",
        "balanced",
        "max"
    }

    actual_modes = {
        result["mode"] for result in results
    }

    assert actual_modes == expected_modes

    for result in results:
        assert result["original_size"] > 0
        assert result["compressed_size"] > 0
        assert result["compression_time"] >= 0
        assert result["decompression_time"] >= 0


def test_benchmark_rejects_missing_file():
    with pytest.raises(FileNotFoundError):
        benchmark_file(
            "missing_benchmark_file.txt",
            ["auto"]
        )


def test_benchmark_with_dictionary(tmp_path):
    source = tmp_path / "dictionary_test.txt"

    source.write_text(
        "Dynamic File Compression Utility\n" * 300
    )

    dictionary_path = Path(
        "dictionaries/dfc_dictionary.dict"
    )

    if not dictionary_path.is_file():
        pytest.skip("Trained dictionary not found")

    results = benchmark_file(
        str(source),
        ["auto"],
        str(dictionary_path)
    )

    assert len(results) == 2
    assert results[0]["mode"] == "auto"
    assert results[1]["mode"] == "auto + dictionary"


def test_csv_report_creation(tmp_path):
    results = [
        {
            "mode": "auto",
            "original_size": 1000,
            "compressed_size": 500,
            "ratio": 0.5,
            "saved": 50.0,
            "compression_time": 0.01,
            "decompression_time": 0.005
        }
    ]

    report_path = tmp_path / "test_report.csv"

    saved_path = save_csv_report(
        results,
        report_path
    )

    assert Path(saved_path).is_file()

    with report_path.open(newline="") as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 1
    assert rows[0]["mode"] == "auto"
    assert rows[0]["compressed_size"] == "500"


def test_csv_report_prevents_overwrite(tmp_path):
    report_path = tmp_path / "existing_report.csv"
    report_path.write_text("existing data")

    with pytest.raises(FileExistsError):
        save_csv_report([], report_path)
