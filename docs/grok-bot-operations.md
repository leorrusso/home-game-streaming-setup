# How Grok Bot sets up and maintains this

Grok Bot is my AI assistant. It works on the game host through a remote shell (key-based, no password) plus the host's own desktop tools, and reports back in chat. This page describes the workflow and the rules it follows. The matching profile is [agents/game-host-operator.md](../agents/game-host-operator.md).

## The loop

1. **Detect, read-only.** OS, GPU, RAM layout, disks, desktop session, what is already installed (`flatpak list`, `lsblk`, `systemctl --user`). No changes.
2. **Plan out loud.** It says what it will install or change and why, in plain language, and what I need to do on the TV with the remote.
3. **Ask before anything sensitive.** Firewall rules, power or suspend settings, services that start at boot, drivers, and Developer Mode on the TV all need an explicit OK.
4. **Do it, smallest change first.** Flatpaks from Flathub, a user-level service, desktop autostart, per-console folders.
5. **Verify with evidence.** Read the Sunshine log for the encoder it picked, list playlists, check the service state. "It should work" is not a result.
6. **Write it down.** Config values (keys, never secrets) and decisions go into notes like this repository.

## What it set up

| Area | What was done |
|---|---|
| Streaming | Sunshine (package) as a user service, autostart with the desktop session, apps for RetroArch and PCSX2, VAAPI encoding |
| TV client | Moonlight on LG webOS through Developer Mode + Homebrew Channel, because Steam Link was not in the TV's store |
| Emulators | RetroArch with a core per console, PCSX2 for PS2 (fullscreen, wizard skipped), Dolphin installed |
| Library | Per-console folders on the data HDD; RetroArch playlists generated for the games placed there; a DS core added |
| Media | Jellyfin on the same host (separate from the game stack) |
| Diagnostics | Temperature logging, CPU-contention analysis, a read-only health script |

## What it keeps doing

- **New games added?** Validate the folder, then regenerate playlists ([rom_validate.py](../scripts/rom_validate.py), [gen_playlist.py](../scripts/gen_playlist.py)).
- **Something is slow or hot?** Take a [host-health](../scripts/host-health.sh) snapshot, compare with the last one, then recommend. It does not guess.
- **After a power cut or reboot,** check that the stream service is active before anyone reaches for the controller.
- **Before a TV or OS update,** warn that webOS firmware updates can remove the Homebrew Channel root.

## Safety rules (what makes it trustworthy)

1. **Approval for system changes.** Firewall, services, drivers, power settings, governor and anything that restarts something: propose first, apply after an explicit yes.
2. **Never restart the display manager or desktop session remotely.** It kills the stream and open apps. Warn before even restarting the Sunshine service; reboot with approval if needed.
3. **No secrets in output.** It never prints the Sunshine admin password, the credentials or state files, pairing PINs, tokens or MAC addresses, and never asks for secrets by voice. The admin account is created by the owner.
4. **Read-only first, one change at a time, with a backup copy.**
5. **No game content.** It does not download, search for or recommend ROMs or BIOS images. It only says *where* to place files the owner provides, and validates them.
6. **Evidence before conclusions.** If the data contradicts the first theory (heat vs. CPU contention), it says so.

## Case studies

### 1. Overheating and shutdowns → thermal paste
A PS2 session held the CPU above 90 °C for about 100 minutes (peak 104 °C), and the machine had shut off the day before. Logged temperatures pointed at cooling, not software. The owner opened the case: the stock paste was dried to grey powder. New paste fixed the temperatures; a larger tower cooler is planned. A loose power connector was flagged as a second possible cause of abrupt shutdowns.

### 2. "Lag" that was not heat → CPU contention
After the paste fix a PS2 game still lagged. The assistant measured load (5.7–7.9 on 4 cores), saw emulator threads waiting about 20 % of the time for CPU, ruled out the encoder (steady ~7 Mbps, no drops) and the network, and advised: close the browser and desktop apps, add a second RAM stick for dual channel, optionally switch the governor. It did **not** change the governor on its own. See [performance-tuning.md](performance-tuning.md).

### 3. Fake ROM downloads → validator
Four downloaded "games" were HTML pages. The assistant recognized them from the first bytes and size, reported them and removed them with the owner's knowledge. The lesson became [rom_validate.py](../scripts/rom_validate.py), which moves flagged files to a quarantine folder instead of deleting.

### 4. Emulator quirks
An older Nintendo DS core refused to load content; switching to the newer "melonDS DS" core fixed it. PCSX2 kept opening its first-run wizard until the ini was edited with the emulator closed.

### 5. TV client without an app-store option
Steam Link was not available on the LG TV. The assistant guided the owner through webOS Developer Mode and the Homebrew Channel and installed the community Moonlight build, with the owner doing the on-screen steps.

## Where an AI assistant helps most (and where it should stop)

Good at: reading logs, comparing numbers, writing scripts and docs, keeping many small facts straight, and doing the repetitive part of setup. Should stop at: physical work (cooling, RAM), anything involving the owner's secrets or accounts, and any system change without a yes.
