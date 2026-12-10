#!/usr/bin/env python3
"""Validate a per-console ROM folder tree before it reaches an emulator.

Why this exists: a "ROM" that is really an HTML error page (saved by a browser
or a bad download) looks like a game in a file manager but crashes or is
ignored by the emulator. This script flags such files.

Checks, per file:
  * html     - file starts with HTML/XML markup instead of binary game data
  * empty    - zero bytes
  * small    - smaller than the minimum plausible size for that console
  * ext      - extension not expected for that console folder
  * zip      - a .zip that is not a valid archive

It never deletes anything. Use --quarantine DIR to MOVE flagged files aside.
It does not download, identify or verify games against any database.

Usage:
  rom_validate.py ROOT [--quarantine DIR] [--json]
ROOT contains one sub-folder per console (nes, snes, megadrive, n64, psx, ...).
Exit code: 0 = all clean, 1 = something flagged, 2 = usage error.
"""
import argparse
import json
import shutil
import sys
import zipfile
from pathlib import Path

# folder name -> (allowed extensions, minimum size in bytes)
# Minimums are deliberately conservative: smaller than any real cartridge dump.
CONSOLES = {
    "nes":       ({".nes", ".zip", ".7z"},                 8 * 1024),
    "snes":      ({".sfc", ".smc", ".zip", ".7z"},         32 * 1024),
    "megadrive": ({".md", ".gen", ".bin", ".smd", ".zip", ".7z"}, 32 * 1024),
    "gba":       ({".gba", ".zip", ".7z"},                 128 * 1024),
    "n64":       ({".z64", ".n64", ".v64", ".zip", ".7z"}, 512 * 1024),
    "nds":       ({".nds", ".zip", ".7z"},                 256 * 1024),
    "psx":       ({".cue", ".bin", ".iso", ".chd", ".pbp", ".m3u", ".zip"}, 1),
    "ps2":       ({".iso", ".chd", ".cso", ".bin", ".cue", ".gz"},          1024 * 1024),
    "gamecube":  ({".iso", ".gcm", ".rvz", ".gcz", ".ciso", ".wbfs"},       1024 * 1024),
    "wii":       ({".iso", ".wbfs", ".rvz", ".gcz", ".ciso"},               1024 * 1024),
}

HTML_MARKERS = (b"<!doctype", b"<html", b"<head", b"<?xml", b"<body", b"<script")
SKIP_NAMES = {".ds_store", "thumbs.db", "desktop.ini"}


def looks_like_html(path: Path) -> bool:
    with path.open("rb") as fh:
        head = fh.read(512).lstrip(b"\xef\xbb\xbf \t\r\n").lower()
    return head.startswith(HTML_MARKERS)


def check_file(console: str, path: Path):
    exts, min_size = CONSOLES[console]
    problems = []
    size = path.stat().st_size
    ext = path.suffix.lower()
    if size == 0:
        problems.append("empty")
    elif looks_like_html(path):
        problems.append("html")
    elif ext in {".cue", ".m3u"}:
        pass  # tiny text sheets are legitimate
    elif size < min_size:
        problems.append("small")
    if ext not in exts:
        problems.append("ext")
    if ext == ".zip" and size > 0 and not zipfile.is_zipfile(path):
        problems.append("zip")
    return problems, size


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("root", type=Path)
    ap.add_argument("--quarantine", type=Path, help="move flagged files here instead of only reporting")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args(argv)

    if not args.root.is_dir():
        print("not a directory: %s" % args.root, file=sys.stderr)
        return 2

    report = []
    unknown = []
    checked = 0
    for console_dir in sorted(p for p in args.root.iterdir() if p.is_dir()):
        console = console_dir.name.lower()
        if console not in CONSOLES:
            unknown.append(console_dir.name)
            continue
        for path in sorted(console_dir.rglob("*")):
            if not path.is_file() or path.name.lower() in SKIP_NAMES:
                continue
            checked += 1
            problems, size = check_file(console, path)
            if problems:
                entry = {"console": console, "file": str(path.relative_to(args.root)),
                         "size": size, "problems": problems}
                if args.quarantine:
                    dest = args.quarantine / console
                    dest.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(path), str(dest / path.name))
                    entry["moved_to"] = str(dest / path.name)
                report.append(entry)

    if args.json:
        print(json.dumps({"checked": checked, "flagged": report, "unknown_folders": unknown}, indent=2))
    else:
        for e in report:
            moved = "  -> %s" % e["moved_to"] if "moved_to" in e else ""
            print("FLAG %-9s %-40s %9d B  [%s]%s" % (e["console"], e["file"], e["size"], ",".join(e["problems"]), moved))
        for u in unknown:
            print("note: folder %r is not a known console, skipped" % u)
        print("checked %d files, flagged %d" % (checked, len(report)))
    return 1 if report else 0


if __name__ == "__main__":
    sys.exit(main())
