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

# The books on the shelf, in order. A story goes in the first section whose
# rule matches: "title_has" checks the story title, "album" the album tag.
SECTIONS = [
    {"title": "Curious George", "color": "#E5533D", "title_has": ["curious george"]},
    {"title": "Winnie the Pooh", "color": "#F2A93B", "album": ["Winnie-the-Pooh"]},
    {"title": "Faith", "color": "#6AA9E9", "title_has": ["when god made you", "scripture blessings"]},
]
FALLBACK = {"title": "More stories", "color": "#8B7CF6"}

# Reader for albums whose files don't carry an artist tag.
ALBUM_READERS = {"Stories from Mark and Judy": "Mark & Judy"}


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


def find_art(name):
    for ext in ("jpg", "jpeg", "png", "webp"):
        p = ART / f"{name}.{ext}"
        if p.exists():
            return p.relative_to(ROOT).as_posix()
    return None


def section_for(title, album):
    for s in SECTIONS:
        if any(k in title.lower() for k in s.get("title_has", [])) or album in s.get("album", []):
            return s
    return FALLBACK


def main():
    sections = {}
    for mp3 in sorted(RECORDINGS.glob("*.mp3")):
        duration, tags = probe(mp3)
        album = tags.get("album", "")
        title = tags.get("title", mp3.stem)
        artist = tags.get("artist", "")
        comment = tags.get("comment", "")
        sec = section_for(title, album)
        story = {
            "id": slug(f"{album}-{title}"),
            "title": title,
            "track": int(tags.get("track", "0").split("/")[0] or 0),
            "album": album,
            "reader": re.sub(r"\s*\(AI voice\)", "", artist) or ALBUM_READERS.get(album, ""),
            "aiVoice": "ai voice" in artist.lower() or "ai clone" in comment.lower(),
            "note": comment,
            "duration": round(duration, 2),
            "file": mp3.relative_to(ROOT).as_posix(),
            "art": find_art(slug(title)),
        }
        sections.setdefault(sec["title"], {
            "id": slug(sec["title"]),
            "title": sec["title"],
            "color": sec["color"],
            "art": find_art(slug(sec["title"])),
            "stories": [],
        })["stories"].append(story)

    order = [s["title"] for s in SECTIONS] + [FALLBACK["title"]]
    result = [sections[t] for t in order if t in sections]
    for s in result:
        s["stories"].sort(key=lambda x: (x["track"], x["title"]))
        s["readers"] = list(dict.fromkeys(x["reader"] for x in s["stories"] if x["reader"]))

    out = ROOT / "stories.json"
    out.write_text(json.dumps({"sections": result}, indent=2) + "\n")
    for s in result:
        print(f"{s['title']}: {len(s['stories'])} stories, read by {', '.join(s['readers'])}")


if __name__ == "__main__":
    main()
