#!/usr/bin/env python3
"""Generate RetroArch playlists (.lpl) from per-console ROM folders.

RetroArch playlists are JSON files (format version 1.5). This script writes
one playlist per console, so games show up under "Playlists" in the menu
without running the slow "Scan Directory" flow with a controller.

Dry run by default: it prints what it would write. Add --write to save files.
An existing playlist is only replaced when you pass --write, and a ".bak"
copy is kept.

Usage:
  gen_playlist.py ROMS_DIR --cores-dir CORES_DIR --out PLAYLISTS_DIR [--write]

ROMS_DIR has one sub-folder per console (nes, snes, megadrive, n64, psx, gba, nds).
CORES_DIR is RetroArch's cores folder (the *_libretro.so files). Paths are
written exactly as given, so pass the paths as RetroArch sees them (for a
Flatpak install, that is the sandbox path).
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

# folder -> (playlist name, core file stem, core display name, extensions)
SYSTEMS = {
    "nes":       ("Nintendo - Nintendo Entertainment System", "nestopia",           "Nintendo - NES / Famicom (Nestopia UE)", {".nes", ".zip"}),
    "snes":      ("Nintendo - Super Nintendo Entertainment System", "snes9x",       "Nintendo - SNES / SFC (Snes9x - Current)", {".sfc", ".smc", ".zip"}),
    "megadrive": ("Sega - Mega Drive - Genesis", "genesis_plus_gx",                 "Sega - MS/GG/MD/CD (Genesis Plus GX)", {".md", ".gen", ".bin", ".smd", ".zip"}),
    "n64":       ("Nintendo - Nintendo 64", "mupen64plus_next",                     "Nintendo - Nintendo 64 (Mupen64Plus-Next)", {".z64", ".n64", ".v64", ".zip"}),
    "psx":       ("Sony - PlayStation", "pcsx_rearmed",                             "Sony - PlayStation (PCSX-ReARMed)", {".cue", ".chd", ".pbp", ".m3u", ".iso"}),
    "gba":       ("Nintendo - Game Boy Advance", "mgba",                            "Nintendo - Game Boy Advance (mGBA)", {".gba", ".zip"}),
    "nds":       ("Nintendo - Nintendo DS", "melondsds",                            "Nintendo - DS (melonDS DS)", {".nds", ".zip"}),
}

TAGS = re.compile(r"\s*[\(\[][^\)\]]*[\)\]]")


def label_for(path: Path) -> str:
    """'Some Game (Region) [!].ext' -> 'Some Game'."""
    name = TAGS.sub("", path.stem).strip()
    return name or path.stem


def build(console: str, rom_dir: Path, cores_dir: Path):
    pl_name, core_stem, core_name, exts = SYSTEMS[console]
    core_path = str(cores_dir / (core_stem + "_libretro.so"))
    files = sorted(p for p in rom_dir.iterdir() if p.is_file() and p.suffix.lower() in exts)
    # For disc games, a .cue/.m3u hides its .bin tracks; keep only the sheet.
    if console == "psx":
        sheets = [p for p in files if p.suffix.lower() in {".cue", ".m3u", ".chd", ".pbp"}]
        files = sheets or files
    items = [{
        "path": str(p),
        "label": label_for(p),
        "core_path": core_path,
        "core_name": core_stem,
        "crc32": "DETECT",
        "db_name": pl_name + ".lpl",
    } for p in files]
    return pl_name, {
        "version": "1.5",
        "default_core_path": core_path,
        "default_core_name": core_stem,
        "label_display_mode": 0,
        "right_thumbnail_mode": 0,
        "left_thumbnail_mode": 0,
        "sort_mode": 0,
        "items": items,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("roms", type=Path)
    ap.add_argument("--cores-dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args(argv)

    if not args.roms.is_dir():
        print("not a directory: %s" % args.roms, file=sys.stderr)
        return 2

    wrote = 0
    for console in SYSTEMS:
        rom_dir = args.roms / console
        if not rom_dir.is_dir():
            continue
        pl_name, data = build(console, rom_dir, args.cores_dir)
        n = len(data["items"])
        if n == 0:
            print("skip  %-10s no matching files" % console)
            continue
        target = args.out / (pl_name + ".lpl")
        print("%s %-10s %d item(s) -> %s" % ("write" if args.write else "plan ", console, n, target.name))
        if args.write:
            args.out.mkdir(parents=True, exist_ok=True)
            if target.exists():
                shutil.copy2(target, str(target) + ".bak")
            target.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            wrote += 1
    if not args.write:
        print("dry run: nothing written (add --write)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
