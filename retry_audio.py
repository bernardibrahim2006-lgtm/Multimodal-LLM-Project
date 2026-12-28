import os
import pandas as pd
from llm_client import LLMClient

audio_path = "data/audio/video_06.mp3"
csv_path = "data/processed/audio_analysis_results.csv"

llm = LLMClient()

try:
    print("Retrying video_06.mp3...")

    transcription = llm.transcribe_audio(audio_path)

    df = pd.read_csv(csv_path)

    df.loc[df["audio"] == "video_06.mp3", "transcription"] = transcription
    df.loc[df["audio"] == "video_06.mp3", "status"] = "Success"

    df.to_csv(csv_path, index=False, encoding="utf-8-sig")

    print("Transcription successful!")
    print("CSV updated successfully!")

except Exception as e:
    print("Retry failed:", e)
