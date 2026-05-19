import cv2
import numpy as np


def analyze_edges(image_path):

    image = cv2.imread(image_path)

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    # =========================
    # EDGE DETECTION
    # =========================

    edges = cv2.Canny(
        gray,
        100,
        200
    )

    # =========================
    # EDGE DENSITY
    # =========================

    edge_pixels = np.sum(edges > 0)

    total_pixels = gray.size

    edge_density = (
        edge_pixels / total_pixels
    )

    # =========================
    # LINE DETECTION
    # =========================

    lines = cv2.HoughLinesP(
        edges,
        1,
        np.pi / 180,
        threshold=100,
        minLineLength=50,
        maxLineGap=10
    )

    line_count = 0

    if lines is not None:

        line_count = len(lines)

    # =========================
    # CONTOUR ANALYSIS
    # =========================

    contours, _ = cv2.findContours(
        edges,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    contour_count = len(contours)

    # =========================
    # EDGE IRREGULARITY
    # =========================

    irregularity_score = 0

    if contour_count > 0:

        perimeter_sum = 0

        area_sum = 0

        valid_contours = 0

        for contour in contours:

            area = cv2.contourArea(contour)

            # Ignore tiny noisy contours
            if area < 20:
                continue

            perimeter_sum += cv2.arcLength(
                contour,
                True
            )

            area_sum += area

            valid_contours += 1

        if area_sum > 0 and valid_contours > 0:

            irregularity_score = (
                perimeter_sum / area_sum
            )

            # Normalize using edge density
            irregularity_score *= (
                edge_density * 100
            )

    # =========================
    # GEOMETRIC DISTORTION SCORE
    # =========================

    edge_score = 0

    # Strong irregular contours
    if (
        irregularity_score > 45
        and contour_count < 220
    ):
        edge_score += 15

    elif (
        irregularity_score > 28
        and contour_count < 160
    ):
        edge_score += 8

    # Distortion usually has:
    # low edge density BUT medium/high contour chaos

    if (
        edge_density < 0.002
        and
        180 < contour_count < 350
    ):
        edge_score += 6

    # Extremely low line structure
    # combined with high irregularity

    if (
        line_count < 30
        and irregularity_score > 25
    ):

        edge_score += 10
    
    # Extra liquify-style distortion boost

    if (
        edge_density < 0.003
        and contour_count > 200
        and irregularity_score > 18
    ):

        edge_score += 10

    edge_results = {

        "edge_density":
            float(edge_density),

        "line_count":
            int(line_count),

        "contour_count":
            int(contour_count),

        "irregularity_score":
            float(irregularity_score),

        "edge_score":
            int(edge_score)

    }

    return edge_results