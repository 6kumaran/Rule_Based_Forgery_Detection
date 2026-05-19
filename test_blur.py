from src.forensic.blur_analysis import analyze_blur

image_path = "test_dataset/tampered/image_2.jpg"

results = analyze_blur(image_path)

print("\n===== BLUR ANALYSIS =====\n")

for key, value in results.items():

    print(f"{key}: {value}")