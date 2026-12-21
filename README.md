# Story Shelf

A mobile story picker for family-read kids' stories. Tap a tile to play. Audio keeps going with the screen locked and shows up in CarPlay's Now Playing and on the lock screen.

## Run it

```bash
node scripts/serve.mjs            # http://127.0.0.1:5173
node scripts/serve.mjs --lan      # reachable from your phone on the same Wi-Fi
```

## Add or change stories

1. Drop MP3s into `recordings/` (tag them with title, album and track number).
2. `python3 scripts/build_manifest.py` to rebuild `stories.json`.
3. Optional cover art: put `art/<story-title-slug>.jpg` or `art/<album-slug>.jpg` (e.g. `art/pooh-and-the-bees.jpg`, `art/winnie-the-pooh.jpg`). Without art, a cover is drawn automatically.

Album readers and colors live at the top of `scripts/build_manifest.py`.

## What it remembers (per device)

Where you stopped in each story, which ones were heard, and the "Keep playing" setting.
