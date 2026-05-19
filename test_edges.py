from src.forensic.edge_analysis import analyze_edges

image_path = "test_dataset/tampered/image_2.jpg"

results = analyze_edges(image_path)

print("\n===== EDGE ANALYSIS =====\n")

for key, value in results.items():

    print(f"{key}: {value}")