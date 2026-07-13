"""Crop generated celestial images into clean circular transparent PNGs.

Uses fixed half-widths (as fraction of min dimension / 2) tuned per image
so the body disk fills the circle with minimal space/corona fringe.
"""
from PIL import Image, ImageFilter, ImageDraw, ImageEnhance
import os, base64, io, json

src_dir = r"C:\Users\chnav\.grok\sessions\X%3A%5CPROJECTS%5Cmodel-picker\019f5cd1-c2f6-7162-b602-fd87d6d4132e\images"
out_dir = r"X:\PROJECTS\model-picker\assets"
os.makedirs(out_dir, exist_ok=True)

# half-width as fraction of min(w,h)/2 — lower = tighter into body
mapping = {
    "2.jpg": ("sol", 0.62),
    "1.jpg": ("terra", 0.58),
    "3.jpg": ("luna", 0.60),
}


def extract_sphere(img, out_size=128, half_frac=0.6):
    img = img.convert("RGB")
    w, h = img.size
    cx, cy = w // 2, h // 2
    R = int(min(w, h) * 0.5 * half_frac)

    cropped = img.crop((cx - R, cy - R, cx + R, cy + R)).resize(
        (out_size, out_size), Image.Resampling.LANCZOS
    )
    cropped = ImageEnhance.Color(cropped).enhance(1.15)
    cropped = ImageEnhance.Contrast(cropped).enhance(1.08)
    cropped = ImageEnhance.Brightness(cropped).enhance(1.03)

    mask = Image.new("L", (out_size, out_size), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, out_size - 1, out_size - 1), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(0.5))

    out = cropped.convert("RGBA")
    out.putalpha(mask)
    return out


data_uris = {}
for fname, (mid, frac) in mapping.items():
    path = os.path.join(src_dir, fname)
    im = Image.open(path)
    sphere = extract_sphere(im, out_size=128, half_frac=frac)
    out_path = os.path.join(out_dir, f"{mid}.png")
    sphere.save(out_path, "PNG", optimize=True)

    buf = io.BytesIO()
    embed = sphere.resize((96, 96), Image.Resampling.LANCZOS)
    embed.save(buf, "PNG", optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    data_uris[mid] = f"data:image/png;base64,{b64}"
    print(f"{mid}: file={os.path.getsize(out_path)}B embed={len(buf.getvalue())}B half={frac}")

uri_path = os.path.join(out_dir, "body-data-uris.json")
with open(uri_path, "w", encoding="utf-8") as f:
    json.dump(data_uris, f)
print("wrote", uri_path)
