import cv2
import numpy as np


def detect_copy_move(image_path, output_path):

    image = cv2.imread(image_path)

    original = image.copy()

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    # =========================
    # ORB FEATURE EXTRACTION
    # =========================

    orb = cv2.ORB_create(
        nfeatures=3000
    )

    keypoints, descriptors = orb.detectAndCompute(
        gray,
        None
    )

    if descriptors is None:

        cv2.imwrite(output_path, original)

        return {
            "copy_move_score": 0,
            "match_count": 0
        }

    # =========================
    # FEATURE MATCHING
    # =========================

    bf = cv2.BFMatcher(
        cv2.NORM_HAMMING,
        crossCheck=True
    )

    matches = bf.match(
        descriptors,
        descriptors
    )

    suspicious_matches = []

    for match in matches:

        # Ignore self matches
        if match.queryIdx == match.trainIdx:
            continue

        pt1 = keypoints[
            match.queryIdx
        ].pt

        pt2 = keypoints[
            match.trainIdx
        ].pt

        distance = np.linalg.norm(
            np.array(pt1) - np.array(pt2)
        )

        # Ignore nearby matches
        if distance < 25:
            continue

        # Strong similarity
        if match.distance < 28:

            suspicious_matches.append(
                (pt1, pt2)
            )

    # =========================
    # DRAW MATCHES
    # =========================

    for pt1, pt2 in suspicious_matches:

        p1 = tuple(map(int, pt1))

        p2 = tuple(map(int, pt2))

        cv2.line(
            original,
            p1,
            p2,
            (0, 0, 255),
            2
        )

        cv2.circle(
            original,
            p1,
            4,
            (255, 0, 0),
            -1
        )

        cv2.circle(
            original,
            p2,
            4,
            (255, 0, 0),
            -1
        )

    cv2.imwrite(
        output_path,
        original
    )

    # =========================
    # COPY-MOVE SCORE
    # =========================

    match_count = len(
        suspicious_matches
    )

    if match_count > 120:

        copy_move_score = 30

    elif match_count > 60:

        copy_move_score = 20

    elif match_count > 25:

        copy_move_score = 10

    else:

        copy_move_score = 0

    return {

        "copy_move_score":
            copy_move_score,

        "match_count":
            match_count
    }