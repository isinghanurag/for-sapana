#!/usr/bin/env python3
"""Add photos/videos to the site in one go.

    python3 tools/add_media.py wall    ~/Downloads/IMG_1.JPG ~/Downloads/clip.MP4
    python3 tools/add_media.py shayari ~/Downloads/shayari.png

wall     Photos are face-centred and cropped to the next frame shape on the wall
         (every 3rd frame is round/square, the rest 4:5) and saved as assets/photos/cute-N.jpg.
         Videos are copied to assets/videos/video-N.mp4 with a poster image.
shayari  Photos are resized (not cropped) and saved as assets/photos/shayari-N.jpg.

The new file names are appended to the matching list in content.js and the cache version in
index.html is bumped. Needs Pillow (pip3 install pillow). Face detection and video posters use
macOS built-ins (Vision / AVFoundation via `swift`); without them photos are centre-cropped and
videos get no poster.
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
PHOTOS, VIDEOS = ROOT / "assets/photos", ROOT / "assets/videos"
CONTENT = ROOT / "content.js"
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".webm"}
LISTS = {"wall": "cuteWall", "shayari": "shayaris"}

FACES_SWIFT = r"""
import Foundation; import Vision; import AppKit
guard let cg = NSImage(contentsOfFile: CommandLine.arguments[1])?.cgImage(forProposedRect: nil, context: nil, hints: nil) else { exit(0) }
let r = VNDetectFaceRectanglesRequest(); try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([r])
for f in r.results ?? [] { let b = f.boundingBox; print(b.minX, 1 - b.maxY, b.width, b.height) }
"""
POSTER_SWIFT = r"""
import AVFoundation; import AppKit
let g = AVAssetImageGenerator(asset: AVURLAsset(url: URL(fileURLWithPath: CommandLine.arguments[1]))); g.appliesPreferredTrackTransform = true
if let img = try? g.copyCGImage(at: CMTime(seconds: 1, preferredTimescale: 600), actualTime: nil) {
  try? NSBitmapImageRep(cgImage: img).representation(using: .jpeg, properties: [:])?.write(to: URL(fileURLWithPath: CommandLine.arguments[2]))
}
"""


def run_swift(code, *args):
    if not shutil.which("swift"):
        return ""
    with tempfile.NamedTemporaryFile("w", suffix=".swift", delete=False) as f:
        f.write(code)
    try:
        return subprocess.run(["swift", f.name, *map(str, args)], capture_output=True, text=True, timeout=180).stdout
    except (subprocess.SubprocessError, OSError):
        return ""
    finally:
        Path(f.name).unlink(missing_ok=True)


def next_number(folder, prefix):
    nums = [int(m.group(1)) for p in folder.glob(f"{prefix}-*") if (m := re.match(rf"{prefix}-(\d+)\.", p.name))]
    return max(nums, default=0) + 1


def face_crop(path, square):
    """Crop around detected faces to 1:1 (round frame) or 4:5 (rect frame)."""
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    im.thumbnail((1600, 1600))
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as t:
        im.save(t.name, quality=92)
    faces = [tuple(map(float, l.split())) for l in run_swift(FACES_SWIFT, t.name).splitlines() if l.strip()]
    Path(t.name).unlink(missing_ok=True)

    W, H = im.size
    a = 1.0 if square else 0.8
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


def list_match(text, name):
    m = re.search(rf"(  {name}: \[\n)(.*?)(\n  \],)", text, re.S)
    if not m:
        sys.exit(f"Couldn't find `{name}: [ ... ],` in content.js")
    return m


def add_video(src):
    VIDEOS.mkdir(parents=True, exist_ok=True)
    n = next_number(VIDEOS, "video")
    dest, poster = VIDEOS / f"video-{n}.mp4", VIDEOS / f"video-{n}-poster.jpg"
    shutil.copy(src, dest)
    run_swift(POSTER_SWIFT, dest, poster)
    if poster.exists():
        p = Image.open(poster).convert("RGB")
        p.thumbnail((600, 1000))
        p.save(poster, quality=75, optimize=True)
        entry = f'"{dest.name}"'
    else:
        entry = f'{{ src: "{dest.name}", poster: "" }}'
    mb = dest.stat().st_size / 1e6
    print(f"video  {src.name} -> {dest.name} ({mb:.1f} MB){'  ⚠️ large, consider trimming' if mb > 25 else ''}")
    return entry


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in LISTS:
        sys.exit(__doc__)
    target = sys.argv[1]
    files = [Path(f).expanduser() for f in sys.argv[2:]]
    missing = [str(f) for f in files if not f.exists()]
    if missing:
        sys.exit("Not found: " + ", ".join(missing))

    text = CONTENT.read_text()
    m = list_match(text, LISTS[target])
    position = len(re.findall(r'"[^"]+\.\w+"', m.group(2)))  # how many items the list already has

    entries = []
    for f in files:
        if f.suffix.lower() in VIDEO_EXT:
            if target != "wall":
                print(f"skip   {f.name}: videos only go on the wall")
                continue
            entries.append(add_video(f))
        elif target == "wall":
            square = position % 3 == 1  # keeps the rect / round / rect rhythm of the wall
            img, found = face_crop(f, square)
            dest = PHOTOS / f"cute-{next_number(PHOTOS, 'cute')}.jpg"
            img.save(dest, quality=85, optimize=True)
            entries.append(f'"{dest.name}"')
            print(f"photo  {f.name} -> {dest.name} ({'round' if square else 'rect'}, {'face-centred' if found else 'centre-cropped'})")
        else:
            im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
            im.thumbnail((1600, 1600))
            dest = PHOTOS / f"shayari-{next_number(PHOTOS, 'shayari')}.jpg"
            im.save(dest, quality=85, optimize=True)
            entries.append(f'"{dest.name}"')
            print(f"photo  {f.name} -> {dest.name}")
        position += 1

    if not entries:
        return
    body = m.group(2).rstrip()
    new = ", ".join(entries)
    body = f"{body},\n    {new}" if body.strip() else f"    {new}"
    CONTENT.write_text(text[: m.start(2)] + body + text[m.end(2):])
    subprocess.run([sys.executable, str(Path(__file__).with_name("bump_version.py"))], check=False)
    print(f"\nAdded {len(entries)} item(s) to {LISTS[target]} in content.js. Preview it, then commit & push.")


if __name__ == "__main__":
    main()
