import os
import csv
import sys

current_dir = os.path.dirname(
    os.path.abspath(__file__)
)

project_root = os.path.abspath(
    os.path.join(current_dir, "..")
)

sys.path.append(project_root)

from src.ela.ela_analysis import generate_ela_image
from src.ela.ela_features import extract_ela_features

from src.forensic.region_detector import detect_suspicious_regions
from src.forensic.blur_analysis import analyze_blur
from src.forensic.noise_analysis import analyze_noise
from src.forensic.edge_analysis import analyze_edges
from src.forensic.copy_move_detection import detect_copy_move
from src.forensic.exif_analysis import analyze_exif

from src.histogram.histogram_analysis import extract_histogram_features

from src.forensic.forensic_engine import (
    compute_ela_score,
    compute_histogram_score,
    fuse_scores,
    classify_image
)

DATASET_PATH = "test_dataset"

RESULTS_CSV = "benchmark_results.csv"

rows = []


for category in ["authentic", "tampered"]:

    folder = os.path.join(
        DATASET_PATH,
        category
    )

    for filename in os.listdir(folder):

        image_path = os.path.join(
            folder,
            filename
        )

        print(f"Processing: {filename}")

        # =========================
        # TEMP OUTPUTS
        # =========================

        temp_dir = "benchmark_temp"

        os.makedirs(
            temp_dir,
            exist_ok=True
        )

        ela_output = os.path.join(
            temp_dir,
            "temp_ela.jpg"
        )

        tamper_output = os.path.join(
            temp_dir,
            "temp_tamper.jpg"
        )

        copy_move_output = os.path.join(
            temp_dir,
            "temp_copymove.jpg"
        )

        # =========================
        # RUN PIPELINE
        # =========================

        generate_ela_image(
            image_path,
            ela_output
        )

        region_results = detect_suspicious_regions(
            ela_output,
            tamper_output
        )

        suspicious_regions = region_results[
            "count"
        ]

        avg_region_area = region_results[
            "avg_area"
        ]

        total_region_area = region_results[
            "total_area"
        ]

        ela_features = extract_ela_features(
            ela_output
        )

        hist_features = extract_histogram_features(
            image_path
        )

        blur_results = analyze_blur(
            image_path
        )

        noise_results = analyze_noise(
            image_path
        )

        edge_results = analyze_edges(
            image_path
        )

        copy_move_results = detect_copy_move(
            image_path,
            copy_move_output
        )

        exif_results = analyze_exif(
            image_path
        )

        # =========================
        # SCORES
        # =========================

        # =========================
        # SCORES
        # =========================

        ela_score = compute_ela_score(
            ela_features,
            suspicious_regions
        )

        hist_score = compute_histogram_score(
            hist_features
        )

        geometry_score = 0

        copy_move_score = copy_move_results[
            "copy_move_score"
        ]

        metadata_score = exif_results[
            "metadata_score"
        ]

        final_score = fuse_scores(
            ela_score,
            hist_score,

            blur_results["blur_score"],

            noise_results["noise_score"],

            edge_results["edge_score"],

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

        # =========================
        # SAVE RESULT
        # =========================

        rows.append({

            "filename":
                filename,

            "ground_truth":
                category,

            "classification":
                classification,

            "final_score":
                final_score,

            "ela_score":
                ela_score,

            "copy_move_score":
                copy_move_score,

            "metadata_score":
                exif_results[
                    "metadata_score"
                ],

            "suspicious_regions":
                suspicious_regions,

            "avg_region_area":
                avg_region_area,

            "total_region_area":
                total_region_area
        })


# =========================
# EXPORT CSV
# =========================

with open(
    RESULTS_CSV,
    "w",
    newline=""
) as csvfile:

    fieldnames = rows[0].keys()

    writer = csv.DictWriter(
        csvfile,
        fieldnames=fieldnames
    )

    writer.writeheader()

    writer.writerows(rows)

print(
    f"Benchmark completed -> {RESULTS_CSV}"
)