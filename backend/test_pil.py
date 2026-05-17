import requests
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont

# Try downloading logo
try:
    response = requests.get("https://www.squarebits.com/_next/static/media/Squarebits%20logo.35ccff4b.png")
    logo = Image.open(BytesIO(response.content)).convert("RGBA")
    print(f"Logo downloaded, size: {logo.size}")
except Exception as e:
    print(f"Failed to download logo: {e}")
