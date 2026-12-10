#!/usr/bin/env bash
# Self-contained test: builds a dummy ROM tree (no real games), runs both scripts.
set -eu
HERE="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT

mkdir -p "$T/roms/snes" "$T/roms/psx" "$T/roms/n64" "$T/roms/nds" "$T/cores"
# good: random bytes of plausible size
head -c 40000  /dev/urandom > "$T/roms/snes/Example Game (Region) [!].sfc"
head -c 900000 /dev/urandom > "$T/roms/n64/Example 64.z64"
head -c 400000 /dev/urandom > "$T/roms/nds/Example DS.nds"
printf 'FILE "Example.bin" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n' > "$T/roms/psx/Example.cue"
head -c 3000000 /dev/urandom > "$T/roms/psx/Example.bin"
# bad: HTML error page saved as a ROM, empty file, tiny file, wrong extension, fake zip
printf '<!DOCTYPE html><html><body>404</body></html>' > "$T/roms/snes/Fake Download.sfc"
: > "$T/roms/snes/Empty.sfc"
head -c 100 /dev/urandom > "$T/roms/n64/Tiny.z64"
head -c 900000 /dev/urandom > "$T/roms/nds/wrong.txt"
head -c 5000 /dev/urandom > "$T/roms/snes/NotAnArchive.zip"

echo "--- validator (expect exit 1, 5 flagged)"
set +e
python3 "$HERE/scripts/rom_validate.py" "$T/roms" > "$T/out.txt"; rc=$?
set -e
cat "$T/out.txt"
[ "$rc" -eq 1 ] || { echo "FAIL: expected exit 1, got $rc"; exit 1; }
grep -q "flagged 5" "$T/out.txt" || { echo "FAIL: expected 5 flagged"; exit 1; }
grep -q "Fake Download.sfc.*html" "$T/out.txt" || { echo "FAIL: html not detected"; exit 1; }

echo "--- quarantine moves, never deletes"
set +e
python3 "$HERE/scripts/rom_validate.py" "$T/roms" --quarantine "$T/q" > /dev/null
set -e
[ -f "$T/q/snes/Fake Download.sfc" ] || { echo "FAIL: not quarantined"; exit 1; }
python3 "$HERE/scripts/rom_validate.py" "$T/roms"   # now clean -> exit 0

echo "--- playlist generator (dry run, then write)"
python3 "$HERE/scripts/gen_playlist.py" "$T/roms" --cores-dir /cores --out "$T/pl"
[ ! -e "$T/pl" ] || { echo "FAIL: dry run wrote files"; exit 1; }
python3 "$HERE/scripts/gen_playlist.py" "$T/roms" --cores-dir /cores --out "$T/pl" --write
python3 - "$T/pl" <<'PY'
import json, glob, sys
files = sorted(glob.glob(sys.argv[1] + "/*.lpl"))
assert len(files) == 4, files
snes = json.load(open([f for f in files if "Super Nintendo" in f][0]))
assert snes["version"] == "1.5"
assert [i["label"] for i in snes["items"]] == ["Example Game"], snes["items"]
psx = json.load(open([f for f in files if "PlayStation" in f][0]))
assert [i["path"].endswith(".cue") for i in psx["items"]] == [True], psx["items"]  # .bin hidden behind the cue
print("playlists OK:", len(files))
PY

echo "--- host-health (read-only)"
bash "$HERE/scripts/host-health.sh" > /dev/null && echo "host-health OK"
echo "ALL TESTS PASSED"
