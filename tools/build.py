#!/usr/bin/env python3
"""Build the site data from folders. Runs automatically on GitHub after every push;
you can also run it locally:  python3 tools/build.py

  assets/wall/      Drop any photo/video here (JPG, PNG, HEIC, MP4, MOV …). New files are
                    optimised — photos face-centred and cropped to the next frame shape (every
                    3rd frame round, the rest 4:5), videos converted to web-friendly MP4 with a
                    poster — then renamed 0001.jpg, 0002.mp4 … in the order they appear on the wall.
  assets/shayari/   Drop shayari pictures here; they're resized (not cropped) and numbered.
  content/dates/    One .md file per special date (see the existing ones for the format).

Writes data.js and refreshes the ?v= cache keys in index.html. Delete a numbered file to remove it
from the site; rename (e.g. 0007.jpg -> 0030.jpg) to move it.

Optional extras: pip install pillow pillow-heif "opencv-python-headless<5"; ffmpeg for videos.
Without OpenCV photos are centre-cropped; without ffmpeg videos are copied as-is with no poster.
"""
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageOps

try:
    from pillow_heif import register_heif_opener  # iPhone HEIC photos
    register_heif_opener()
except ImportError:
    pass
try:
    import cv2
    import numpy as np
except ImportError:
    cv2 = None

ROOT = Path(__file__).resolve().parent.parent
WALL, SHAYARI, DATES = ROOT / "assets/wall", ROOT / "assets/shayari", ROOT / "content/dates"
PHOTO_EXT = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp"}
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".webm"}
DONE = re.compile(r"^\d{4}(-poster)?\.(jpg|mp4)$")  # already-processed file names
FFMPEG = shutil.which("ffmpeg")


# ---------- helpers ----------
def numbered(folder):
    return sorted(p for p in folder.glob("*") if re.match(r"^\d{4}\.(jpg|mp4)$", p.name))


def next_free(folder):
    nums = [int(p.stem) for p in numbered(folder)]
    return max(nums, default=0) + 1


def new_files(folder, exts):
    return sorted(p for p in folder.glob("*") if p.suffix.lower() in exts and not DONE.match(p.name))


def load_photo(path):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    im.thumbnail((1600, 1600))
    return im


def find_faces(im):
    """Face boxes as (x, y, w, h) fractions of the image, or [] if none / OpenCV missing."""
    if cv2 is None or not hasattr(cv2, "CascadeClassifier"):  # OpenCV 5 dropped Haar cascades; use opencv 4.x
        return []
    gray = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2GRAY)
    det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    W, H = im.size
    boxes = det.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=6, minSize=(max(24, W // 40),) * 2)
    return [(x / W, y / H, w / W, h / H) for x, y, w, h in boxes]


def face_crop(im, square):
    """Crop around faces to 1:1 (round frame) or 4:5 (rect frame)."""
    W, H = im.size
    a = 1.0 if square else 0.8
    faces = find_faces(im)
    if faces:
        x0 = min(f[0] for f in faces) * W; x1 = max(f[0] + f[2] for f in faces) * W
        y0 = min(f[1] for f in faces) * H; y1 = max(f[1] + f[3] for f in faces) * H
        face_h = sum(f[3] for f in faces) / len(faces) * H
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if len(faces) > 1:
            ch, vpos = max((x1 - x0) * 1.7, face_h / 0.12 * a) / a, 0.36
        else:
            ch, vpos = face_h / 0.10, 0.27
    else:
        cx, cy, ch, vpos = W / 2, H * 0.4, H, 0.4
    max_h = min(H, W / a)
    ch = max(min(ch, max_h), min(700, max_h))
    cw = ch * a
    left = min(max(cx - cw / 2, 0), W - cw)
    top = min(max(cy - ch * vpos, 0), H - ch)
    size = (900, 900) if square else (800, 1000)
    return im.crop((round(left), round(top), round(left + cw), round(top + ch))).resize(size, Image.LANCZOS), bool(faces)


def process_video(src, dest):
    if not FFMPEG:
        shutil.copy(src, dest)
        return
    # H.264 + faststart plays everywhere (iPhone .MOV is often HEVC, which Chrome can't play); wall videos are muted anyway
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(src), "-an",
                    "-vf", "scale='min(720,iw)':-2", "-c:v", "libx264", "-crf", "28", "-preset", "veryfast",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(dest)], check=True)
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-ss", "1", "-i", str(dest), "-frames:v", "1",
                    "-vf", "scale=600:-2", "-q:v", "4", str(dest.with_name(f"{dest.stem}-poster.jpg"))], check=False)


# ---------- steps ----------
def process_wall():
    for src in new_files(WALL, PHOTO_EXT | VIDEO_EXT):
        n = next_free(WALL)
        if src.suffix.lower() in VIDEO_EXT:
            dest = WALL / f"{n:04d}.mp4"
            process_video(src, dest)
            print(f"wall   {src.name} -> {dest.name} (video, {dest.stat().st_size / 1e6:.1f} MB)")
        else:
            square = (n - 1) % 3 == 1  # keeps the rect / round / rect rhythm of the wall
            img, found = face_crop(load_photo(src), square)
            dest = WALL / f"{n:04d}.jpg"
            img.save(dest, quality=85, optimize=True)
            print(f"wall   {src.name} -> {dest.name} ({'round' if square else 'rect'}, {'face-centred' if found else 'centre-cropped'})")
        src.unlink()


def process_shayari():
    for src in new_files(SHAYARI, PHOTO_EXT):
        dest = SHAYARI / f"{next_free(SHAYARI):04d}.jpg"
        load_photo(src).save(dest, quality=85, optimize=True)
        src.unlink()
        print(f"shayari {src.name} -> {dest.name}")


def read_dates():
    dates = []
    for f in sorted(DATES.glob("*.md")):
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", f.read_text(encoding="utf-8"), re.S)
        if not m:
            print(f"skip   {f.name}: needs a --- header --- (see the other date files)")
            continue
        meta = dict(re.findall(r"^(\w+):\s*(.*?)\s*$", m.group(1), re.M))
        if not meta.get("date") or not meta.get("title"):
            print(f"skip   {f.name}: needs at least title: and date:")
            continue
        dates.append({"icon": meta.get("icon", "💗"), "title": meta["title"], "date": meta["date"], "story": m.group(2).strip()})
    return sorted(dates, key=lambda d: d["date"])


def media_entry(p):
    if p.suffix == ".mp4":
        poster = p.with_name(f"{p.stem}-poster.jpg")
        return {"src": str(p.relative_to(ROOT)), "poster": str(poster.relative_to(ROOT)) if poster.exists() else ""}
    return str(p.relative_to(ROOT))


def write_data():
    data = {
        "specialDates": read_dates(),
        "cuteWall": [media_entry(p) for p in numbered(WALL)],
        "shayaris": [media_entry(p) for p in numbered(SHAYARI)],
    }
    js = "// Generated by tools/build.py from content/dates, assets/wall and assets/shayari — don't edit by hand.\n"
    js += "window.SITE_DATA = " + json.dumps(data, ensure_ascii=False, indent=2) + ";\n"
    (ROOT / "data.js").write_text(js, encoding="utf-8")
    print(f"data.js: {len(data['specialDates'])} dates, {len(data['cuteWall'])} wall items, {len(data['shayaris'])} shayaris")


def refresh_cache_keys():
    """?v= becomes a hash of each file, so browsers reload exactly when something changed."""
    index = ROOT / "index.html"
    html = index.read_text()
    for name in ("styles.css", "content.js", "data.js", "script.js"):
        h = hashlib.sha1((ROOT / name).read_bytes()).hexdigest()[:8]
        html = re.sub(rf'{re.escape(name)}\?v=[\w]+', f"{name}?v={h}", html)
    index.write_text(html)


if __name__ == "__main__":
    for d in (WALL, SHAYARI, DATES):
        d.mkdir(parents=True, exist_ok=True)
    process_wall()
    process_shayari()
    write_data()
    refresh_cache_keys()
