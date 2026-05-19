import cv2
import numpy as np


def analyze_blur(image_path):

    image = cv2.imread(image_path)

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    # =========================
    # LAPLACIAN VARIANCE
    # =========================

    laplacian = cv2.Laplacian(
        gray,
        cv2.CV_64F
    )

    laplacian_variance = laplacian.var()

    # =========================
    # BLUR CLASSIFICATION
    # =========================

    if laplacian_variance < 40:

        blur_level = "High Blur"

        blur_score = 12

    elif laplacian_variance < 80:

        blur_level = "Moderate Blur"

        blur_score = 6

    elif laplacian_variance < 140:

        blur_level = "Slight Blur"

        blur_score = 3

    else:

        blur_level = "Sharp"

        blur_score = 0

    results = {

        "laplacian_variance":
            float(laplacian_variance),

        "blur_level":
            blur_level,

        "blur_score":
            blur_score
    }

    return results