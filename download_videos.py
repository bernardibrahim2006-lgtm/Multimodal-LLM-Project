import csv
import requests
import os
import time

csv_path = "data/instagram_posts.csv"
video_folder = "data/videos"

os.makedirs(video_folder, exist_ok=True)

headers = {
    "User-Agent": "Mozilla/5.0"
}

successful = 0
failed = 0
skipped = 0

with open(csv_path, "r", encoding="utf-8-sig", newline="") as file:

    reader = csv.DictReader(file)

    for i, post in enumerate(reader):

        if i >= 10:
            break

        video_path = os.path.join(
            video_folder,
            f"video_{i+1:02d}.mp4"
        )

        # Skip video_01 because we already downloaded it
        if os.path.exists(video_path):
            print(f"Video {i+1}: Already downloaded")
            skipped += 1
            continue

        video_url = post.get("videoUrl")

        if not video_url:
            print(f"Video {i+1}: No URL found")
            failed += 1
            continue

        try:
            print(f"\nDownloading video {i+1}...")

            response = requests.get(
                video_url,
                headers=headers,
                timeout=120
            )

            if response.status_code == 200 and len(response.content) > 0:

                with open(video_path, "wb") as video_file:
                    video_file.write(response.content)

                    successful += 1
                    print(f"Video {i+1}: Downloaded successfully")

            else:
                failed += 1
                print(f"Video {i+1}: Failed ({response.status_code})")

        except Exception as e:
            failed += 1
            print(f"Video {i+1}: Error - {e}")

            time.sleep(1)

            print("\nDownload completed!")
            print("New downloads:", successful)
            print("Already downloaded:", skipped)
            print("Failed:", failed)
