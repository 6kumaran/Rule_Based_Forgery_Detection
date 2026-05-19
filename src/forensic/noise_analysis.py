import cv2
import numpy as np


def analyze_noise(image_path):

    image = cv2.imread(image_path)

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    # =========================
    # MEDIAN FILTER
    # =========================

    denoised = cv2.medianBlur(
        gray,
        3
    )

    # =========================
    # NOISE RESIDUAL
    # =========================

    noise_residual = cv2.absdiff(
        gray,
        denoised
    )

    # =========================
    # NOISE ESTIMATION
    # =========================

    noise_mean = np.mean(
        noise_residual
    )

    noise_std = np.std(
        noise_residual
    )

    noise_energy = np.mean(
        noise_residual.astype(np.float32) ** 2
    )

    # =========================
    # NOISE CLASSIFICATION
    # =========================

    if noise_std > 24:

        noise_level = "High Noise"

        noise_score = 10

    elif noise_std > 16:

        noise_level = "Moderate Noise"

        noise_score = 5

    elif noise_std > 9:

        noise_level = "Low Noise"

        noise_score = 2

    else:

        noise_level = "Minimal Noise"

        noise_score = 0

    return {

        "noise_mean":
            float(noise_mean),

        "noise_std":
            float(noise_std),

        "noise_energy":
            float(noise_energy),

        "noise_level":
            noise_level,

        "noise_score":
            noise_score
    }