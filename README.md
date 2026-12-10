# home-game-streaming-setup

How I turned a small, low-power Linux homelab PC into a **couch game console**: emulators run on the PC, **Sunshine** streams the picture, and **Moonlight** on a living-room TV shows it and sends the controller back. **Grok Bot**, my AI assistant, did most of the setup, keeps the library tidy, and diagnoses problems with measurements instead of guesses.

This repository documents the setup, the lessons learned and the safety rules the assistant follows, and ships small helper scripts I use (a ROM-folder validator, a RetroArch playlist generator and a read-only host health snapshot). It contains **no games, no BIOS files and no code from the upstream projects**.

> **Legal note.** Use only games and BIOS images that you own and dumped yourself from your own cartridges, discs and consoles. This repository does not provide, link to, or help find ROMs, ISOs or BIOS files, and it never will. See [NOTICE.md](NOTICE.md).

> **Credit.** [Sunshine](https://github.com/LizardByte/Sunshine), [Moonlight](https://moonlight-stream.org/), [RetroArch](https://www.retroarch.com/), [PCSX2](https://pcsx2.net/), [Dolphin](https://dolphin-emu.org/) and [melonDS](https://melonds.kuribo64.net/) (through the melonDS DS libretro core) are the work of their authors and communities. Licenses are listed in [NOTICE.md](NOTICE.md).

## What's inside

| Path | What it is |
|---|---|
| [docs/sunshine-moonlight-webos.md](docs/sunshine-moonlight-webos.md) | Sunshine on the PC, Moonlight on an LG webOS TV (Developer Mode + Homebrew Channel), pairing, controller |
| [docs/retroarch.md](docs/retroarch.md) | RetroArch (Flatpak): cores per console, folder layout, playlists |
| [docs/pcsx2.md](docs/pcsx2.md) | PCSX2 for PS2: fullscreen launch, skipping the first-run wizard, settings that matter |
| [docs/performance-tuning.md](docs/performance-tuning.md) | Measuring before tuning: CPU contention, thermals, single-channel RAM, governor, encoder |
| [docs/troubleshooting.md](docs/troubleshooting.md) | Symptom → cause → fix |
| [docs/grok-bot-operations.md](docs/grok-bot-operations.md) | How the AI assistant sets up and maintains this: workflow, safety rules, case studies |
| [agents/game-host-operator.md](agents/game-host-operator.md) | The assistant's operating profile for this host |
| [configs/](configs/) | Sanitized sample configs (Sunshine, RetroArch, PCSX2, autostart) |
| [scripts/rom_validate.py](scripts/rom_validate.py) | Flags HTML-pretending-to-be-ROM, empty, tiny, wrong-extension and broken-zip files |
| [scripts/gen_playlist.py](scripts/gen_playlist.py) | Builds RetroArch playlists from per-console folders |
| [scripts/host-health.sh](scripts/host-health.sh) | Read-only snapshot: load, governor, memory, temperatures, top processes, stream service |
| [tests/run_tests.sh](tests/run_tests.sh) | Runs the scripts against a dummy tree of random bytes |
| [README.pt-BR.md](README.pt-BR.md) | Short note in Portuguese |

## Architecture

```mermaid
flowchart LR
  subgraph TV["Living-room TV (LG webOS)"]
    ML["Moonlight client<br/>(installed via Homebrew Channel)"]
    PAD["Bluetooth controller"]
  end

  subgraph HOST["Game host (Linux, Xfce, headless most of the time)"]
    SUN["Sunshine<br/>hevc_vaapi encode"]
    subgraph EMU["Emulators"]
      RA["RetroArch (Flatpak)<br/>NES, SNES, Mega Drive, N64, PS1,<br/>GBA, Nintendo DS"]
      PCSX["PCSX2 (Flatpak)<br/>PS2"]
      DOL["Dolphin (Flatpak)<br/>GameCube / Wii"]
    end
    ROMS[("Data HDD<br/>one folder per console")]
    JF["Jellyfin media server<br/>(same machine, optional)"]
  end

  subgraph GB["Grok Bot (AI assistant)"]
    OPS["Operator agent<br/>read-only checks first,<br/>changes with approval"]
    TOOLS["scripts/<br/>rom_validate, gen_playlist, host-health"]
  end

  PAD -- Bluetooth --> ML
  ML <-- "video + audio / input<br/>(home network)" --> SUN
  SUN -- "launches apps" --> RA
  SUN -- "launches apps" --> PCSX
  ROMS --> RA
  ROMS --> PCSX
  ROMS --> DOL
  OPS -- "remote shell (key auth)" --> HOST
  OPS --> TOOLS
```

- **Games run on the host.** The TV only decodes video and sends buttons, so a cheap TV and a modest PC are enough for 8/16/32-bit systems and PS2.
- **Sunshine is the launcher.** Each emulator is a Sunshine "application", so choosing it in Moonlight starts it fullscreen on the host.
- **The assistant works remotely and carefully.** It inspects first, explains what it will change, and asks before touching services, firewall, drivers or power settings.

## Hardware (the point is that it is modest)

| Part | Detail |
|---|---|
| Board | A320M micro-ATX |
| CPU / GPU | 4-core, 4-thread Ryzen APU with Vega graphics (used for VAAPI video encoding) |
| RAM | One 8 GB DDR4 stick, so **single channel** |
| Storage | One SSD for the OS, one 3.5" HDD for games and media |
| OS | Ubuntu 24.04 with an Xfce desktop; CasaOS for self-hosted apps such as Jellyfin |
| TV | LG webOS TV (2022 model line), controller over Bluetooth |

## Quick start

1. Install Sunshine on the host and create the web-UI admin account yourself: [docs/sunshine-moonlight-webos.md](docs/sunshine-moonlight-webos.md).
2. Install the emulators from Flathub and lay out the folders: [docs/retroarch.md](docs/retroarch.md), [docs/pcsx2.md](docs/pcsx2.md).
3. Put games **you own** in per-console folders, then validate and index them:

```bash
python3 scripts/rom_validate.py ~/Games/ROMs
python3 scripts/gen_playlist.py ~/Games/ROMs \
  --cores-dir ~/.var/app/org.libretro.RetroArch/config/retroarch/cores \
  --out ~/.var/app/org.libretro.RetroArch/config/retroarch/playlists          # dry run
# add --write to save; existing playlists are backed up as .bak
```

4. Try the scripts on dummy data (no real games needed):

```bash
bash tests/run_tests.sh
```

## Lessons learned (short)

- **Validate downloads.** Files that were really HTML error pages were mistaken for games. The validator catches this before an emulator does. See [docs/troubleshooting.md](docs/troubleshooting.md).
- **Measure before blaming heat.** A laggy PS2 game had dried-out thermal paste *and* CPU contention. After the paste was fixed the lag remained, and measurements showed contention, not heat. See [docs/performance-tuning.md](docs/performance-tuning.md).
- **Never restart the display manager remotely.** It kills the graphical session that Sunshine and the emulators live in. Reboot with approval instead.
- **Keep secrets out of the assistant's output.** Admin passwords, pairing PINs and tokens are never printed or stored in docs. See [docs/grok-bot-operations.md](docs/grok-bot-operations.md).

## License

The files in this repository are MIT licensed, copyright (c) 2026 Leonardo Russo. See [LICENSE](LICENSE). The upstream projects keep their own licenses and are not distributed here. See [NOTICE.md](NOTICE.md).
