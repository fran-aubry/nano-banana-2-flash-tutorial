import base64
import io
from google.genai import types
from PIL import Image

def _image_to_base64(img: Image.Image) -> str:
    buffered = io.BytesIO()
    img.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode()

def generate_image(client, prompt: str) -> Image.Image | None:
    """Generates an image using Gemini 3.1 Flash Lite."""
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite-image",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_modalities=[types.Modality.IMAGE],
            image_config=types.ImageConfig(aspect_ratio="1:1"),
        ),
    )
    if response and response.candidates:
        for part in response.candidates[0].content.parts:
            if part.inline_data:
                return Image.open(io.BytesIO(part.inline_data.data)).convert("RGB")
    return None

def generate_video(client, valid_images: list[Image.Image], animation_prompt: str, aspect_ratio: str):
    """Generates a commercial video using Gemini Omni Flash."""
    omni_inputs = []
    for img in valid_images:
        img_b64 = _image_to_base64(img)
        omni_inputs.append({
            "type": "image",
            "data": img_b64,
            "mime_type": "image/png",
        })

    omni_inputs.append({"type": "text", "text": animation_prompt})

    interaction = client.interactions.create(
        model="gemini-omni-flash-preview",
        input=omni_inputs,
        response_format={
            "type": "video",
            "aspect_ratio": aspect_ratio,
        },
    )
    return interaction

def edit_video(client, edit_prompt: str, previous_interaction_id: str):
    """Refines a video using Gemini Omni Flash."""
    interaction = client.interactions.create(
        model="gemini-omni-flash-preview",
        input=edit_prompt,
        previous_interaction_id=previous_interaction_id,
    )
    return interaction
