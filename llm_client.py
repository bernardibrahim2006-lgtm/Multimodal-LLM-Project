import os
import json
import time
import re

from google import genai
from PIL import Image


class LLMClient:

    def __init__(self):

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("GEMINI_API_KEY is not set.")

        self.client = genai.Client(api_key=api_key)
        self.model = "gemini-3.5-flash-lite"

        # ==================================
        # API REQUEST WITH RETRIES
        # ==================================

    
    def generate_with_retries(self, contents, config=None):

        for attempt in range(3):

            try:
                return self.client.models.generate_content(
                    model=self.model,
                    contents=contents,
                    config=config
                )

            except Exception as e:

                error_message = str(e)

                if attempt == 2:
                    raise

                if "429" in error_message:

                    match = re.search(
                        r"retry in ([0-9.]+)s",
                        error_message,
                        re.IGNORECASE
                    )

                    wait_time = (
                        float(match.group(1)) + 2
                        if match else 65
                    )

                elif "503" in error_message:
                    wait_time = 10 * (attempt + 1)

                else:
                    wait_time = 5 * (attempt + 1)

                print(f"Request failed: {error_message}")
                print(f"Retrying in {wait_time:.0f} seconds...")

                time.sleep(wait_time)

    def analyze_text(self, text):

        prompt = f"""
        Analyze the following Instagram text.

        SENTIMENT ANALYSIS:

            Classify the sentiment as exactly one of:
                - Positive
                - Negative
                - Neutral

                NAMED ENTITY RECOGNITION:

                    Identify:
                        - PERSON
                        - LOCATION
                        - ORGANIZATION

                        If no entities are found, return an empty list.

                        Return only JSON using this structure:

                            {{
                                "sentiment": "Positive",
                                "entities": [
                                    {{
                                        "text": "Beirut",
                                        "type": "LOCATION"
                                    }}
                                ]
                            }}

                            Text: {text}
                            """

        response = self.generate_with_retries(
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "temperature": 0
            }
        )

        if not response.text:
            raise ValueError("Gemini returned an empty text response.")

        result = json.loads(response.text)

        if not isinstance(result, dict):
            raise ValueError("Text response must be a JSON object.")

        if result.get("sentiment") not in [
            "Positive", "Negative", "Neutral"
        ]:
            raise ValueError("Invalid sentiment value.")

        if not isinstance(result.get("entities"), list):
            raise ValueError("Entities must be a list.")

        for entity in result["entities"]:

            if not isinstance(entity, dict):
                raise ValueError("Each entity must be an object.")

            if (
                not isinstance(entity.get("text"), str)
                or not entity["text"].strip()
            ):
                raise ValueError("Invalid entity text.")

            if entity.get("type") not in [
                "PERSON", "LOCATION", "ORGANIZATION"
            ]:
                raise ValueError("Invalid entity type.")

        return result

        # ==================================
        # TASK 2: IMAGE ANALYSIS
        # ==================================

    def analyze_image(self, image_path):

        prompt = """
        Analyze this image carefully.

        Identify these three classes:
            - Person
            - Food
            - Plate

            Return one entry for each class.

            For each entry, provide:
                - class
                - color
                - size
                - position

                RULES:
                    - Describe only objects actually visible.
                    - Do not invent visual details.
                    - If an object is not visible, use "Not visible"
                    for all its attributes.
                    - Return valid JSON only.

                    JSON structure:

                        {
                            "objects": [
                                {
                                    "class": "Person",
                                    "color": "Not visible",
                                    "size": "Not visible",
                                    "position": "Not visible"
                                },
                                {
                                    "class": "Food",
                                    "color": "Not visible",
                                    "size": "Not visible",
                                    "position": "Not visible"
                                },
                                {
                                    "class": "Plate",
                                    "color": "Not visible",
                                    "size": "Not visible",
                                    "position": "Not visible"
                                }
                            ]
                        }
                        """

        expected_classes = ["Person", "Food", "Plate"]

        # Open image
        with Image.open(image_path) as img:
            image = img.convert("RGB")

        # Send image to Gemini
        response = self.generate_with_retries(
                contents=[prompt, image],
                config={
                    "response_mime_type": "application/json",
                    "temperature": 0
                }
        )

        if not response.text:
            raise ValueError("Gemini returned an empty image response.")

        result = json.loads(response.text)

        if not isinstance(result, dict):
            raise ValueError("Gemini returned an invalid JSON object.")

        objects = result.get("objects")

        if not isinstance(objects, list):
            raise ValueError("Objects must be a list.")

        organized_objects = {}

        class_mapping = {
            "person": "Person",
            "food": "Food",
            "plate": "Plate"
        }

        # Process objects returned by Gemini
        for obj in objects:

            if not isinstance(obj, dict):
                continue

            object_class = obj.get("class")

            if not isinstance(object_class, str):
                continue

            object_class = object_class.strip().lower()

            if object_class not in class_mapping:
                continue

            object_class = class_mapping[object_class]

            if object_class in organized_objects:
                continue

            attributes = {}

            # Collect attributes
            for field in ["color", "size", "position"]:

                value = obj.get(field)

                if isinstance(value, str) and value.strip():
                    attributes[field] = value.strip()
                else:
                    attributes[field] = "Not visible"

            # Store object after collecting all attributes
            organized_objects[object_class] = {
                "class": object_class,
                "color": attributes["color"],
                "size": attributes["size"],
                "position": attributes["position"]
            }

        # Add missing classes
        for object_class in expected_classes:

            if object_class not in organized_objects:

                organized_objects[object_class] = {
                    "class": object_class,
                    "color": "Not visible",
                    "size": "Not visible",
                    "position": "Not visible"
                }

        # Build final list with exactly three classes
        result["objects"] = [
            organized_objects[object_class]
            for object_class in expected_classes
        ]

        # Return outside all loops
        return result

    # ==================================
    # TASK 3: AUDIO TRANSCRIPTION
    # ==================================

    def transcribe_audio(self, audio_path):

        prompt = """
        Transcribe the speech in this audio file.

        Instructions:
            - Write the transcription in the original language.
            - Do not translate.
            - Do not summarize.
            - Return only the spoken words.
            """

        audio_file = self.client.files.upload(
            file=audio_path
        )

        response = self.generate_with_retries(
            contents=[prompt, audio_file],
            config={"temperature": 0}
        )

        if not response.text:
            raise ValueError("Gemini returned an empty audio response.")

        return response.text.strip()
