"""Google Gemini vision model adapter."""
import mimetypes
import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
MODEL_NAMES = list(dict.fromkeys(
    name.strip() for name in os.getenv("GEMINI_MODELS", f"{MODEL_NAME},gemini-3.8-flash").split(",") if name.strip()
))
CLIENT = genai.Client(api_key=API_KEY) if API_KEY else None


def ask_ai(image_path, question, model=None):
    """Ask Gemini about a local image; return errors as explicit non-answers."""
    try:
        if CLIENT is None:
            raise RuntimeError("GEMINI_API_KEY is not set")
        mime_type, _ = mimetypes.guess_type(image_path)
        if not mime_type or not mime_type.startswith("image/"):
            raise ValueError(f"Unsupported image file: {image_path}")
        with open(image_path, "rb") as image_file:
            image = types.Part.from_bytes(data=image_file.read(), mime_type=mime_type)
        response = CLIENT.models.generate_content(
            model=model or MODEL_NAME,
            contents=[question, image],
        )
        answer = getattr(response, "text", None)
        return answer.strip() if answer else "ERROR: Empty response from Gemini"
    except Exception as exc:
        return f"ERROR: {exc}"
    finally:
        time.sleep(2)
