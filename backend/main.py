from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from dotenv import load_dotenv
import base64
import io
import requests
from PIL import Image, ImageDraw, ImageFont
from huggingface_hub import InferenceClient
from runwayml import RunwayML, TaskFailedError

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

HF_API_KEY = os.getenv("HUGGINGFACE_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_IMAGE_MODEL = os.getenv("GEMINI_IMAGE_MODEL", "gemini-2.5-flash-image")
RUNWAYML_API_SECRET = os.getenv("RUNWAYML_API_SECRET")
LOGO_URL = "https://www.squarebits.com/_next/static/media/Squarebits%20logo.35ccff4b.png"

class GenerateRequest(BaseModel):
    prompt: str
    type: str
    size: str  # Format: "1080x1080"
    model: str = "pollinations"  # "pollinations" | "huggingface" | "gemini" | "runway"

def watermark_image(base_image_bytes):
    try:
        base_image = Image.open(io.BytesIO(base_image_bytes)).convert("RGBA")
        
        # Download logo
        try:
            resp = requests.get(LOGO_URL, timeout=5)
            logo = Image.open(io.BytesIO(resp.content)).convert("RGBA")
        except Exception:
            logo = Image.new('RGBA', (200, 50), (255, 255, 255, 0))
            draw = ImageDraw.Draw(logo)
            draw.text((10, 10), "SQUARE BITS", fill=(255, 255, 255, 255))

        # Scale logo (approx 15% of width)
        logo_w = int(base_image.width * 0.15)
        logo_h = int(logo.height * (logo_w / logo.width))
        logo = logo.resize((logo_w, logo_h), Image.Resampling.LANCZOS)
        
        # Create overlay
        overlay = Image.new('RGBA', base_image.size, (0, 0, 0, 0))
        
        # Position logo (bottom center)
        margin_bottom = 50
        logo_x = (base_image.width - logo_w) // 2
        logo_y = base_image.height - logo_h - margin_bottom
        logo_pos = (logo_x, logo_y)
        overlay.paste(logo, logo_pos, logo)
        
        # Add copyright text
        draw = ImageDraw.Draw(overlay)
        copyright_text = "© 2026 Square Bits. All rights reserved."
        
        try:
            text_w = draw.textlength(copyright_text) if hasattr(draw, 'textlength') else 200
            text_x = (base_image.width - text_w) // 2
            text_y = logo_y + logo_h + 5
            draw.text((text_x, text_y), copyright_text, fill=(255, 255, 255, 180))
        except Exception:
            draw.text(((base_image.width - 250) // 2, base_image.height - 30), copyright_text, fill=(255, 255, 255, 180))

        final_image = Image.alpha_composite(base_image, overlay).convert("RGB")
        buffered = io.BytesIO()
        final_image.save(buffered, format="JPEG", quality=95)
        return buffered.getvalue()
    except Exception as e:
        print(f"Watermark failed: {e}")
        return base_image_bytes

def enhance_prompt(base_prompt: str, creative_type: str) -> str:
    brand_identity = "Square Bits company branding, professional technology firm aesthetic, strong visual hierarchy, grid-based layout, minimalist, uncluttered, premium corporate design, high resolution, 8k."
    
    enhancements = {
        "instagram post": "square format optimized for Instagram, vibrant professional colors, social media aesthetic, engaging layout",
        "flyer": "marketing flyer design, professional typography, clear call to action, commercial grade",
        "banner": "wide landscape banner, sleek web design, modern enterprise look",
        "ad creative": "high-converting ad layout, professional product focus, dramatic lighting"
    }
    
    style_suffix = enhancements.get(creative_type.lower(), "high quality professional design")
    return f"{base_prompt}, {brand_identity}, {style_suffix}"

def generate_via_pollinations(prompt, width, height):
    """Free image generation using Pollinations.ai"""
    print(f"Generating via Pollinations.ai: {prompt[:50]}...")
    import urllib.parse
    encoded_prompt = urllib.parse.quote(prompt)
    url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={width}&height={height}&nologo=true&seed={os.urandom(4).hex()}"
    response = requests.get(url, timeout=60)
    if response.status_code == 200:
        return response.content
    raise Exception(f"Pollinations failed with status {response.status_code}")

def generate_via_huggingface(prompt, width, height):
    """Image generation using Hugging Face Inference API"""
    if not HF_API_KEY or HF_API_KEY.startswith("your_huggingface"):
        raise Exception("No valid Hugging Face API key configured.")
    print(f"Generating via Hugging Face: {prompt[:50]}...")
    client = InferenceClient(token=HF_API_KEY)
    image = client.text_to_image(prompt, model="stabilityai/stable-diffusion-2-1", width=width, height=height)
    buffered = io.BytesIO()
    image.save(buffered, format="JPEG")
    return buffered.getvalue()

def get_aspect_ratio(width, height, supported_ratios=None):
    """Return the closest supported aspect ratio for the selected provider."""
    supported_ratios = supported_ratios or ["1:1", "2:3", "3:2", "3:4", "4:3", "9:16", "16:9", "21:9"]
    ratio = width / height
    ratio_values = {
        "1:1": 1,
        "2:3": 2 / 3,
        "3:2": 3 / 2,
        "3:4": 3 / 4,
        "4:3": 4 / 3,
        "9:16": 9 / 16,
        "16:9": 16 / 9,
        "21:9": 21 / 9,
    }
    return min(supported_ratios, key=lambda key: abs(ratio - ratio_values[key]))

def iter_gemini_response_parts(response):
    """Yield parts from both convenience and raw candidate response shapes."""
    for part in getattr(response, "parts", []) or []:
        yield part

    for candidate in getattr(response, "candidates", []) or []:
        content = getattr(candidate, "content", None)
        for part in getattr(content, "parts", []) or []:
            yield part

def extract_gemini_image_bytes(response):
    text_parts = []
    for part in iter_gemini_response_parts(response):
        text = getattr(part, "text", None)
        if text:
            text_parts.append(text)

        if getattr(part, "inline_data", None) is None:
            continue

        image = part.as_image() if hasattr(part, "as_image") else None
        if image is not None:
            buffered = io.BytesIO()
            image.convert("RGB").save(buffered, format="JPEG", quality=95)
            return buffered.getvalue()

        data = part.inline_data.data
        if isinstance(data, bytes):
            return data
        if isinstance(data, str):
            return base64.b64decode(data)

    text_detail = f" Gemini returned text only: {' '.join(text_parts)[:250]}" if text_parts else ""
    raise Exception(f"Gemini did not return image data.{text_detail} Try a different prompt or check that the selected model supports image generation.")

def create_gemini_client():
    from google import genai

    os.environ.pop("GOOGLE_API_KEY", None)
    return genai.Client(api_key=GEMINI_API_KEY)

def generate_via_gemini_native(prompt, width, height):
    """Image generation using Gemini native image models."""
    print(f"Generating via Gemini native image model ({GEMINI_IMAGE_MODEL}): {prompt[:50]}...")

    from google.genai import types

    client = create_gemini_client()
    response = client.models.generate_content(
        model=GEMINI_IMAGE_MODEL,
        contents=[prompt],
        config=types.GenerateContentConfig(
            response_modalities=["TEXT", "IMAGE"],
            image_config=types.ImageConfig(
                aspect_ratio=get_aspect_ratio(width, height),
            ),
        ),
    )
    return extract_gemini_image_bytes(response)

def generate_via_imagen(prompt, width, height):
    """Image generation using Google Imagen models through the Gemini API."""
    print(f"Generating via Gemini Imagen model ({GEMINI_IMAGE_MODEL}): {prompt[:50]}...")

    from google.genai import types

    client = create_gemini_client()
    response = client.models.generate_images(
        model=GEMINI_IMAGE_MODEL,
        prompt=prompt,
        config=types.GenerateImagesConfig(
            number_of_images=1,
            aspect_ratio=get_aspect_ratio(width, height, ["1:1", "3:4", "4:3", "9:16", "16:9"]),
            output_mime_type="image/jpeg",
        ),
    )

    if not getattr(response, "generated_images", None):
        raise Exception("Imagen did not return image data. Check your Gemini API billing/access for Imagen models.")

    image_bytes = response.generated_images[0].image.image_bytes
    if isinstance(image_bytes, str):
        return base64.b64decode(image_bytes)
    return image_bytes

def generate_via_gemini(prompt, width, height):
    """Image generation using the configured Gemini image model."""
    if not GEMINI_API_KEY or GEMINI_API_KEY.startswith("your_gemini"):
        raise Exception("No Gemini API key configured. Please add GEMINI_API_KEY to your .env file.")

    if GEMINI_IMAGE_MODEL.startswith("imagen-"):
        return generate_via_imagen(prompt, width, height)
    return generate_via_gemini_native(prompt, width, height)

def generate_via_runway(prompt, width, height):
    """Image generation using RunwayML Gen-4 image model."""
    if not RUNWAYML_API_SECRET:
        raise Exception("No Runway API key configured. Please add RUNWAYML_API_SECRET to your .env file.")
    
    print(f"Generating via RunwayML (gen4_image_turbo): {prompt[:50]}...")
    client = RunwayML(api_key=RUNWAYML_API_SECRET)
    
    # Map dimensions to Runway aspect ratios
    # Available: "1024:1024", "1080:1080", "1280:720", "720:1280", "1920:1080", "1080:1920" etc.
    ratio_map = {
        "1:1": "1024:1024",
        "16:9": "1280:720",
        "9:16": "720:1280",
        "4:3": "960:720",
        "3:4": "720:960"
    }
    
    # Check if ratio is in our map, else default to 1024:1024
    base_ratio = get_aspect_ratio(width, height, ["1:1", "16:9", "9:16", "4:3", "3:4"])
    runway_ratio = ratio_map.get(base_ratio, "1024:1024")
    
    task = client.text_to_image.create(
        model='gen4_image',
        prompt_text=prompt,
        ratio=runway_ratio
    )
    
    # Wait for completion (can take 30-60s)
    task = task.wait_for_task_output()
    
    # Runway returns a list of outputs, usually URLs or base64
    image_url = task.output[0]
    response = requests.get(image_url)
    if response.status_code == 200:
        return response.content
    raise Exception(f"Failed to download image from Runway: {response.status_code}")

def get_friendly_gemini_error(error):
    status_code = getattr(error, "status_code", None)
    err = str(error)
    if status_code == 429 or "RESOURCE_EXHAUSTED" in err or "Quota exceeded" in err:
        return (
            "Gemini image generation is configured correctly, but this API key/project "
            "has no available image-generation quota. Enable billing, wait for quota "
            "to reset, or switch to Pollinations for free generation."
        )
    if status_code in (401, 403) or "API_KEY_INVALID" in err or "PERMISSION_DENIED" in err:
        return "Gemini API key is invalid or does not have access to image generation."
    if status_code == 404 or "not found" in err.lower():
        return f"Gemini image model '{GEMINI_IMAGE_MODEL}' is not available for this API key."
    return f"Gemini generation failed: {err}"

@app.post("/generate-image")
async def generate_image(req: GenerateRequest):
    enhanced_prompt = enhance_prompt(req.prompt, req.type)
    
    # Parse size
    try:
        width, height = map(int, req.size.split('x'))
    except Exception:
        width, height = 1024, 1024

    selected_model = req.model.lower()

    # ── Gemini ──────────────────────────────────────────────────────────────
    if selected_model == "gemini":
        try:
            img_bytes = generate_via_gemini(enhanced_prompt, width, height)
            watermarked = watermark_image(img_bytes)
            img_base64 = base64.b64encode(watermarked).decode("utf-8")
            return {
                "image": f"data:image/jpeg;base64,{img_base64}",
                "enhanced_prompt": enhanced_prompt,
                "method": "gemini"
            }
        except Exception as e:
            err = str(e)
            print(f"Gemini generation failed: {err}")
            if "No Gemini API key" in err:
                raise HTTPException(status_code=500, detail="Gemini API key not configured. Please add GEMINI_API_KEY to your .env file.")
            status_code = 429 if "RESOURCE_EXHAUSTED" in err or "Quota exceeded" in err else 500
            raise HTTPException(status_code=status_code, detail=get_friendly_gemini_error(e))

    # ── Runway ──────────────────────────────────────────────────────────────
    if selected_model == "runway":
        try:
            img_bytes = generate_via_runway(enhanced_prompt, width, height)
            watermarked = watermark_image(img_bytes)
            img_base64 = base64.b64encode(watermarked).decode("utf-8")
            return {
                "image": f"data:image/jpeg;base64,{img_base64}",
                "enhanced_prompt": enhanced_prompt,
                "method": "runway"
            }
        except Exception as e:
            err = str(e)
            print(f"Runway generation failed: {err}")
            if "No Runway API key" in err:
                raise HTTPException(status_code=500, detail="Runway API key not configured. Please add RUNWAYML_API_SECRET to your .env file.")
            if isinstance(e, TaskFailedError):
                raise HTTPException(status_code=500, detail=f"Runway generation failed: {e.task_details}")
            raise HTTPException(status_code=500, detail=f"Runway generation failed: {err}")

    # ── Hugging Face ─────────────────────────────────────────────────────────
    if selected_model == "huggingface":
        try:
            img_bytes = generate_via_huggingface(enhanced_prompt, width, height)
            watermarked = watermark_image(img_bytes)
            img_base64 = base64.b64encode(watermarked).decode("utf-8")
            return {
                "image": f"data:image/jpeg;base64,{img_base64}",
                "enhanced_prompt": enhanced_prompt,
                "method": "huggingface"
            }
        except Exception as e:
            err = str(e)
            print(f"Hugging Face generation failed: {err}")
            if "401" in err or "403" in err:
                raise HTTPException(status_code=500, detail="Hugging Face token is invalid. Please check your .env file.")
            if "402" in err:
                raise HTTPException(status_code=500, detail="Hugging Face credits depleted.")
            if "No valid Hugging Face" in err:
                raise HTTPException(status_code=500, detail="Hugging Face API key not configured.")
            raise HTTPException(status_code=500, detail=f"Hugging Face generation failed: {err}")

    # ── Pollinations (default / free) ────────────────────────────────────────
    try:
        print(f"Generating image via Pollinations (Free): {req.prompt[:50]}...")
        img_bytes = generate_via_pollinations(enhanced_prompt, width, height)
        watermarked = watermark_image(img_bytes)
        img_base64 = base64.b64encode(watermarked).decode("utf-8")
        return {
            "image": f"data:image/jpeg;base64,{img_base64}",
            "enhanced_prompt": enhanced_prompt,
            "method": "pollinations"
        }
    except Exception as e:
        err = str(e)
        print(f"Pollinations generation failed: {err}")
        if "429" in err:
            raise HTTPException(status_code=429, detail="Free generation service is busy. Please wait 10 seconds and try again.")
        raise HTTPException(status_code=500, detail=f"Generation failed: {err}")
