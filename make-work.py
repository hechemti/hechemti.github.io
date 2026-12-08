#!/usr/bin/env python3
"""Build the work carousel's cards: work.json plus web copies in assets/.

Two sources, videos first:
  1. work/videos.txt lists videos in /Users/hmt/work/Videos (file | title | subtitle). Each gets a
     web copy (longest side 960 px, H.264, sound kept) in assets/video/ and a poster frame for its card.
  2. Stills in work/<project>/ (JPG/PNG/WebP/HEIC, not in a raw/ subfolder) get a 900 px copy in
     assets/work/<project>/, captioned with the project name, client and date from its notes.txt.

Run it after changing either:   python3 make-work.py
Then:                           ./build.sh   (and commit + push to update the live site)
Web copies that already exist are reused, so only new videos are encoded.
"""
import json
import re
import pathlib
import shutil
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent
WORK = ROOT / "work"
VIDEO_SRC = pathlib.Path("/Users/hmt/work/Videos")
OUT_STILLS = ROOT / "assets" / "work"
OUT_VIDEO = ROOT / "assets" / "video"
STILLS = {".jpg", ".jpeg", ".png", ".webp", ".heic"}


def run(args):
    subprocess.run(args, check=True, capture_output=True)


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         check=True, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    return float(out.stdout.strip() or 0)


def videos():
    items, keep = [], set()
    listing = WORK / "videos.txt"
    if not listing.exists():
        return items, keep
    OUT_VIDEO.mkdir(parents=True, exist_ok=True)
    for line in listing.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        name, title, subtitle = (parts + ["", ""])[:3]
        src = VIDEO_SRC / name
        if not src.exists():
            print("missing, skipped:", name)
            continue
        key = re.sub(r"^instabulkdownloader\.com_\d{4}-\d\d-\d\d_\d\d-\d\d-\d\d_", "", src.stem).replace("grabfy-", "")
        mp4, jpg = OUT_VIDEO / f"{key}.mp4", OUT_VIDEO / f"{key}.jpg"
        keep.update({mp4.name, jpg.name})
        if not mp4.exists():
            print("encoding", name)
            run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", str(src),
                 "-vf", "scale='if(gt(iw,ih),min(960,iw),-2)':'if(gt(iw,ih),-2,min(960,ih))'",
                 "-c:v", "libx264", "-preset", "medium", "-crf", "27", "-pix_fmt", "yuv420p",
                 "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(mp4)])
        if not jpg.exists():
            t = round(duration(src) * 0.3, 2)
            run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", str(t), "-i", str(src),
                 "-frames:v", "1", "-vf", "scale='if(gt(iw,ih),-2,720)':'if(gt(iw,ih),720,-2)'", "-q:v", "4", str(jpg)])
        items.append({"src": jpg.relative_to(ROOT).as_posix(), "video": mp4.relative_to(ROOT).as_posix(),
                      "title": title.replace("(?)", "").strip(), "subtitle": subtitle})
    for old in OUT_VIDEO.iterdir():
        if old.name not in keep:
            old.unlink()
    return items, keep


def notes(folder):
    data = {}
    path = folder / "notes.txt"
    if path.exists():
        for line in path.read_text(errors="ignore").splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                data[key.strip().lower()] = value.strip()
    return data


def stills():
    if OUT_STILLS.exists():
        shutil.rmtree(OUT_STILLS)
    items = []
    for folder in sorted(p for p in WORK.iterdir() if p.is_dir()) if WORK.exists() else []:
        info = notes(folder)
        title = info.get("project name") or folder.name.replace("-", " ")
        client = info.get("client (or \"personal\")") or info.get("client") or ""
        subtitle = " · ".join(x for x in (client, info.get("date") or "") if x)
        for n, still in enumerate(sorted(p for p in folder.iterdir() if p.suffix.lower() in STILLS and p.is_file()), 1):
            dest = OUT_STILLS / folder.name / f"{n:02d}.jpg"
            dest.parent.mkdir(parents=True, exist_ok=True)
            run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "80", "-Z", "900", str(still), "--out", str(dest)])
            items.append({"src": dest.relative_to(ROOT).as_posix(), "title": title, "subtitle": subtitle})
    return items


def main():
    vids, _ = videos()
    pics = stills()
    items = vids + pics
    (ROOT / "work.json").write_text(json.dumps(items, indent=1) + "\n")
    print(f"{len(vids)} videos and {len(pics)} stills -> work.json")
    if len(items) < 3:
        print("The work section stays hidden until there are at least 3 cards.")


if __name__ == "__main__":
    main()
