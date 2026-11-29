# 🏔️ Our Love Story

A mountain-themed love story website: a starry-night intro, real mountain photography, a timeline of special dates, a cosy log-cabin wall of photos and videos, shayari, a mountain-postcard love letter and background music.

Pure HTML/CSS/JS. No build step and no dependencies.

## Project layout

| File | What it is |
|---|---|
| `content.js` | **All the words, dates, songs and media lists.** This is the only file you normally edit. |
| `index.html` | Page structure: which sections exist and in what order. |
| `script.js` | Builds the page from `content.js`. |
| `styles.css` | The look. |
| `assets/photos/`, `assets/videos/`, `assets/bg/` | Wall photos and shayaris, wall videos (+ `-poster.jpg`), section background photos. |
| `tools/` | Helper scripts (below). |

## Common changes

**Add photos or videos to the Her Cuteness wall.** One command face-centres and crops each photo to the right frame shape, copies videos and makes their poster, adds them to `content.js` and bumps the cache version:

```sh
python3 tools/add_media.py wall    ~/Downloads/IMG_1.JPG ~/Downloads/clip.MP4
python3 tools/add_media.py shayari ~/Downloads/new-shayari.png
```

(Needs `pip3 install pillow`; face detection uses macOS built-ins.)

**Edit by hand.** In `content.js`, media lists take plain file names: photos are looked up in `assets/photos/`, `.mp4` files in `assets/videos/`. Square photos hang in round frames, 4:5 photos in rectangular ones. For a caption, use `{ src: "cute-40.jpg", caption: "Diwali 🪔" }`.

**Other edits, all in `content.js`:**
- **Add a special date:** add an entry to `specialDates` (`icon`, `title`, `date`, `story`).
- **A Coming Soon moment happened:** in `happyMoments`, remove `comingSoon` and add `photo`, `date` and `text`.
- **Change the song:** set `music.youtubeId` (the part after `watch?v=`). Add `start` / `end` in seconds to loop just one part.
- **Rename a section or its menu link:** edit `sections`.
- **Hide a section:** empty its list (`[]`). The section and its menu link disappear.

**After any edit, run** `python3 tools/bump_version.py` (the add tool does this for you) so phones don't keep showing a cached version. Then preview with `python3 -m http.server` and open http://localhost:8000.

## Publish for free (GitHub Pages)

1. Create a public GitHub repository and push these files.
2. Go to **Settings → Pages → Source: Deploy from a branch → `main` / root**.
3. Your site will be live at `https://<username>.github.io/<repo>/`.

## License

MIT. Feel free to fork it and make one for your own love ❤️

## Photo credits

Opening and intro backgrounds are from [Unsplash](https://unsplash.com) (free to use under the [Unsplash License](https://unsplash.com/license)):
- `assets/bg/hero.jpg`, `assets/bg/hero-mobile.jpg`: Unsplash image `photo-1506905925346-21bda4d32df4`
- `assets/bg/night.jpg`: Unsplash image `photo-1519681393784-d120267933ba`
- `assets/bg/forest.jpg`: Unsplash image `photo-1464822759023-fed622ff2c3b`
- `assets/bg/calm.jpg`: Unsplash image `photo-1483728642387-6c3bdd6c93e5`
- `assets/bg/snow.jpg`: Unsplash image `photo-1454496522488-7a8e488e8606`
- `assets/bg/sunset.jpg`: Unsplash image `photo-1490791539531-102a1e0beb7b`
