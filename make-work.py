#!/usr/bin/env python3
"""Turn the stills in work/<project>/ into the carousel on the site.

For every project folder in work/, this takes the JPG/PNG/WebP/HEIC stills (not anything inside a raw/
subfolder), makes a 900 px web copy of each in assets/work/<project>/, and writes work.json, which the
page reads. Each card's caption is the project name from that folder's notes.txt, and its subtitle is the
client and date.

Run it after adding or removing stills:   python3 make-work.py
Then:                                     ./build.sh   (and commit + push to update the live site)
"""
import json
import pathlib
import shutil
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent
WORK = ROOT / "work"
OUT = ROOT / "assets" / "work"
STILLS = {".jpg", ".jpeg", ".png", ".webp", ".heic"}


def notes(folder):
    """Read 'key: value' lines from notes.txt."""
    data = {}
    path = folder / "notes.txt"
    if path.exists():
        for line in path.read_text(errors="ignore").splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                data[key.strip().lower()] = value.strip()
    return data


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    items = []
    for folder in sorted(p for p in WORK.iterdir() if p.is_dir()) if WORK.exists() else []:
        info = notes(folder)
        title = info.get("project name") or folder.name.replace("-", " ")
        client = info.get("client (or \"personal\")") or info.get("client") or ""
        date = info.get("date") or ""
        subtitle = " · ".join(x for x in (client, date) if x)
        stills = sorted(p for p in folder.iterdir() if p.suffix.lower() in STILLS and p.is_file())
        for n, still in enumerate(stills, 1):
            dest = OUT / folder.name / f"{n:02d}.jpg"
            dest.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "80", "-Z", "900",
                            str(still), "--out", str(dest)], check=True, capture_output=True)
            items.append({"src": dest.relative_to(ROOT).as_posix(), "title": title, "subtitle": subtitle})
    (ROOT / "work.json").write_text(json.dumps(items, indent=1) + "\n")
    print(f"{len(items)} stills from {len({i['title'] for i in items})} projects -> work.json")
    if len(items) < 3:
        print("The work section stays hidden until there are at least 3 stills.")


if __name__ == "__main__":
    main()
