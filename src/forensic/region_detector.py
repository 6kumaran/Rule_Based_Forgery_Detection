import cv2
import numpy as np


def detect_suspicious_regions(
    ela_image_path,
    output_path
):

    image = cv2.imread(ela_image_path)

    original = image.copy()

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    # ==================================
    # STRONGER SMOOTHING
    # ==================================

    blurred = cv2.GaussianBlur(
        gray,
        (9, 9),
        0
    )

    # ==================================
    # ADAPTIVE THRESHOLD
    # ==================================

    mean_intensity = np.mean(blurred)

    std_intensity = np.std(blurred)

    adaptive_thresh = int(
        mean_intensity + (2.4 * std_intensity)
    )

    adaptive_thresh = max(
        35,
        min(adaptive_thresh, 120)
    )

    # ==================================
    # LOCAL ADAPTIVE THRESHOLD
    # ==================================

    thresh = cv2.adaptiveThreshold(
        blurred,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        35,
        -5
    )

    # ==================================
    # MORPHOLOGICAL CLEANUP
    # ==================================

    kernel_small = np.ones((3, 3), np.uint8)

    kernel_large = np.ones((7, 7), np.uint8)

    # Remove isolated noise
    cleaned = cv2.morphologyEx(
        thresh,
        cv2.MORPH_OPEN,
        kernel_small,
        iterations=3
    )

    # Merge nearby anomaly clusters
    cleaned = cv2.morphologyEx(
        cleaned,
        cv2.MORPH_CLOSE,
        kernel_large,
        iterations=2
    )

    # Additional dilation
    cleaned = cv2.dilate(
        cleaned,
        kernel_small,
        iterations=1
    )

    # ==================================
    # FIND CONTOURS
    # ==================================

    contours, _ = cv2.findContours(
        cleaned,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    suspicious_count = 0

    total_area = 0

    accepted_areas = []

    image_area = gray.shape[0] * gray.shape[1]

    for contour in contours:

        area = cv2.contourArea(contour)

        # ==================================
        # AREA FILTERING
        # ==================================

        min_area = max(
            40,
            int(image.shape[0] * image.shape[1] * 0.00005)
        )

        if area < min_area:
            continue

        # Ignore massive global regions
        if area > (
            image_area * 0.18
        ):
            continue

        perimeter = cv2.arcLength(
            contour,
            True
        )

        if perimeter == 0:
            continue

        # ==================================
        # SHAPE FILTERING
        # ==================================

        perimeter = cv2.arcLength(
            contour,
            True
        )

        if perimeter == 0:
            continue

        area = cv2.contourArea(
            contour
        )

        solidity = area / perimeter

        # Reject weak noisy contours
        if solidity < 2.0:
            continue

        # ==================================
        # COMPACTNESS FILTER
        # ==================================

        compactness = (
            4 * np.pi * area
        ) / (perimeter * perimeter)

        if compactness < 0.01:
            continue

        x, y, w, h = cv2.boundingRect(
            contour
        )
        aspect_ratio = w / float(h)

        # Reject extreme line-like regions
        if aspect_ratio > 12 or aspect_ratio < 0.08:
            continue


        roi = gray[y:y+h, x:x+w]

        roi_mean = np.mean(roi)

        # Ignore weak anomaly regions
        if roi_mean < (
            mean_intensity * 1.12
        ):
            continue

        aspect_ratio = w / float(h)

        # ==================================
        # SHAPE FILTERING
        # ==================================

        if aspect_ratio > 6:
            continue

        if aspect_ratio < 0.25:
            continue
        
        roi_std = np.std(roi)

        # Reject naturally textured regions
        if roi_std < 34:
            continue


        total_area += area

        accepted_areas.append(area)
        suspicious_count += 1

        # ==================================
        # DRAW DETECTION
        # ==================================

        cv2.rectangle(
            original,
            (x, y),
            (x + w, y + h),
            (0, 0, 255),
            2
        )

    cv2.imwrite(
        output_path,
        original
    )

    average_area = 0

    if len(accepted_areas) > 0:

        average_area = (
            sum(accepted_areas)
            /
            len(accepted_areas)
        )

    return {
        "count": suspicious_count,
        "avg_area": average_area,
        "total_area": total_area
    }