def interpret_results(
    ela_score,
    hist_score,
    final_score,
    suspicious_regions
):

    interpretations = []

    # ELA interpretation
    if ela_score > 40:
        interpretations.append(
            "Strong compression inconsistencies detected."
        )

    elif ela_score > 15:
        interpretations.append(
            "Moderate ELA anomalies detected."
        )

    else:
        interpretations.append(
            "Minimal ELA inconsistencies observed."
        )

    # Histogram interpretation
    if hist_score > 40:
        interpretations.append(
            "Histogram irregularities appear significant."
        )

    elif hist_score > 15:
        interpretations.append(
            "Minor histogram inconsistencies detected."
        )

    else:
        interpretations.append(
            "Histogram distribution appears natural."
        )

    # Region interpretation
    if suspicious_regions > 5:
        interpretations.append(
            "Multiple suspicious regions identified."
        )

    elif suspicious_regions > 0:
        interpretations.append(
            "Localized suspicious regions detected."
        )

    else:
        interpretations.append(
            "No major suspicious regions identified."
        )

    # Final interpretation
    if final_score > 60:
        interpretations.append(
            "Image exhibits strong signs of possible tampering."
        )

    elif final_score > 30:
        interpretations.append(
            "Image shows moderate forensic inconsistencies."
        )

    else:
        interpretations.append(
            "Image appears forensically consistent."
        )

    return interpretations