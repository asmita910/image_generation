import requests
from io import BytesIO
from PIL import Image, ImageDraw

def watermark_image(base_image):
    response = requests.get("https://www.squarebits.com/_next/static/media/Squarebits%20logo.35ccff4b.png")
    logo = Image.open(BytesIO(response.content)).convert("RGBA")
    
    # Scale logo to reasonable size (e.g., 200px wide)
    logo_width = int(base_image.width * 0.25)
    logo_height = int(logo.height * (logo_width / logo.width))
    logo = logo.resize((logo_width, logo_height), Image.Resampling.LANCZOS)
    
    # Create an overlay for transparency
    overlay = Image.new('RGBA', base_image.size, (255, 255, 255, 0))
    overlay.paste(logo, (base_image.width - logo_width - 20, base_image.height - logo_height - 40), logo)
    
    # Add copyright text
    draw = ImageDraw.Draw(overlay)
    text = "© Square Bits. All rights reserved."
    text_bbox = draw.textbbox((0, 0), text)
    text_width = text_bbox[2] - text_bbox[0]
    
    # position below logo
    text_x = base_image.width - text_width - 20
    text_y = base_image.height - 30
    draw.text((text_x, text_y), text, fill=(255, 255, 255, 200))
    draw.text((text_x-1, text_y-1), text, fill=(0, 0, 0, 150)) # shadow for visibility
    
    return Image.alpha_composite(base_image.convert("RGBA"), overlay).convert("RGB")

base = Image.new("RGB", (1080, 1080), "blue")
watermarked = watermark_image(base)
watermarked.save("test_watermark.png")
print("Saved")
