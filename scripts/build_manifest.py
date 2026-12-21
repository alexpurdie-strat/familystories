#!/usr/bin/env python3
"""Build stories.json from the MP3 tags in recordings/.

Run again whenever you add or retag recordings:
    python3 scripts/build_manifest.py
"""
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RECORDINGS = ROOT / "recordings"
ART = ROOT / "art"

# Album-level details the MP3 tags don't carry. Albums not listed here still
# show up, with a default color and no reader line.
ALBUMS = {
    "Winnie-the-Pooh": {"reader": "Colleen", "color": "#F2A93B"},
    "Stories from Mark and Judy": {"reader": "Mark & Judy", "color": "#4FB3A9"},
}
DEFAULT_COLOR = "#8B7CF6"


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration:format_tags",
         "-of", "json", str(path)],
        check=True, capture_output=True, text=True,
    ).stdout
    fmt = json.loads(out)["format"]
    tags = {k.lower(): v for k, v in fmt.get("tags", {}).items()}
    return float(fmt["duration"]), tags


def find_art(*names):
    for name in names:
        for ext in ("jpg", "jpeg", "png", "webp"):
            p = ART / f"{name}.{ext}"
            if p.exists():
                return p.relative_to(ROOT).as_posix()
    return None


def main():
    albums = {}
    for mp3 in sorted(RECORDINGS.glob("*.mp3")):
        duration, tags = probe(mp3)
        album = tags.get("album", "Other stories")
        info = ALBUMS.get(album, {})
        track = int(tags.get("track", "0").split("/")[0] or 0)
        title = tags.get("title", mp3.stem)
        artist = tags.get("artist", "")
        comment = tags.get("comment", "")
        story = {
            "id": slug(f"{album}-{track}-{title}"),
            "title": title,
            "track": track,
            "reader": artist.replace(" (AI voice)", "") or info.get("reader", ""),
            "aiVoice": "ai voice" in artist.lower() or "ai clone" in comment.lower(),
            "note": comment,
            "duration": round(duration, 2),
            "file": mp3.relative_to(ROOT).as_posix(),
            "art": find_art(slug(title)),
        }
        a = albums.setdefault(album, {
            "id": slug(album),
            "title": album,
            "reader": info.get("reader", ""),
            "color": info.get("color", DEFAULT_COLOR),
            "art": find_art(slug(album)),
            "stories": [],
        })
        a["stories"].append(story)

    for a in albums.values():
        a["stories"].sort(key=lambda s: (s["track"], s["title"]))

    out = ROOT / "stories.json"
    out.write_text(json.dumps({"albums": list(albums.values())}, indent=2) + "\n")
    total = sum(len(a["stories"]) for a in albums.values())
    print(f"Wrote {out.name}: {len(albums)} albums, {total} stories")


if __name__ == "__main__":
    main()
