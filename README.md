# Multimodal LLM Project

## Overview
This project uses Google's Gemini multimodal LLM to analyze Instagram data collected using Apify.

## Main Tasks
1. Text Analysis: Sentiment classification and Named Entity Recognition (NER).
2. Image Analysis: Object identification and attribute extraction.
3. Audio Analysis: Speech transcription.

## Technologies
- Python
- Google Gemini API
- Apify
- Pandas
- Pillow
- MoviePy

## Project Structure
- llm_client.py: Gemini API integration.
- main.py: Project summary and validation.
- image_analysis.py: Image processing.
- audio_analysis.py: Audio transcription.
- extract_audio.py: Audio extraction.
- download_videos.py: Video downloading.
- evaluate_text.py: Text evaluation.
- requirements.txt: Python dependencies.

## Results
- Text: 473 successful records.
- Images: 9 successful images.
- Audio: 9 successful transcriptions.
- Total successful results: 491.
- Processing success rate: 95.71%.
- Validation success rate: 100% among successful results.

## Installation
Install dependencies:

pip install -r requirements.txt

Set GEMINI_API_KEY as an environment variable before running the project.

## Execution
Run:

python main.py
