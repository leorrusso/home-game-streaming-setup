# Notices

This repository contains documentation, sample configuration and helper scripts written by Leonardo Russo, released under the MIT License.

It does **not** contain source code, binaries, ROMs, ISOs, BIOS images or other copyrighted game content from anyone, and it does not relicense any upstream project. Names are used only to describe interoperability. This repository is not affiliated with or endorsed by any of the projects below.

## Legal note about games and BIOS

- Use only games and BIOS images that **you own** and that **you dumped yourself** from your own cartridges, discs and consoles.
- This repository does not host, link to, or help find ROMs, ISOs or BIOS images. Issues and pull requests that do will be closed.
- Laws about backups differ by country. You are responsible for following yours.
- The dummy files used by [tests/run_tests.sh](tests/run_tests.sh) are random bytes generated on the fly.

## Upstream projects (credit and licenses)

Check each project's own repository for the authoritative license text and current version.

| Project | Role here | License (per upstream) |
|---|---|---|
| [Sunshine](https://github.com/LizardByte/Sunshine) by LizardByte | Game-stream host | GPL-3.0 |
| [Moonlight](https://moonlight-stream.org/) (moonlight-stream) | Streaming client family; the LG webOS build is a community port, see [Moonlight TV](https://github.com/mariotaku/moonlight-tv) | GPL-3.0 |
| [webOS Homebrew Channel](https://github.com/webosbrew/webos-homebrew-channel) (webosbrew) | Installs community apps on LG webOS TVs | Apache-2.0 |
| [RetroArch / libretro](https://www.retroarch.com/) | Frontend for the emulator cores | GPL-3.0 |
| [PCSX2](https://pcsx2.net/) | PlayStation 2 emulator | GPL-3.0 |
| [Dolphin](https://dolphin-emu.org/) | GameCube / Wii emulator | GPL-2.0-or-later |
| [melonDS](https://melonds.kuribo64.net/) and the libretro melonDS DS core | Nintendo DS emulation | GPL-3.0 |
| [Jellyfin](https://jellyfin.org/) | Media server on the same host (optional context) | GPL-2.0 |
| [CasaOS](https://casaos.io/) | Home-server dashboard on the same host (optional context) | Apache-2.0 |

The libretro cores used for the other consoles (for example Nestopia, Snes9x, Genesis Plus GX, Mupen64Plus-Next, PCSX-ReARMed, mGBA) have their own licenses, some of them non-commercial; read them before redistributing anything.

The helper scripts in [scripts/](scripts/) are original work. The playlist format they write (RetroArch `.lpl`, JSON) is described by the RetroArch project; no RetroArch code is copied.
