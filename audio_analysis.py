import os
import pandas as pd
from llm_client import LLMClient

audio_folder = "data/audio"
output_folder = "data/processed"
output_path = os.path.join(output_folder, "audio_analysis_results.csv")

os.makedirs(output_folder, exist_ok=True)

llm = LLMClient()

audio_files = sorted([
    file for file in os.listdir(audio_folder)
    if file.lower().endswith(".mp3")
    and file.lower() != "audio_01.mp3"
])

print("Total unique audio files found:", len(audio_files))

results = []

for audio_file in audio_files:
    audio_path = os.path.join(audio_folder, audio_file)

    try:
        print(f"\nTranscribing {audio_file}...")
        transcription = llm.transcribe_audio(audio_path)

        row = {
            "audio": audio_file,
            "transcription": transcription,
            "status": "Success"
        }

        print("Transcription successful!")

    except Exception as e:
        row = {
            "audio": audio_file,
            "transcription": "",
            "status": "ERROR"
        }

        print("Error:", e)

    results.append(row)

    df = pd.DataFrame(results)
    df.to_csv(output_path, index=False, encoding="utf-8-sig")

    print("Progress saved!")

df = pd.DataFrame(results)

successful = (df["status"] == "Success").sum()
failed = (df["status"] == "ERROR").sum()

print("\nAudio analysis completed!")
print("Successful:", successful)
print("Failed:", failed)
print("Results saved to:", output_path)
