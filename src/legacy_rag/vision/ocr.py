"""OCR for scanned documents using the OpenAI vision preview model.

Sends a base64-encoded page image to ``gpt-4-vision-preview`` via the legacy
0.28-style ``openai.ChatCompletion.create`` API and asks it to transcribe text.

# last updated 2023-03, do not touch
"""

import base64
import os

import openai  # 0.28.0

from .. import config

openai.api_key = os.environ.get("OPENAI_API_KEY", "")


OCR_INSTRUCTION = (
    "Transcribe all text visible in this scanned document image. "
    "Preserve reading order. Return plain text only."
)


def _encode_image(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def ocr_image(image_path, model=config.VISION_MODEL):
    """Run OCR on a single image via gpt-4-vision-preview."""
    b64 = _encode_image(image_path)
    # Legacy 0.28 multimodal message shape for gpt-4-vision-preview.
    resp = openai.ChatCompletion.create(
        model=model,  # gpt-4-vision-preview
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": OCR_INSTRUCTION},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{b64}"},
                    },
                ],
            }
        ],
        max_tokens=1024,
    )
    return resp["choices"][0]["message"]["content"]


def ocr_pages(image_paths):
    """OCR a list of scanned page images and concatenate the text."""
    pages = []
    for p in image_paths:
        pages.append(ocr_image(p))
    return "\n\n".join(pages)
