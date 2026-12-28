import pandas as pd
import os
import json

results_folder = "data/processed"

print("Loading project results...")

text_df = pd.read_csv(os.path.join(results_folder, "text_analysis_results.csv"))
text_input_df = pd.read_csv(os.path.join(results_folder, "cleaned_text_data.csv"))
image_df = pd.read_csv(os.path.join(results_folder, "image_analysis_results.csv"))
audio_df = pd.read_csv(os.path.join(results_folder, "audio_analysis_results.csv"))

# ==================================
# PROJECT RESULTS
# ==================================

text_success = len(text_df)
text_total = len(text_input_df)
text_failed = text_total - text_success

image_success = (image_df["status"] == "Success").sum()
image_failed = len(image_df) - image_success

audio_success = (audio_df["status"] == "Success").sum()
audio_failed = len(audio_df) - audio_success

total_success = text_success + image_success + audio_success
total_failed = text_failed + image_failed + audio_failed
total_items = total_success + total_failed

print("\n================================")
print("          PROJECT RESULTS")
print("================================")

print("\nTEXT ANALYSIS")
print("Original entries:", text_total)
print("Successfully analyzed:", text_success)
print("Failed or excluded:", text_failed)

print("\nIMAGE ANALYSIS")
print("Total images:", len(image_df))
print("Successful:", image_success)
print("Failed:", image_failed)

print("\nAUDIO ANALYSIS")
print("Total audio files:", len(audio_df))
print("Successful:", audio_success)
print("Failed:", audio_failed)

print("\n================================")
print("          FINAL SUMMARY")
print("================================")

print("Total successful results:", total_success)
print("Total failed or excluded:", total_failed)

if total_items > 0:
    print(f"Processing success rate: {total_success / total_items * 100:.2f}%")

# ==================================
# TEXT JSON VALIDATION
# ==================================

print("\n================================")
print("       TEXT JSON VALIDATION")
print("================================")

text_valid = 0
text_invalid = 0

allowed_sentiments = ["Positive", "Negative", "Neutral"]
allowed_entities = ["PERSON", "LOCATION", "ORGANIZATION"]

for index, row in text_df.iterrows():
    try:
        if row["sentiment"] not in allowed_sentiments:
            raise ValueError("Invalid sentiment")

        entities = json.loads(row["entities"])

        if not isinstance(entities, list):
            raise ValueError("Entities must be a list")

        for entity in entities:
            if not isinstance(entity, dict):
                raise ValueError("Invalid entity structure")
            if not isinstance(entity.get("text"), str) or not entity["text"].strip():
                raise ValueError("Invalid entity text")
            if entity.get("type") not in allowed_entities:
                raise ValueError("Invalid entity type")

        text_valid += 1

    except Exception as e:
        text_invalid += 1
        print(f"Text error in row {index}: {e}")

print("Total text records:", len(text_df))
print("Valid text records:", text_valid)
print("Invalid text records:", text_invalid)

# ==================================
# IMAGE JSON VALIDATION
# ==================================

print("\n================================")
print("      IMAGE JSON VALIDATION")
print("================================")

image_valid = 0
image_invalid = 0

allowed_classes = ["Person", "Food", "Plate"]

for index, row in image_df.iterrows():
    try:
        if row["status"] != "Success":
            raise ValueError("Image analysis was not successful")

        objects = json.loads(row["objects"])

        if not isinstance(objects, list):
            raise ValueError("Objects must be a list")
        if len(objects) != 3:
            raise ValueError("Each image must contain exactly three classes.")

        for obj in objects:
            if not isinstance(obj, dict):
                raise ValueError("Invalid object structure")
            if obj.get("class") not in allowed_classes:
                raise ValueError("Invalid object class")

            attributes = obj.get("attributes", obj)

            for field in ["color", "size", "position"]:
                if not isinstance(attributes.get(field), str):
                    raise ValueError(f"Invalid attribute: {field}")

        image_valid += 1

    except Exception as e:
        image_invalid += 1
        print(f"Image error in row {index}: {e}")

print("Total image records:", len(image_df))
print("Valid image records:", image_valid)
print("Invalid image records:", image_invalid)

# ==================================
# AUDIO RESULTS VALIDATION
# ==================================

print("\n================================")
print("      AUDIO RESULTS VALIDATION")
print("================================")

audio_valid = 0
audio_invalid = 0

for index, row in audio_df.iterrows():
    try:
        if row["status"] != "Success":
            raise ValueError("Audio processing was not successful")

        transcription = row["transcription"]

        if not isinstance(transcription, str) or not transcription.strip():
            raise ValueError("Empty transcription")

        audio_valid += 1

    except Exception as e:
        audio_invalid += 1
        print(f"Audio error in row {index}: {e}")

print("Total audio records:", len(audio_df))
print("Valid transcriptions:", audio_valid)
print("Invalid transcriptions:", audio_invalid)

# ==================================
# FINAL VALIDATION SUMMARY
# ==================================

total_valid = text_valid + image_valid + audio_valid
total_invalid = text_invalid + image_invalid + audio_invalid

print("\n================================")
print("       VALIDATION SUMMARY")
print("================================")

print("Valid text records:", text_valid)
print("Valid image records:", image_valid)
print("Valid audio records:", audio_valid)

print("\nTotal valid records:", total_valid)
print("Total invalid records:", total_invalid)

if total_valid + total_invalid > 0:
    validation_rate = total_valid / (total_valid + total_invalid) * 100
    print(f"Validation success rate: {validation_rate:.2f}%")

print("\n================================")
print("        PROJECT CHECK FINISHED")
print("================================")
