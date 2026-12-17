#!/usr/bin/env python3
"""Build the site data from folders. Runs automatically on GitHub after every push;
you can also run it locally:  python3 tools/build.py

  assets/wall/      Drop any photo/video here (JPG, PNG, HEIC, MP4, MOV …). New files are
                    optimised — photos face-centred and cropped to the next frame shape (every
                    3rd frame round, the rest 4:5; landscape photos are kept whole in a wide frame),
                    videos converted to web-friendly MP4 with a
                    poster — then renamed 0001.jpg, 0002.mp4 …  The wall shows the newest first.
                    Each photo shows a date on top of its frame: put one at the start of the file name
                    ("2026-11-20 beach.jpg") to choose it, else the date the camera recorded is used,
                    else the upload date (WhatsApp-forwarded copies lose the camera date).
  assets/wall/<album>/  Each subfolder becomes its own titled group on the wall, e.g.
                    assets/wall/goa/ -> "Goa". Put a title.txt inside to use a different heading.
  assets/trips/our|her|his/<trip>/  One folder per trip, shown in the Our / Her / His Trips
                    sections, e.g. assets/trips/her/kochi-diaries/ -> "Kochi Diaries".
                    Newest trips (and photos) come first.
  assets/shayari/   Drop shayari pictures here; they're resized (not cropped) and numbered.
  content/dates/    One .md file per special date (see the existing ones for the format).

Writes data.js and refreshes the ?v= cache keys in index.html. Delete a numbered file to remove it
from the site; move it to another folder (giving it a free number there) to move it.

Optional extras: pip install pillow pillow-heif "opencv-python-headless<5"; ffmpeg for videos.
Face detection uses macOS Vision when available, else OpenCV, else a centre crop. Videos use
ffmpeg, else macOS avconvert, else are copied as-is.
"""
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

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
TRIPS = ROOT / "assets/trips"
TRIP_SECTIONS = {"ourTrips": "our", "herTrips": "her", "hisTrips": "his"}  # section id -> folder
PHOTO_EXT = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp"}
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".webm"}
DONE = re.compile(r"^\d{4}(-poster)?\.(jpg|mp4)$")  # already-processed file names
FFMPEG = shutil.which("ffmpeg")
AVCONVERT = shutil.which("avconvert")  # macOS built-in
SWIFT = shutil.which("swift") if sys.platform == "darwin" else None

VISION_SWIFT = r"""
import Foundation; import Vision; import AppKit
guard let cg = NSImage(contentsOfFile: CommandLine.arguments[1])?.cgImage(forProposedRect: nil, context: nil, hints: nil) else { exit(0) }
let r = VNDetectFaceRectanglesRequest(); try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([r])
for f in r.results ?? [] { let b = f.boundingBox; print(b.minX, 1 - b.maxY, b.width, b.height) }
"""
# Only the camera's own recording date — not the file/export time, which is wrong for forwarded copies
VIDEO_DATE_SWIFT = r"""
import AVFoundation
for m in AVURLAsset(url: URL(fileURLWithPath: CommandLine.arguments[1])).metadata
  where m.identifier?.rawValue == "mdta/com.apple.quicktime.creationdate" { print(m.stringValue ?? "") }
"""
EXIF_IFD, TAKEN = 0x8769, 36867  # Exif sub-IFD, DateTimeOriginal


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


def date_taken(src):
    """"YYYY-MM-DD" the photo/video was taken, or None (WhatsApp-forwarded copies carry no date)."""
    raw = ""
    if src.suffix.lower() in VIDEO_EXT:
        if shutil.which("ffprobe"):
            cmd = ["ffprobe", "-v", "error", "-show_entries", "format_tags=com.apple.quicktime.creationdate",
                   "-of", "default=nw=1:nk=1", str(src)]
        elif SWIFT:
            code = Path(tempfile.mkdtemp()) / "date.swift"
            code.write_text(VIDEO_DATE_SWIFT)
            cmd = [SWIFT, str(code), str(src)]
        else:
            return None
        try:
            raw = subprocess.run(cmd, capture_output=True, text=True, timeout=180).stdout
        except (subprocess.SubprocessError, OSError):
            pass
    else:
        try:
            exif = Image.open(src).getexif()
            raw = exif.get_ifd(EXIF_IFD).get(TAKEN) or exif.get(306) or ""  # 306 = DateTime
        except Exception:
            pass
    m = re.match(r"(\d{4})[:-](\d{2})[:-](\d{2})", str(raw).strip())
    return f"{m[1]}-{m[2]}-{m[3]}" if m else None


def pick_date(src):
    """Date shown on the frame: one in the file name ("2026-11-20 beach.jpg") wins, then the date the
    camera recorded, else today (the upload date, India time)."""
    m = re.match(r"(\d{4}-\d{2}-\d{2})", src.name)
    if m:
        return m[1], "given"
    taken = date_taken(src)
    if taken:
        return taken, "taken"
    return datetime.now(ZoneInfo("Asia/Kolkata")).date().isoformat(), "uploaded"


def exif_with(date):
    """EXIF holding just the taken date, so it stays with the file when it's renamed or moved."""
    exif = Image.Exif()
    if date:
        exif.get_ifd(EXIF_IFD)[TAKEN] = date.replace("-", ":") + " 00:00:00"
    return exif


def stamp_date(jpg, date):
    if date and jpg.exists():
        Image.open(jpg).save(jpg, quality="keep", exif=exif_with(date))


def stored_date(jpg):
    try:
        raw = Image.open(jpg).getexif().get_ifd(EXIF_IFD).get(TAKEN, "")
    except (OSError, ValueError):
        return None
    return raw[:10].replace(":", "-") if re.match(r"\d{4}:\d{2}:\d{2}", raw) else None


def find_faces(im):
    """Face boxes as (x, y, w, h) fractions of the image, or [] if none / OpenCV missing."""
    if SWIFT:  # macOS Vision is much better than Haar cascades (handles mirror selfies, profiles)
        with tempfile.TemporaryDirectory() as td:
            img, code = Path(td) / "a.jpg", Path(td) / "faces.swift"
            im.save(img, quality=90)
            code.write_text(VISION_SWIFT)
            try:
                out = subprocess.run([SWIFT, str(code), str(img)], capture_output=True, text=True, timeout=180).stdout
                return [tuple(map(float, l.split())) for l in out.splitlines() if l.strip()]
            except (subprocess.SubprocessError, OSError):
                pass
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


def poster_from(dest):
    """Poster frame for a video when ffmpeg isn't available (macOS Quick Look)."""
    if not shutil.which("qlmanage"):
        return
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["qlmanage", "-t", "-s", "1000", "-o", td, str(dest)], capture_output=True, timeout=120)
        png = next(Path(td).glob("*.png"), None)
        if png:
            p = Image.open(png).convert("RGB")
            p.thumbnail((600, 1000))
            p.save(dest.with_name(f"{dest.stem}-poster.jpg"), quality=75, optimize=True)


def process_video(src, dest):
    if not FFMPEG:
        if AVCONVERT:  # H.264 at a phone-friendly size
            subprocess.run([AVCONVERT, "--source", str(src), "--output", str(dest), "--preset", "Preset960x540",
                            "--replace", "--disableMetadataFilter"], check=True, capture_output=True)
        else:
            shutil.copy(src, dest)
        poster_from(dest)
        return
    # H.264 + faststart plays everywhere (iPhone .MOV is often HEVC, which Chrome can't play); wall videos are muted anyway
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(src), "-an",
                    "-vf", "scale='min(720,iw)':-2", "-c:v", "libx264", "-crf", "28", "-preset", "veryfast",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(dest)], check=True)
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-ss", "1", "-i", str(dest), "-frames:v", "1",
                    "-vf", "scale=600:-2", "-q:v", "4", str(dest.with_name(f"{dest.stem}-poster.jpg"))], check=False)


# ---------- steps ----------
def subfolders(folder):
    return sorted(p for p in folder.iterdir() if p.is_dir() and not p.name.startswith(".")) if folder.is_dir() else []


def wall_folders():
    """The main wall, its album subfolders, then every trip folder."""
    return [WALL] + subfolders(WALL) + [t for who in TRIP_SECTIONS.values() for t in subfolders(TRIPS / who)]


def process_wall(folder):
    for src in new_files(folder, PHOTO_EXT | VIDEO_EXT):
        n = next_free(folder)
        label = folder.relative_to(WALL.parent)
        date, how = pick_date(src)
        when = f", {how} {date}"
        if src.suffix.lower() in VIDEO_EXT:
            dest = folder / f"{n:04d}.mp4"
            process_video(src, dest)
            stamp_date(dest.with_name(f"{dest.stem}-poster.jpg"), date)  # a video's date lives in its poster
            print(f"{label}  {src.name} -> {dest.name} (video, {dest.stat().st_size / 1e6:.1f} MB{when})")
        else:
            photo = load_photo(src)
            dest = folder / f"{n:04d}.jpg"
            if photo.width > photo.height * 1.15:  # landscape (e.g. group shots): keep everyone, wide frame
                photo.save(dest, quality=85, optimize=True, exif=exif_with(date))
                print(f"{label}  {src.name} -> {dest.name} (wide, uncropped{when})")
                src.unlink()
                continue
            square = (n - 1) % 3 == 1  # keeps the rect / round / rect rhythm of the wall
            img, found = face_crop(photo, square)
            img.save(dest, quality=85, optimize=True, exif=exif_with(date))
            print(f"{label}  {src.name} -> {dest.name} ({'round' if square else 'rect'}, "
                  f"{'face-centred' if found else 'centre-cropped'}{when})")
        src.unlink()


def album_title(folder):
    t = folder / "title.txt"
    return t.read_text(encoding="utf-8").strip() if t.exists() else folder.name.replace("-", " ").replace("_", " ").title()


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


def url(p):
    """Content hash in the URL, so a renamed/swapped photo never shows a stale cached copy."""
    return f"{p.relative_to(ROOT)}?v={hashlib.sha1(p.read_bytes()).hexdigest()[:8]}"


def media_entry(p):
    entry = {"src": url(p)}
    if p.suffix == ".mp4":
        poster = p.with_name(f"{p.stem}-poster.jpg")
        entry["poster"] = url(poster) if poster.exists() else ""
    date = stored_date(p.with_name(f"{p.stem}-poster.jpg") if p.suffix == ".mp4" else p)
    if date:
        entry["date"] = date
    return entry if len(entry) > 1 else entry["src"]


def newest_first(folder):
    """Media entries, latest date first (same-day ones: newest upload first)."""
    entries = [media_entry(p) for p in reversed(numbered(folder))]
    return sorted(entries, key=lambda e: e.get("date", "") if isinstance(e, dict) else "", reverse=True)


def albums(folders):
    found = [{"title": album_title(f), "items": newest_first(f)} for f in folders if numbered(f)]
    latest = lambda a: max((e.get("date", "") for e in a["items"] if isinstance(e, dict)), default="")
    return sorted(found, key=latest, reverse=True)


def write_data():
    data = {
        "specialDates": read_dates(),
        "cuteWall": newest_first(WALL),
        "wallAlbums": albums(subfolders(WALL)),
        "trips": {key: albums(subfolders(TRIPS / who)) for key, who in TRIP_SECTIONS.items()},
        "shayaris": [media_entry(p) for p in numbered(SHAYARI)],
    }
    js = "// Generated by tools/build.py from content/dates and assets/ — don't edit by hand.\n"
    js += "window.SITE_DATA = " + json.dumps(data, ensure_ascii=False, indent=2) + ";\n"
    (ROOT / "data.js").write_text(js, encoding="utf-8")
    albums_txt = ", ".join(f"{a['title']} ({len(a['items'])})"
                           for a in data["wallAlbums"] + [a for t in data["trips"].values() for a in t])
    print(f"data.js: {len(data['specialDates'])} dates, {len(data['cuteWall'])} wall items, "
          f"{len(data['shayaris'])} shayaris{', albums: ' + albums_txt if albums_txt else ''}")


def refresh_cache_keys():
    """?v= becomes a hash of each file, so browsers reload exactly when something changed."""
    index = ROOT / "index.html"
    html = index.read_text()
    for name in ("styles.css", "content.js", "data.js", "script.js"):
        h = hashlib.sha1((ROOT / name).read_bytes()).hexdigest()[:8]
        html = re.sub(rf'{re.escape(name)}\?v=[\w]+', f"{name}?v={h}", html)
    index.write_text(html)


if __name__ == "__main__":
    for d in (WALL, SHAYARI, DATES, *(TRIPS / who for who in TRIP_SECTIONS.values())):
        d.mkdir(parents=True, exist_ok=True)
    for folder in wall_folders():
        process_wall(folder)
    process_shayari()
    write_data()
    refresh_cache_keys()
