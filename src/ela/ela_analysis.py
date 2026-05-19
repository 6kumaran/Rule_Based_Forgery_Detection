from PIL import (
    Image,
    ImageChops
)

import numpy as np
import cv2
import os


def generate_ela_image(
    image_path,
    output_path,
    quality=90
):

    original = Image.open(
        image_path
    ).convert("RGB")

    temp_path = "temp_ela.jpg"

    # ==================================
    # RECOMPRESS IMAGE
    # ==================================

    original.save(
        temp_path,
        "JPEG",
        quality=quality
    )

    recompressed = Image.open(
        temp_path
    ).convert("RGB")

    # ==================================
    # COMPUTE ELA DIFFERENCE
    # ==================================

    ela_image = ImageChops.difference(
        original,
        recompressed
    )

    # ==================================
    # CONVERT TO NUMPY
    # ==================================

    ela_array = np.array(
        ela_image
    ).astype(np.float32)

    # ==================================
    # ROBUST NORMALIZATION
    # ==================================

    percentile_98 = np.percentile(
        ela_array,
        98
    )

    if percentile_98 < 2:
        percentile_98 = 2

    ela_array = (
        ela_array / percentile_98
    ) * 180.0

    ela_array = np.clip(
        ela_array,
        0,
        220
    )

    # ==================================
    # LIGHT DENOISING
    # ==================================

    ela_array = cv2.GaussianBlur(
        ela_array,
        (3, 3),
        0
    )

    ela_array = ela_array.astype(
        np.uint8
    )

    # ==================================
    # SAVE USING OPENCV
    # ==================================

    cv2.imwrite(
        output_path,
        cv2.cvtColor(
            ela_array,
            cv2.COLOR_RGB2BGR
        )
    )

    if os.path.exists(temp_path):
        os.remove(temp_path)

    return output_path