"""Vercel Function for live visual question answering with Gemini."""
import base64
import binascii
import io
import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler

from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image, UnidentifiedImageError

from verifier import verify


load_dotenv()
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
ALLOWED_MIME_TYPES = {"image/png", "image/jpeg", "image/webp"}
ALLOWED_TASK_TYPES = {"bar_chart", "pie_chart", "shape_count", "text_reading", "line_chart", "spatial_relation"}
MAX_IMAGE_BYTES = 3 * 1024 * 1024
MIN_REQUEST_INTERVAL = 10
_last_request_by_ip = {}
_rate_limit_lock = threading.Lock()


def analyze_payload(payload, client_ip="local"):
    """Validate one image/question request and return (status, response)."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return 503, {"error": "Live analysis is not configured. Add GEMINI_API_KEY to Vercel."}

    question = str(payload.get("question", "")).strip()
    if not question or len(question) > 500:
        return 400, {"error": "Enter a question between 1 and 500 characters."}

    mime_type = str(payload.get("mime_type", "")).lower()
    if mime_type not in ALLOWED_MIME_TYPES:
        return 400, {"error": "Upload a PNG, JPEG, or WebP image."}

    encoded_image = payload.get("image_base64")
    if not isinstance(encoded_image, str) or not encoded_image:
        return 400, {"error": "Choose an image to analyze."}
    if len(encoded_image) > ((MAX_IMAGE_BYTES + 2) // 3) * 4:
        return 413, {"error": "Image must be 3 MB or smaller."}

    try:
        image_bytes = base64.b64decode(encoded_image, validate=True)
    except (binascii.Error, ValueError):
        return 400, {"error": "The uploaded image data is invalid."}
    if not image_bytes or len(image_bytes) > MAX_IMAGE_BYTES:
        return 413, {"error": "Image must be between 1 byte and 3 MB."}

    ground_truth = str(payload.get("ground_truth", "")).strip()
    task_type = str(payload.get("task_type", "")).strip()
    if ground_truth and (len(ground_truth) > 80 or task_type not in ALLOWED_TASK_TYPES):
        return 400, {"error": "Choose a task family and ground truth to verify the answer."}

    try:
        with Image.open(io.BytesIO(image_bytes)) as image:
            actual_format = image.format
            if image.width * image.height > 20_000_000:
                return 400, {"error": "Image dimensions are too large."}
            image.verify()
        actual_mime = {"PNG": "image/png", "JPEG": "image/jpeg", "WEBP": "image/webp"}.get(actual_format)
        if actual_mime != mime_type:
            return 400, {"error": "Image content does not match its file type."}
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        return 400, {"error": "The uploaded file is not a supported image."}

    now = time.monotonic()
    with _rate_limit_lock:
        previous = _last_request_by_ip.get(client_ip, 0)
        if now - previous < MIN_REQUEST_INTERVAL:
            return 429, {"error": "Please wait a few seconds before analyzing another image."}
        if len(_last_request_by_ip) > 1000:
            _last_request_by_ip.clear()
        _last_request_by_ip[client_ip] = now

    try:
        client = genai.Client(api_key=api_key)
        image_part = types.Part.from_bytes(data=image_bytes, mime_type=mime_type)
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[question, image_part],
        )
        answer = (getattr(response, "text", None) or "").strip()
        if not answer:
            return 502, {"error": "Gemini returned an empty answer. Try again."}
    except Exception:
        return 502, {"error": "Gemini could not analyze this image. Check the API configuration and try again."}

    result = {"answer": answer, "model": MODEL_NAME}
    if ground_truth:
        result["ground_truth"] = ground_truth
        result["task_type"] = task_type
        result["correct"] = verify(answer, ground_truth, task_type)
    return 200, result


class handler(BaseHTTPRequestHandler):
    def _send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        try:
            content_length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return self._send_json(400, {"error": "Invalid request length."})
        if content_length <= 0 or content_length > 4_500_000:
            return self._send_json(413, {"error": "Request is empty or too large. Use an image up to 3 MB."})
        try:
            payload = json.loads(self.rfile.read(content_length))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return self._send_json(400, {"error": "Request must contain valid JSON."})
        if not isinstance(payload, dict):
            return self._send_json(400, {"error": "Request must be a JSON object."})
        status, response = analyze_payload(payload, self.client_address[0])
        self._send_json(status, response)

    def do_GET(self):
        self._send_json(405, {"error": "Use POST to analyze an image."})
