# Dynamic File Compression Utility (DFC)

A Python-based file compression utility that analyzes files, selects suitable compression strategies, supports trained Zstandard dictionaries, verifies file integrity, and benchmarks compression performance.

DFC provides both a command-line interface (CLI) and a Streamlit web dashboard for convenient file compression and management.

## Features

- File type detection using MIME types and magic bytes.
- File analysis using entropy and text-content statistics.
- Automatic compression strategy selection.
- Multiple compression modes: Auto, Fast, Balanced, and Max.
- Support for Zstandard, Gzip, Bzip2, LZMA, Brotli, and Store (no compression).
- Zstandard dictionary training and dictionary-based compression.
- Chunk-based file processing.
- SHA-256 integrity verification.
- Safe output handling to prevent accidental overwrites.
- File decompression and restoration.
- Compression benchmarking across different modes.
- CSV benchmark report generation.
- Interactive Streamlit dashboard.
- Automated testing with pytest.

## Technologies Used

- Python 3.11
- Streamlit
- Pandas
- Zstandard
- Brotli
- Pytest
- Python standard libraries

## Project Structure

```text
Dynamic-File-Compression-Utility/
│
├── app.py
├── detector.py
├── strategy.py
├── compress.py
├── decompress.py
├── verify.py
├── cli.py
├── dictionary.py
├── benchmark.py
├── generate_samples.py
│
├── test_compression.py
├── test_benchmark.py
│
├── training_samples/
│
├── dictionaries/
│   └── dfc_dictionary.dict
│
├── benchmark_report.csv
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/mr6975444-design/Dynamic-File-Compression-Utility.git
```

### 2. Enter the project directory

```bash
cd Dynamic-File-Compression-Utility
```

### 3. Create a virtual environment

```bash
python3 -m venv venv
```

### 4. Activate the virtual environment

For macOS and Linux:

```bash
source venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```
## Live Dashboard

The DFC application is deployed on Streamlit Community Cloud.

🚀 **[Open Dynamic File Compression Utility – Live Dashboard](https://dynamic-file-compression-utility-tb6tno95urdjn87qxbe7vm.streamlit.app/)**

Explore file compression, decompression, SHA-256 integrity verification, benchmarking, and dictionary management through the interactive dashboard.
## Dashboard Screenshots

### Dashboard
![DFC Dashboard](screenshots/dashboard.png)

### Compress File
![File Compression](screenshots/compress.png)

### Benchmark
![Compression Benchmark](screenshots/benchmark.png)

### Dictionary
![Dictionary Training](screenshots/dictionary.png)

## Usage

DFC supports both CLI operations and an interactive web dashboard.

### Command-Line Interface

**Compress a file**

```bash
python cli.py compress sample.txt --mode auto
```

**Compress using a trained dictionary**

```bash
python cli.py compress sample.txt --dictionary dictionaries/dfc_dictionary.dict
```

**Decompress a file**

```bash
python cli.py decompress sample.txt.zst --output restored.txt
```

**Verify file integrity**

```bash
python cli.py verify sample.txt.zst
```

### Streamlit Dashboard

Launch the dashboard:

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal, usually:

```text
http://localhost:8501
```

The dashboard provides the following sections:

- **Dashboard:** Project overview and feature summary.
- **Compress File:** Upload and compress files.
- **Decompress File:** Restore compressed files.
- **Verify File:** Check file integrity.
- **Benchmark:** Compare compression performance.
- **Dictionary:** Train and manage Zstandard dictionaries.

## Dictionary Training

DFC supports training custom Zstandard dictionaries using sample files.

To train a dictionary:

1. Launch the Streamlit dashboard.
2. Open the Dictionary section.
3. Upload at least two non-empty training files.
4. Select the dictionary size.
5. Click Train Dictionary.

The trained dictionary is saved at:

```text
dictionaries/dfc_dictionary.dict
```

The dashboard displays the dictionary size, training file count, and dictionary ID.

**Note:** Back up an existing dictionary before replacing it. Dictionary-based decompression requires the matching dictionary to be available.

## Benchmarking

Run a benchmark:

```bash
python benchmark.py training_samples/training_1.txt
```

Benchmark with a dictionary and export a CSV report:

```bash
python benchmark.py training_samples/training_1.txt --dictionary dictionaries/dfc_dictionary.dict --csv benchmark_report.csv
```

The benchmark evaluates compression modes and reports metrics such as:

- Original file size.
- Compressed file size.
- Compression ratio.
- Space saved.
- Compression time.
- Decompression time.

## Automated Testing

Run the complete test suite:

```bash
pytest -v
```

The project includes automated tests for:

- Compression and decompression.
- SHA-256 integrity verification.
- Empty-file handling.
- Benchmark execution across compression modes.
- Dictionary benchmarking.
- CSV report generation.
- Output overwrite protection.

The current automated test suite contains 8 tests, all of which have passed.

## Benchmark Results

In one sample experiment using a repetitive training file:

| Mode | Compressed Size | Space Saved |
|---|---:|---:|
| Auto | 829 bytes | 88.60% |
| Fast | 987 bytes | 86.43% |
| Balanced | 875 bytes | 87.97% |
| Max | 836 bytes | 88.51% |
| Auto + Dictionary | 412 bytes | 94.34% |

Results depend on file content, file size, compression settings, and hardware. These sample results are not representative of all file types.

## Future Improvements

- Parallel compression for improved performance.
- Additional compression algorithms.
- More extensive real-world benchmark datasets.
- Improved dictionary portability and management.
- More detailed performance analysis and reporting.

## Project Information

**Project Name:** Dynamic File Compression Utility (DFC)

**Language:** Python 3.11

**Interface:** Command-Line Interface and Streamlit Dashboard

**Core Concepts:** Adaptive Compression, File Analysis, Zstandard Dictionary Training, Data Integrity Verification, and Performance Benchmarking.

## About

Python-based adaptive file compression utility with a CLI, Streamlit dashboard, Zstandard dictionary training, and integrity verification.

---

**GitHub Repository:** https://github.com/mr6975444-design/Dynamic-File-Compression-Utility
