import cv2
import numpy as np


def extract_ela_features(ela_image_path):
    print("DEBUG 0")
    ela = cv2.imread(ela_image_path)

    gray = cv2.cvtColor(
        ela,
        cv2.COLOR_BGR2GRAY
    )
    print("DEBUG 1")
    # ==================================
    # RESIZE FOR PERFORMANCE
    # ==================================

    height, width = gray.shape

    max_dimension = 1200

    if max(height, width) > max_dimension:

        scale = max_dimension / max(height, width)

        new_width = int(width * scale)

        new_height = int(height * scale)

        gray = cv2.resize(
            gray,
            (new_width, new_height)
        )
    print("DEBUG 2")

    # =========================
    # BASIC STATISTICS
    # =========================

    mean_intensity = np.mean(gray)

    std_intensity = np.std(gray)
    print("DEBUG 3")

    # =========================
    # ADAPTIVE THRESHOLDS
    # =========================

    high_thresh = min(
        200,
        mean_intensity + (2 * std_intensity)
    )

    medium_thresh = min(
        160,
        mean_intensity + std_intensity
    )

    # =========================
    # BRIGHT ANOMALY RATIOS
    # =========================

    bright_pixels = np.sum(
        gray > high_thresh
    )

    suspicious_pixels = np.sum(
        gray > medium_thresh
    )

    total_pixels = gray.size

    bright_ratio = (
        bright_pixels / total_pixels
    )

    suspicious_ratio = (
        suspicious_pixels / total_pixels
    )

    # =========================
    # LOCAL VARIANCE ANALYSIS
    # =========================

    blurred = cv2.GaussianBlur(
        gray,
        (9, 9),
        0
    )
    print("DEBUG 4")
    local_variance = np.mean(
        cv2.absdiff(gray, blurred)
    )

    # =========================
    # EDGE INCONSISTENCY
    # =========================

    edges = cv2.Canny(
        gray,
        100,
        200
    )

    edge_density = (
        np.sum(edges > 0)
        / total_pixels
    )
    print("DEBUG 5")
    # =========================
    # ANOMALY CLUSTER ANALYSIS
    # =========================

    _, binary = cv2.threshold(
        gray,
        medium_thresh,
        255,
        cv2.THRESH_BINARY
    )
    print("DEBUG 6")

    kernel = np.ones((5, 5), np.uint8)

    clustered = cv2.morphologyEx(
        binary,
        cv2.MORPH_CLOSE,
        kernel
    )
    print("DEBUG 7")

    cluster_pixels = float(
        np.sum(clustered > 0)
    )

    cluster_density = (
        cluster_pixels / total_pixels
    )

    # ==================================
# SPATIAL CONCENTRATION ANALYSIS
# ==================================

    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(
        clustered,
        connectivity=8
    )
    print("DEBUG 8")

    largest_component = 0

    # Skip background label 0
    for i in range(1, num_labels):

        area = stats[i, cv2.CC_STAT_AREA]

        if area > largest_component:
            largest_component = area

    # Concentration ratio
    if cluster_pixels > 0:

        concentration_ratio = (
            largest_component
            / cluster_pixels
        )

        concentration_ratio = min(
            concentration_ratio,
            1.0
        )

    else:

        concentration_ratio = 0

    features = {
        "concentration_ratio":
            float(concentration_ratio),
        "mean_intensity":
            float(mean_intensity),

        "std_intensity":
            float(std_intensity),

        "bright_ratio":
            float(bright_ratio),

        "suspicious_ratio":
            float(suspicious_ratio),

        "local_variance":
            float(local_variance),

        "edge_density":
            float(edge_density),

        "cluster_density":
            float(cluster_density)
        
    }
    print("DEBUG 9")

    return features