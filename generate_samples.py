
import pathlib

output_dir = pathlib.Path("training_samples")
output_dir.mkdir(exist_ok=True)

templates = [
    """
    Dynamic File Compression Utility
    File name: {name}
    File type: {file_type}
    Compression algorithm: {algorithm}
    Original size: {size} bytes
    Compressed size: {compressed} bytes
    Compression ratio: {ratio}
    Verification status: PASSED
    SHA256 checksum: {checksum}
    """,
    """
    File Compression Report
    Project: Dynamic File Compression
    Input file: {name}
    Detected format: {file_type}
    Selected codec: {algorithm}
    Input size: {size}
    Output size: {compressed}
    Integrity verification: successful
    Checksum: {checksum}
    """,
    """
    Compression Analysis
    File: {name}
    Algorithm: {algorithm}
    Format: {file_type}
    Data size: {size}
    Result size: {compressed}
    Ratio: {ratio}
    Status: completed
    Hash: {checksum}
    """
]

names = [
    "report.txt",
    "document.csv",
    "records.json",
    "project.log",
    "backup.txt"
]

file_types = ["text", "csv", "json", "log"]
algorithms = ["zstd", "gzip", "lzma", "brotli"]

for i in range(20):
    content = ""

    for j in range(30):
        template = templates[(i + j) % len(templates)]

        record = template.format(
            name=names[(i + j) % len(names)],
            file_type=file_types[(i + j) % len(file_types)],
            algorithm=algorithms[(i + j) % len(algorithms)],
            size=1000 + i * 100 + j * 50,
            compressed=500 + i * 50 + j * 20,
            ratio=round(0.5 + (j % 5) * 0.1, 2),
            checksum=f"abc123{i:03d}{j:03d}"
        )

        content += record + "\n"

    filename = output_dir / f"training_{i + 1}.txt"
    filename.write_text(content)

print("Training samples generated successfully.")
print("Number of files:", 20)
print("Location:", output_dir)
