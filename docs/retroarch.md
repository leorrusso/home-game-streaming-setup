# RetroArch

RetroArch is installed from Flathub (`org.libretro.RetroArch`). Flatpak keeps it sandboxed and makes updates independent from the OS.

```bash
flatpak install flathub org.libretro.RetroArch
```

Inside the sandbox, its data lives under `~/.var/app/org.libretro.RetroArch/config/retroarch/` (cores, playlists, `retroarch.cfg`, saves, states). Give the app access to the games drive with a Flatpak override, scoped to that folder only:

```bash
flatpak override --user --filesystem=/path/to/Games/ROMs:ro org.libretro.RetroArch
```

## Console → core

| Console | Core (libretro) | Folder |
|---|---|---|
| NES | Nestopia | `nes` |
| SNES | Snes9x | `snes` |
| Mega Drive / Genesis | Genesis Plus GX | `megadrive` |
| Nintendo 64 | Mupen64Plus-Next | `n64` |
| PlayStation 1 | PCSX-ReARMed (Mednafen PSX also installed) | `psx` |
| Game Boy Advance | mGBA | `gba` |
| Nintendo DS | melonDS DS (`melondsds`) | `nds` |
| GameCube / Wii | Dolphin (standalone) | `gamecube`, `wii` |
| PlayStation 2 | PCSX2 (standalone) | `ps2` |

Notes:

- **Prefer the newer "melonDS DS" core for Nintendo DS.** An older melonDS core downloaded first failed to load content; the newer one worked. Some DS cores need extra system files, which you must provide from your own console.
- Cores are installed from RetroArch's *Online Updater → Core Downloader*. Pick cores by license if you plan to share your setup.

## Folder layout

```text
Games/ROMs/
├── nes/        snes/      megadrive/   n64/
├── psx/        gba/       nds/
├── gamecube/   wii/       ps2/
```

One folder per console keeps playlists, validation and backups simple. Disc games keep their sheet (`.cue`, `.m3u`) next to the data tracks.

## Playlists

Playlists make games appear under the main menu with a controller, no scanning needed. A playlist is a JSON file in RetroArch's playlists folder; the format is version 1.5 ([configs/playlist-excerpt.lpl.json](../configs/playlist-excerpt.lpl.json)):

- `default_core_path` / `default_core_name`: the core used for the whole list.
- `items[]`: `path`, `label` (shown in the menu), `core_path`, `core_name`, `crc32` (`"DETECT"` lets RetroArch compute it), `db_name`.

[scripts/gen_playlist.py](../scripts/gen_playlist.py) builds these from the folders. It is a dry run unless you pass `--write`, and it keeps a `.bak` copy. It strips region and dump tags from labels ("Name (Region) [!]" becomes "Name") and, for PS1, lists the `.cue` sheet rather than the `.bin` tracks.

Run it again after adding games. Close RetroArch first: it rewrites playlists when it exits.

## Settings used

See [configs/retroarch-excerpt.cfg](../configs/retroarch-excerpt.cfg). Relevant choices: `gl` video driver, vsync on, threaded video off, PulseAudio, `udev` joypad driver, Ozone menu (readable on a TV). Sunshine launches it with `--fullscreen`.

## Saves

Saves and save states are in the Flatpak's `saves/` and `states/` folders. Back them up with the rest of the home folder; they are small.
