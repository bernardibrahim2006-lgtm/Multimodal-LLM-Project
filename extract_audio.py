import os
from moviepy import VideoFileClip

video_folder = "data/videos"
audio_folder = "data/audio"

os.makedirs(audio_folder, exist_ok=True)

video_files = [
    file for file in os.listdir(video_folder)
    if file.lower().endswith(".mp4")
]

video_files.sort()

print("Total videos found:", len(video_files))

successful = 0
failed = 0

for video_file in video_files:

    video_path = os.path.join(video_folder, video_file)

    audio_name = os.path.splitext(video_file)[0] + ".mp3"
    audio_path = os.path.join(audio_folder, audio_name)

    try:
        print(f"\nExtracting audio from {video_file}...")

        video = VideoFileClip(video_path)

        if video.audio is None:
            print("No audio track found!")
            failed += 1

        else:
            video.audio.write_audiofile(
                audio_path,
                codec="mp3",
                logger=None
            )

            print("Audio extracted successfully!")
            successful += 1

            video.close()

    except Exception as e:
        print("Error:", e)
        failed += 1

        print("\nAudio extraction completed!")
        print("Successful:", successful)
        print("Failed:", failed)
