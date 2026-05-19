import cv2
import numpy as np


def analyze_geometry(image_path):

    image = cv2.imread(image_path)

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    # ==================================
    # EDGE DETECTION
    # ==================================

    edges = cv2.Canny(
        gray,
        100,
        200
    )

    # ==================================
    # HOUGH LINE DETECTION
    # ==================================

    lines = cv2.HoughLinesP(
        edges,
        1,
        np.pi / 180,
        threshold=100,
        minLineLength=80,
        maxLineGap=15
    )

    # ==================================
    # CONTOUR DETECTION
    # ==================================

    contours, _ = cv2.findContours(
        edges,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_NONE
    )

    curved_contours = 0

    total_contours = 0

    for contour in contours:

        area = cv2.contourArea(contour)

        if area < 100:
            continue

        total_contours += 1

        perimeter = cv2.arcLength(
            contour,
            True
        )

        approx = cv2.approxPolyDP(
            contour,
            0.02 * perimeter,
            True
        )

        # ==================================
        # CURVATURE ESTIMATION
        # ==================================

        complexity_ratio = (
            len(contour) /
            max(len(approx), 1)
        )

        # High curvature / deformation
        if complexity_ratio > 3.5:

            curved_contours += 1

    # ==================================
    # GEOMETRY SCORE
    # ==================================

    if total_contours == 0:

        geometry_score = 0

    else:

        curve_ratio = (
            curved_contours /
            total_contours
        )

        geometry_score = min(
            curve_ratio * 100,
            40
        )
    return {

        "geometry_score":
            round(geometry_score, 2),

        "curved_contours":
            curved_contours,

        "total_contours":
            total_contours
    }