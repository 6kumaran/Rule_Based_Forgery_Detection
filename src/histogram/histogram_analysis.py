import cv2
import numpy as np
import matplotlib.pyplot as plt

from skimage.measure import shannon_entropy


def extract_histogram_features(image_path):

    image = cv2.imread(image_path)

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    # Histogram
    hist = cv2.calcHist(
        [gray],
        [0],
        None,
        [256],
        [0, 256]
    )

    hist = hist.flatten()

    # Normalize histogram
    hist_norm = hist / hist.sum()

    # Entropy
    entropy = shannon_entropy(gray)

    # Contrast
    contrast = gray.std()

    # Histogram smoothness
    hist_diff = np.diff(hist_norm)

    smoothness = np.mean(
        np.abs(hist_diff)
    )

    # Peak count
    peaks = np.sum(
        hist_norm > (
            hist_norm.mean() * 3
        )
    )

    features = {

        "entropy":
            float(entropy),

        "contrast":
            float(contrast),

        "smoothness":
            float(smoothness),

        "peak_count":
            int(peaks)
    }

    return features


# =========================================
# HISTOGRAM VISUALIZATION
# =========================================

def generate_histogram_plot(
    image_path,
    output_path
):

    image = cv2.imread(image_path)

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    histogram = cv2.calcHist(
        [gray],
        [0],
        None,
        [256],
        [0, 256]
    )

    plt.figure(figsize=(8, 4))

    plt.plot(histogram)

    plt.xlim([0, 256])

    plt.xlabel("Pixel Intensity")

    plt.ylabel("Frequency")

    plt.title("Grayscale Histogram")

    plt.grid(True)

    plt.tight_layout()

    plt.savefig(output_path)

    plt.close()