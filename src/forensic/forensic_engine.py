from src.forensic.blur_analysis import analyze_blur
from src.forensic.noise_analysis import analyze_noise
def compute_ela_score(
    features,
    suspicious_regions=0
):

    score = 0

    # =========================
    # MEAN INTENSITY
    # =========================

    score += min(
        features["mean_intensity"] * 0.32,
        10
    )

    # =========================
    # STANDARD DEVIATION
    # =========================

    score += min(
        features["std_intensity"] * 0.26,
        10
    )

    # =========================
    # BRIGHT PIXEL RATIO
    # =========================

    score += min(
        features["bright_ratio"] * 120,
        10
    )

    # =========================
    # SUSPICIOUS PIXEL RATIO
    # =========================

    score += min(
        features["suspicious_ratio"] * 60,
        12
    )

    # =========================
    # LOCAL VARIANCE
    # =========================

    score += min(
        features["local_variance"] * 0.5,
        10
    )

    # =========================
    # EDGE DENSITY
    # =========================

    edge_density = features["edge_density"]

    # Moderate edges suspicious
    if 0.01 < edge_density < 0.08:
        score += edge_density * 20

    elif edge_density > 0.20:
        score -= 12

    # =========================
    # CLUSTER DENSITY
    # =========================

    cluster_density = features["cluster_density"]

    # Moderate clustering suspicious
    if 0.05 < cluster_density < 0.25:

        score += cluster_density * 18

    # Massive spread likely natural
    elif cluster_density >= 0.65:

        score -= 8

    # =========================
    # CONCENTRATION RATIO
    # =========================

    concentration = features["concentration_ratio"]

    # Localized anomaly concentration
    if 0.20 < concentration < 0.75:

        score += concentration * 10

    # Global anomaly spread
    elif concentration >= 0.85:

        score -= 18

    # =========================
    # SUSPICIOUS REGIONS
    # =========================

    if 2 <= suspicious_regions <= 12:

        score += suspicious_regions * 1.8

    elif 13 <= suspicious_regions <= 30:

        score += suspicious_regions * 1.2

    elif suspicious_regions > 45:

        score -= 8

    return round(
        max(0, min(score, 100)),
        2
    )


def compute_histogram_score(features):

    score = 0

    # =========================
    # ENTROPY
    # =========================

    if features["entropy"] < 5:
        score += 20

    elif features["entropy"] < 6:
        score += 10

    # =========================
    # CONTRAST
    # =========================

    if features["contrast"] > 90:
        score += 15

    elif features["contrast"] > 75:
        score += 8

    # =========================
    # SMOOTHNESS
    # =========================

    if features["smoothness"] > 0.004:
        score += 15

    elif features["smoothness"] > 0.002:
        score += 8

    # =========================
    # PEAK COUNT
    # =========================

    if features["peak_count"] > 45:
        score += 15

    elif features["peak_count"] > 25:
        score += 8

    return min(score, 100)


def fuse_scores(
    ela_score,
    hist_score,
    blur_score,
    noise_score,
    edge_score,
    geometry_score,
    copy_move_score,
    metadata_score,
    suspicious_regions
):

    effective_regions = min(
        suspicious_regions,
        25
    )
    # ==================================
    # ELA CONFIDENCE SUPPRESSION
    # ==================================

    adjusted_ela = ela_score

    # High ELA but weak corroboration
    if (
        effective_regions < 5
        and geometry_score < 10
        and copy_move_score < 10
    ):

        adjusted_ela *= 0.60

    # Reflection / foliage suppression

    elif (
        5 <= effective_regions <= 12
        and geometry_score < 8
        and copy_move_score == 0
    ):

        adjusted_ela *= 0.82


    # Massive distributed texture

    elif (
        effective_regions > 25
        and geometry_score < 8
        and copy_move_score == 0
    ):

        adjusted_ela *= 0.80
    # Preserve geometric tampering

    if (
        geometry_score > 15
        and effective_regions > 20
    ):

        adjusted_ela *= 1.10
    final_score = (
        (adjusted_ela * 0.36)
        +
        (hist_score * 0.08)
        +
        (blur_score * 0.10)
        +
        (noise_score * 0.08)
        +
        (edge_score * 0.12)
        +
        (geometry_score * 0.18)
        +
        (copy_move_score * 0.20)
        +
        (metadata_score * 0.08)
    )

    return round(
        min(final_score, 100),
        2
    )


def classify_image(
    final_score,
    ela_score,
    geometry_score,
    copy_move_score,
    suspicious_regions
):
    effective_regions = min(
        suspicious_regions,
        40
    )

    support_count = 0

    if ela_score > 22:
        support_count += 1

    if geometry_score > 12:
        support_count += 1

    if copy_move_score > 10:
        support_count += 1

    if effective_regions >= 8:
        support_count += 1

    # Strong localization override
    if effective_regions >= 12:

        if geometry_score > 6:
            return "Forged"

        return "Suspicious"

    # Large anomaly spread
    if effective_regions >= 25:
        return "Forged"

    # Normal scoring

    if final_score >= 35:
        return "Forged"

    elif final_score >= 20:

        if support_count >= 2:
            return "Suspicious"

        return "Authentic"

    return "Authentic"