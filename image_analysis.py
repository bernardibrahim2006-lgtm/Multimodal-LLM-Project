import os
import json
import pandas as pd
from llm_client import LLMClient

image_folder = "data/images"
output_folder = "data/processed"
output_path = os.path.join(output_folder, "image_analysis_results.csv")

os.makedirs(output_folder, exist_ok=True)

llm = LLMClient()
results = []

image_files = [
    file for file in os.listdir(image_folder)
    if file.lower().endswith((".jpg", ".jpeg", ".png"))
]

image_files.sort()

print("Total images found:", len(image_files))

for image_file in image_files:

    image_path = os.path.join(image_folder, image_file)

    try:
        print(f"\nAnalyzing {image_file}...")

        result = llm.analyze_image(image_path)

        if not isinstance(result, dict):
            raise ValueError(
                f"Invalid image analysis result: {type(result)}"
            )

        objects = result.get("objects")

        if not isinstance(objects, list):
            raise ValueError("Objects must be a list.")

        results.append({
            "image": image_file,
            "objects": json.dumps(objects, ensure_ascii=False),
            "object_count": len(objects),
            "status": "Success",
            "error": ""
        })

        print("Analysis successful!")
        print("Objects found:", len(objects))

    except Exception as e:

        results.append({
            "image": image_file,
            "objects": "[]",
            "object_count": 0,
            "status": "ERROR",
            "error": str(e)
        })

        print("Error:", e)


# SAVE RESULTS AFTER ALL IMAGES

df = pd.DataFrame(results)

df.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

successful = (df["status"] == "Success").sum()
failed = (df["status"] == "ERROR").sum()

print("\nImage analysis completed!")
print("Successful:", successful)
print("Failed:", failed)
print("Results saved to:", output_path)
