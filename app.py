
import streamlit as st
import tempfile
import pathlib
import pandas as pd

from compress import compress_file
from decompress import decompress_file
from verify import verify_file
from benchmark import benchmark_file
from dictionary import train_dictionary, load_dictionary


st.set_page_config(
    page_title="DFC Dashboard",
    page_icon="🗜️",
    layout="wide"
)

st.markdown("""
<style>
.main-title {
    font-size: 36px;
    font-weight: bold;
    color: #4A90E2;
}
.subtitle {
    font-size: 16px;
    color: #888888;
}
</style>
""", unsafe_allow_html=True)


# SIDEBAR
st.sidebar.title("🗜️ DFC Utility")
st.sidebar.write("Dynamic File Compression")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Compress File",
        "Decompress File",
        "Verify File",
        "Benchmark",
        "Dictionary"
    ]
)


# DASHBOARD
if page == "Dashboard":

    st.markdown(
        '<p class="main-title">Dynamic File Compression Utility</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="subtitle">Intelligent file compression and integrity management</p>',
        unsafe_allow_html=True
    )

    st.divider()
    st.subheader("Project Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Compression Modes", "4")
    col2.metric("Supported Codecs", "6")
    col3.metric("Dictionary", "Available")

    st.divider()
    st.subheader("Available Features")

    col1, col2 = st.columns(2)

    with col1:
        st.info("📦 **File Compression**\n\nCompress files using different strategies.")
        st.info("🔄 **File Decompression**\n\nRestore compressed files.")
        st.info("🔐 **Integrity Verification**\n\nVerify files using SHA-256.")

    with col2:
        st.info("📊 **Benchmarking**\n\nCompare compression performance.")
        st.info("📚 **Dictionary Management**\n\nUse the trained Zstandard dictionary.")
        st.info("⚙️ **Smart Strategy Selection**\n\nAutomatically select a compression strategy.")

    st.divider()
    st.caption("DFC Utility | Python 3.11 | Streamlit Dashboard")


# COMPRESSION
elif page == "Compress File":

    st.title("📦 Compress File")
    st.write("Upload a file and compress it using DFC.")

    uploaded_file = st.file_uploader(
        "Choose a file to compress",
        key="compress_upload"
    )

    mode = st.selectbox(
        "Compression Mode",
        ["auto", "fast", "balanced", "max"]
    )

    use_dictionary = st.checkbox(
        "Use trained Zstandard dictionary"
    )

    dictionary_path = pathlib.Path(
        "dictionaries/dfc_dictionary.dict"
    )

    if use_dictionary:
        if dictionary_path.is_file():
            st.success("Zstandard dictionary found.")
        else:
            st.error("Dictionary file not found.")

    if st.button(
        "Compress File",
        type="primary",
        disabled=uploaded_file is None
    ):

        temp_path = None
        output_path = None
        manifest_path = None

        try:
            suffix = pathlib.Path(uploaded_file.name).suffix

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=suffix
            ) as temp_file:

                temp_file.write(uploaded_file.getvalue())
                temp_path = temp_file.name

            if use_dictionary and not dictionary_path.is_file():
                raise FileNotFoundError("Dictionary file not found.")

            with st.spinner("Compressing file..."):

                result = compress_file(
                    temp_path,
                    mode=mode,
                    dictionary_path=(
                        str(dictionary_path)
                        if use_dictionary else None
                    )
                )

            output_path = pathlib.Path(result["output"])
            manifest_path = pathlib.Path(
                str(result["output"]) + ".dfc.json"
            )

            st.success("Compression completed successfully!")

            original_size = result["orig_bytes"]
            compressed_size = result["out_bytes"]

            col1, col2, col3 = st.columns(3)

            col1.metric("Original Size", f"{original_size:,} bytes")
            col2.metric("Compressed Size", f"{compressed_size:,} bytes")

            if original_size:
                saved = (
                    (original_size - compressed_size)
                    / original_size
                ) * 100
                col3.metric("Space Saved", f"{saved:.2f}%")
            else:
                col3.metric("Space Saved", "N/A")

            st.write("**Selected Codec:**", result["codec"])
            st.write("**Dictionary ID:**", result["dict_id"])

            st.download_button(
                "Download Compressed File",
                data=output_path.read_bytes(),
                file_name=uploaded_file.name + output_path.suffix,
                mime="application/octet-stream"
            )

            st.download_button(
                "Download Compression Manifest",
                data=manifest_path.read_bytes(),
                file_name=manifest_path.name,
                mime="application/json"
            )

        except Exception as error:
            st.error(f"Compression failed: {error}")

        finally:
            if output_path:
                output_path.unlink(missing_ok=True)

            if manifest_path:
                manifest_path.unlink(missing_ok=True)

            if temp_path:
                pathlib.Path(temp_path).unlink(missing_ok=True)


# DECOMPRESSION
elif page == "Decompress File":

    st.title("🔄 Decompress File")
    st.write("Restore a compressed file using its DFC manifest.")

    compressed_file = st.file_uploader(
        "Upload compressed file",
        key="decompress_upload"
    )

    manifest_file = st.file_uploader(
        "Upload matching .dfc.json manifest",
        type=["json"],
        key="manifest_upload"
    )

    if st.button(
        "Decompress File",
        type="primary",
        disabled=(
            compressed_file is None or manifest_file is None
        )
    ):

        temp_compressed = None
        temp_manifest = None
        restored_path = None

        try:
            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".compressed"
            ) as temp_file:

                temp_file.write(compressed_file.getvalue())
                temp_compressed = pathlib.Path(temp_file.name)

            temp_manifest = pathlib.Path(
                str(temp_compressed) + ".dfc.json"
            )

            temp_manifest.write_bytes(
                manifest_file.getvalue()
            )

            restored_name = pathlib.Path(
                manifest_file.name.replace(".dfc.json", "")
            ).name

            restored_path = (
                pathlib.Path(tempfile.gettempdir())
                / f"dfc_restored_{restored_name}"
            )

            if restored_path.exists():
                restored_path.unlink()

            with st.spinner("Decompressing file..."):

                restored_file = decompress_file(
                    temp_compressed,
                    dst=restored_path
                )

            restored_path = pathlib.Path(restored_file)

            st.success("Decompression completed successfully!")

            st.write("**Restored File:**", restored_name)
            st.write(
                "**Restored Size:**",
                f"{restored_path.stat().st_size:,} bytes"
            )

            st.download_button(
                "Download Restored File",
                data=restored_path.read_bytes(),
                file_name=restored_name,
                mime="application/octet-stream"
            )

        except Exception as error:
            st.error(f"Decompression failed: {error}")

        finally:
            if temp_compressed:
                temp_compressed.unlink(missing_ok=True)

            if temp_manifest:
                temp_manifest.unlink(missing_ok=True)

            if restored_path:
                restored_path.unlink(missing_ok=True)


# VERIFICATION
elif page == "Verify File":

    st.title("🔐 File Integrity Verification")

    st.write(
        "Verify a compressed file using its SHA-256 manifest."
    )

    compressed_file = st.file_uploader(
        "Upload compressed file",
        key="verify_compressed_upload"
    )

    manifest_file = st.file_uploader(
        "Upload matching .dfc.json manifest",
        type=["json"],
        key="verify_manifest_upload"
    )

    if st.button(
        "Verify File Integrity",
        type="primary",
        disabled=(
            compressed_file is None or manifest_file is None
        )
    ):

        temp_compressed = None
        temp_manifest = None

        try:
            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".compressed"
            ) as temp_file:

                temp_file.write(compressed_file.getvalue())
                temp_compressed = pathlib.Path(temp_file.name)

            temp_manifest = pathlib.Path(
                str(temp_compressed) + ".dfc.json"
            )

            temp_manifest.write_bytes(
                manifest_file.getvalue()
            )

            with st.spinner("Verifying file integrity..."):

                result = verify_file(temp_compressed)

            st.divider()

            if result["verified"]:
                st.success("VERIFICATION PASSED")
            else:
                st.error("VERIFICATION FAILED")

            col1, col2 = st.columns(2)

            col1.metric(
                "SHA-256 Match",
                "Yes" if result["hash_matches"] else "No"
            )

            col2.metric(
                "File Size Match",
                "Yes" if result["size_matches"] else "No"
            )

            st.write(
                "**Restored Size:**",
                f'{result["restored_size"]:,} bytes'
            )

            st.write(
                "**Expected Size:**",
                f'{result["expected_size"]:,} bytes'
            )

        except Exception as error:
            st.error(f"Verification failed: {error}")

        finally:
            if temp_compressed:
                temp_compressed.unlink(missing_ok=True)

            if temp_manifest:
                temp_manifest.unlink(missing_ok=True)


# BENCHMARK
elif page == "Benchmark":

    st.title("📊 Compression Benchmark")

    st.write(
        "Compare compression performance across different DFC modes."
    )

    uploaded_file = st.file_uploader(
        "Upload a file for benchmarking",
        key="benchmark_upload"
    )

    selected_modes = st.multiselect(
        "Select compression modes",
        ["auto", "fast", "balanced", "max"],
        default=["auto", "fast", "balanced", "max"]
    )

    use_dictionary = st.checkbox(
        "Include auto mode with trained dictionary",
        key="benchmark_dictionary"
    )

    dictionary_path = pathlib.Path(
        "dictionaries/dfc_dictionary.dict"
    )

    if use_dictionary:
        if dictionary_path.is_file():
            st.success("Dictionary file found.")
        else:
            st.error("Dictionary file not found.")

    if st.button(
        "Run Benchmark",
        type="primary",
        disabled=(
            uploaded_file is None
            or not selected_modes
            or (use_dictionary and not dictionary_path.is_file())
        )
    ):

        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=pathlib.Path(uploaded_file.name).suffix
            ) as temp_file:

                temp_file.write(uploaded_file.getvalue())
                temp_path = pathlib.Path(temp_file.name)

            dictionary = (
                str(dictionary_path)
                if use_dictionary else None
            )

            with st.spinner("Running benchmark..."):

                results = benchmark_file(
                    temp_path,
                    selected_modes,
                    dictionary
                )

            st.session_state["benchmark_results"] = results

            st.success("Benchmark completed successfully!")

        except Exception as error:
            st.error(f"Benchmark failed: {error}")

        finally:
            if temp_path:
                temp_path.unlink(missing_ok=True)

    if "benchmark_results" in st.session_state:

        results = st.session_state["benchmark_results"]

        st.divider()
        st.subheader("Benchmark Results")

        df = pd.DataFrame(results)

        display_df = df.copy()

        display_df["original_size"] = display_df[
            "original_size"
        ].map(lambda value: f"{value:,} bytes")

        display_df["compressed_size"] = display_df[
            "compressed_size"
        ].map(lambda value: f"{value:,} bytes")

        display_df["ratio"] = display_df["ratio"].map(
            lambda value: round(value, 4)
        )

        display_df["saved"] = display_df["saved"].map(
            lambda value: f"{value:.2f}%"
        )

        display_df["compression_time"] = display_df[
            "compression_time"
        ].map(lambda value: round(value, 6))

        display_df["decompression_time"] = display_df[
            "decompression_time"
        ].map(lambda value: round(value, 6))

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Compression Size Comparison")

        chart_df = df.set_index("mode")[
            ["original_size", "compressed_size"]
        ]

        st.bar_chart(chart_df)

        st.subheader("Space Saved Comparison")

        saved_df = df.set_index("mode")[["saved"]]

        st.bar_chart(saved_df)

        st.subheader("Processing Time Comparison")

        time_df = df.set_index("mode")[
            ["compression_time", "decompression_time"]
        ]

        st.bar_chart(time_df)

        csv_data = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Benchmark CSV Report",
            data=csv_data,
            file_name="benchmark_report.csv",
            mime="text/csv"
        )


# DICTIONARY MANAGEMENT
elif page == "Dictionary":

    st.title("📚 Dictionary Management")

    st.write(
        "Train and manage a Zstandard dictionary using sample files."
    )

    dictionary_path = pathlib.Path(
        "dictionaries/dfc_dictionary.dict"
    )

    st.subheader("Current Dictionary")

    if dictionary_path.is_file():

        try:
            dictionary = load_dictionary(dictionary_path)

            col1, col2 = st.columns(2)

            col1.metric(
                "Dictionary Size",
                f"{dictionary_path.stat().st_size:,} bytes"
            )

            col2.metric(
                "Dictionary ID",
                str(dictionary.dict_id())
            )

            st.success("Dictionary is available and loaded successfully.")

            st.download_button(
                "Download Existing Dictionary",
                data=dictionary_path.read_bytes(),
                file_name=dictionary_path.name,
                mime="application/octet-stream"
            )

        except Exception as error:
            st.error(f"Unable to load dictionary: {error}")

    else:
        st.warning("No trained dictionary found yet.")

    st.divider()

    st.subheader("Train New Dictionary")

    st.write(
        "Upload at least two non-empty sample files. "
        "The combined training data must meet the selected dictionary size."
    )

    sample_files = st.file_uploader(
        "Upload training sample files",
        accept_multiple_files=True,
        key="dictionary_samples"
    )

    dictionary_size = st.selectbox(
        "Dictionary Size",
        [1024, 2048, 4096, 8192, 16384],
        index=3,
        format_func=lambda size: f"{size:,} bytes"
    )

    if st.button(
        "Train Dictionary",
        type="primary",
        disabled=not sample_files or len(sample_files) < 2
    ):

        temp_dir = None

        try:
            temp_dir = tempfile.TemporaryDirectory()

            sample_paths = []

            for index, uploaded_sample in enumerate(sample_files):

                sample_path = (
                    pathlib.Path(temp_dir.name)
                    / f"sample_{index}_{pathlib.Path(uploaded_sample.name).name}"
                )

                sample_path.write_bytes(
                    uploaded_sample.getvalue()
                )

                sample_paths.append(str(sample_path))

            with st.spinner("Training Zstandard dictionary..."):

                result = train_dictionary(
                    sample_paths,
                    output_path=str(dictionary_path),
                    dictionary_size=dictionary_size
                )

            st.success("Dictionary training completed successfully!")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Dictionary Size",
                f'{result["dictionary_size"]:,} bytes'
            )

            col2.metric(
                "Training Files",
                result["sample_count"]
            )

            col3.metric(
                "Training Data",
                f'{result["training_data_size"]:,} bytes'
            )

            trained_dictionary = load_dictionary(
                result["dictionary"]
            )

            st.write(
                "**New Dictionary ID:**",
                trained_dictionary.dict_id()
            )

            st.info(
                "The new dictionary is saved at "
                "`dictionaries/dfc_dictionary.dict`."
            )

        except Exception as error:
            st.error(f"Dictionary training failed: {error}")

        finally:
            if temp_dir:
                temp_dir.cleanup()
