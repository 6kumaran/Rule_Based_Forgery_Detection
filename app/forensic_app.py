import streamlit as st
from PIL import Image
import os
import sys

# =========================================
# PROJECT PATH
# =========================================

current_dir = os.path.dirname(
    os.path.abspath(__file__)
)

project_root = os.path.abspath(
    os.path.join(current_dir, "..")
)

sys.path.append(project_root)

# =========================================
# IMPORTS
# =========================================

from src.forensic.geometry_analysis import (
    analyze_geometry
)
from src.forensic.exif_analysis import analyze_exif
from src.forensic.copy_move_detection import detect_copy_move
from src.forensic.edge_analysis import analyze_edges
from src.forensic.report_generator import generate_forensic_report

from src.ela.ela_analysis import generate_ela_image
from src.ela.ela_features import extract_ela_features

from src.forensic.noise_analysis import analyze_noise
from src.histogram.histogram_analysis import (
    extract_histogram_features,
    generate_histogram_plot
)
from src.forensic.interpreter import interpret_results
from src.forensic.blur_analysis import analyze_blur

from src.forensic.forensic_engine import (
    compute_ela_score,
    compute_histogram_score,
    fuse_scores,
    classify_image
)

from src.forensic.region_detector import (
    detect_suspicious_regions
)

# =========================================
# PAGE CONFIG
# =========================================

st.set_page_config(
    page_title="Digital Image Forensics",
    layout="wide"
)

# =========================================
# TITLE
# =========================================

st.title("Rule-Based Digital Image Forensics")

st.caption(
    "Multi-module forensic analysis using ELA, "
    "copy-move detection, metadata analysis, "
    "noise analysis, and edge consistency analysis."
)

# =========================================
# FILE UPLOAD
# =========================================

uploaded_file = st.file_uploader(
    "Upload an Image",
    type=["jpg", "jpeg", "png"]
)

# =========================================
# PROCESS IMAGE
# =========================================

if uploaded_file is not None:

    os.makedirs("outputs/ela", exist_ok=True)
    os.makedirs("outputs/tamper_maps", exist_ok=True)
    os.makedirs("outputs/reports", exist_ok=True)

    input_path = "temp_input.jpg"

    with open(input_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    # =========================================
    # OUTPUT PATHS
    # =========================================

    ela_output = "outputs/ela/ela_result.jpg"

    tamper_output = (
        "outputs/tamper_maps/tamper_result.jpg"
    )

    copy_move_output = (
        "outputs/tamper_maps/copy_move.jpg"
    )

    # =========================================
    # FORENSIC PIPELINE
    # =========================================

    generate_ela_image(
        input_path,
        ela_output
    )

    region_results = detect_suspicious_regions(
        ela_output,
        tamper_output
    )

    suspicious_regions = region_results[
        "count"
    ]

    ela_features = extract_ela_features(
        ela_output
    )

    hist_features = extract_histogram_features(
        input_path
    )

    # =========================================
    # HISTOGRAM VISUALIZATION
    # =========================================

    os.makedirs(
        "outputs/histograms",
        exist_ok=True
    )

    histogram_output = (
        "outputs/histograms/histogram.png"
    )

    generate_histogram_plot(
        input_path,
        histogram_output
    )

    blur_results = analyze_blur(
        input_path
    )

    noise_results = analyze_noise(
        input_path
    )

    edge_results = analyze_edges(
        input_path
    )

    geometry_results = analyze_geometry(
        input_path
    )

    geometry_score = geometry_results[
        "geometry_score"
    ]

    copy_move_results = detect_copy_move(
        input_path,
        copy_move_output
    )

    exif_results = analyze_exif(
        input_path
    )

    # =========================================
    # SCORES
    # =========================================

    ela_score = compute_ela_score(
        ela_features,
        suspicious_regions
    )

    hist_score = compute_histogram_score(
        hist_features
    )

    blur_score = blur_results["blur_score"]

    noise_score = noise_results["noise_score"]

    edge_score = edge_results["edge_score"]

    copy_move_score = (
        copy_move_results["copy_move_score"]
    )

    metadata_score = (
        exif_results["metadata_score"]
    )

    final_score = fuse_scores(
        ela_score,
        hist_score,
        blur_score,
        noise_score,
        edge_score,
        geometry_score,
        copy_move_score,
        metadata_score,
        suspicious_regions
    )

    classification = classify_image(
        final_score,
        ela_score,
        geometry_score,
        copy_move_score,
        suspicious_regions
    )

    # =========================================
    # RISK BANNER
    # =========================================

    if classification == "Authentic":

        st.success(
            "LOW RISK — "
            "No major tampering indicators detected."
        )

    elif classification == "Suspicious":

        st.warning(
            "MODERATE RISK — "
            "Multiple forensic inconsistencies detected."
        )

    else:

        st.error(
            "HIGH RISK — "
            "Strong tampering evidence detected."
        )

    # =========================================
    # SUMMARY PANEL
    # =========================================

    summary_col1, summary_col2, summary_col3 = (
        st.columns(3)
    )

    summary_col1.metric(
        "Final Forensic Score",
        final_score
    )

    summary_col2.metric(
        "Suspicious Regions",
        suspicious_regions
    )

    summary_col3.metric(
        "Classification",
        classification
    )

    st.divider()

    # =========================================
    # IMAGE DISPLAY
    # =========================================

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Original Image")

        st.image(
            input_path,
            use_container_width=True
        )

    with col2:

        st.subheader(
            "Detected Tampering Regions"
        )

        st.image(
            tamper_output,
            use_container_width=True
        )

    st.divider()
    with st.expander("Histogram Analysis"):

        st.image(
            histogram_output,
            use_container_width=True
        )

        st.write(
            "Grayscale intensity distribution of the uploaded image."
        )

    # =========================================
    # MODULE STATUS
    # =========================================

    st.subheader("Forensic Module Status")

    status_col1, status_col2, status_col3 = (
        st.columns(3)
    )

    status_col1.info(
        f"ELA Regions Detected: "
        f"{suspicious_regions}"
    )

    status_col2.info(
        f"Copy-Move Matches: "
        f"{copy_move_results['match_count']}"
    )

    status_col3.info(
        f"Metadata Flags: "
        f"{len(exif_results['metadata_flags'])}"
    )

    f"Curved Geometry Regions: {geometry_results['curved_contours']}"

    # =========================================
    # INTERPRETATION
    # =========================================

    interpretations = interpret_results(
        ela_score,
        hist_score,
        final_score,
        suspicious_regions
    )

    st.subheader("Forensic Interpretation")

    for item in interpretations:

        st.write(f"- {item}")

    st.divider()

    # =========================================
    # ELA VISUALIZATION
    # =========================================

    with st.expander("ELA Visualization"):

        st.image(
            ela_output,
            use_container_width=True
        )

    # =========================================
    # ADVANCED DETAILS
    # =========================================

    with st.expander(
        "Advanced Forensic Details"
    ):

        st.subheader("ELA Features")
        st.json(ela_features)

        st.subheader("Histogram Features")
        st.json(hist_features)

        st.subheader("Blur Analysis")
        st.json(blur_results)

        st.subheader("Noise Analysis")
        st.json(noise_results)

        st.subheader("Edge Analysis")
        st.json(edge_results)

        st.subheader("Geometry Analysis")
        st.json(geometry_results)

        st.subheader("Copy-Move Analysis")
        st.json(copy_move_results)

        st.subheader("EXIF / Metadata Analysis")
        st.json(exif_results)

    st.divider()

    # =========================================
    # REPORT GENERATION
    # =========================================

    report_path = (
        "outputs/reports/forensic_report.pdf"
    )

    generate_forensic_report(

    report_path,

    input_path,          # original image

    ela_output,          # ELA image

    tamper_output,       # tamper map

    histogram_output,    # histogram

    final_score,

    classification,

    suspicious_regions,

    ela_score,

    hist_score,

    blur_score,

    noise_score,

    edge_score,

    copy_move_results,

    exif_results
    )

    with open(report_path, "rb") as pdf_file:

        st.download_button(
            label="Download Forensic Report",
            data=pdf_file,
            file_name="forensic_report.pdf",
            mime="application/pdf"
        )