#!/usr/bin/env python3
"""
Generate StudyPartner PWA icons.
Plain monochrome design: dark background (#111111) with white "SP" text.
No emoji. Geometric/typographic approach.
"""
from PIL import Image, ImageDraw, ImageFont
import os, sys

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "client", "public", "icons")
os.makedirs(OUTPUT_DIR, exist_ok=True)

BG_COLOR = (17, 17, 17)       # #111111 near-black
FG_COLOR = (255, 255, 255)    # #ffffff white
PADDING_RATIO = 0.15          # padding as fraction of size

ICONS = [
    ("icon-192.png", 192),
    ("icon-512.png", 512),
    ("icon-512-maskable.png", 512),
]

def make_icon(size: int, maskable: bool = False) -> Image.Image:
    """
    Create a square PNG with a dark background and bold 'SP' text.
    For maskable icons, extra padding is added (safe zone = center 80%).
    """
    img = Image.new("RGBA", (size, size), color=(0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Draw background circle or square
    if maskable:
        # Maskable icons should fill the full square (no rounded corners needed)
        draw.rectangle([0, 0, size - 1, size - 1], fill=BG_COLOR)
    else:
        # Regular icons: rounded square
        radius = size // 6
        draw.rounded_rectangle([0, 0, size - 1, size - 1], radius=radius, fill=BG_COLOR)

    # Draw "SP" text
    # Calculate font size: roughly 45% of the icon size
    font_size = int(size * 0.45)
    font = None
    # Try system fonts in order of preference
    font_paths = [
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Arial.ttf",
        "/System/Library/Fonts/SFNSDisplay.ttf",
        "/System/Library/Fonts/SFCompact.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ]
    for fp in font_paths:
        if os.path.exists(fp):
            try:
                font = ImageFont.truetype(fp, font_size)
                break
            except Exception:
                continue

    text = "SP"

    if font:
        bbox = draw.textbbox((0, 0), text, font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        x = (size - text_w) // 2 - bbox[0]
        y = (size - text_h) // 2 - bbox[1]
        # Slight visual adjustment: raise text a touch
        y = int(y * 0.95)
        draw.text((x, y), text, font=font, fill=FG_COLOR)
    else:
        # Fallback: use default bitmap font — will be small but functional
        bbox = draw.textbbox((0, 0), text)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        x = (size - text_w) // 2
        y = (size - text_h) // 2
        draw.text((x, y), text, fill=FG_COLOR)

    return img


for filename, size in ICONS:
    maskable = "maskable" in filename
    img = make_icon(size, maskable=maskable)
    path = os.path.join(OUTPUT_DIR, filename)
    img.save(path, "PNG", optimize=True)
    print(f"Generated: {path} ({size}x{size}, maskable={maskable})")

print("Done.")
