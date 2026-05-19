from src.ela.ela_analysis import generate_ela_image
from src.ela.ela_features import extract_ela_features
from src.histogram.histogram_analysis import extract_histogram_features
from src.forensic.region_detector import detect_suspicious_regions

from src.forensic.forensic_engine import (
    compute_ela_score,
    compute_histogram_score,
    fuse_scores,
    classify_image
)

image_path = "sample3.jpg"

ela_output = "outputs/ela/ela_result.jpg"

# Generate ELA
generate_ela_image(image_path, ela_output)

tamper_output = "outputs/tamper_maps/tamper_result.jpg"

suspicious_regions = detect_suspicious_regions(
    ela_output,
    tamper_output
)

# Extract Features
ela_features = extract_ela_features(ela_output)

hist_features = extract_histogram_features(image_path)

# Compute Scores
ela_score = compute_ela_score(ela_features)

hist_score = compute_histogram_score(hist_features)

final_score = fuse_scores(ela_score, hist_score)

classification = classify_image(final_score)

# Display Results
print("\n========== FORENSIC REPORT ==========\n")

print("ELA FEATURES:\n")
for key, value in ela_features.items():
    print(f"{key}: {value}")

print("\nHISTOGRAM FEATURES:\n")
for key, value in hist_features.items():
    print(f"{key}: {value}")

print("\nSCORES:\n")
print(f"ELA Score: {ela_score}")
print(f"Histogram Score: {hist_score}")
print(f"Final Forensic Score: {final_score}")
print(f"Suspicious Regions Detected: {suspicious_regions}")

print(f"\nCLASSIFICATION: {classification}")