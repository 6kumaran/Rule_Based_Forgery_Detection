from src.forensic.noise_analysis import analyze_noise

image_path = "test_dataset/tampered/image_4.jpg"

results = analyze_noise(image_path)

print("\n===== NOISE ANALYSIS =====\n")

for key, value in results.items():

    print(f"{key}: {value}")