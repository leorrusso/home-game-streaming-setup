# Troubleshooting

Symptom → likely cause → what to do. Anything that changes the system is proposed first and applied only with the owner's approval.

## Streaming

| Symptom | Likely cause | What to do |
|---|---|---|
| TV does not find the host | Sunshine not running (for example after an unclean power-off), or address changed | Check the user service is active; reserve a fixed address for the host in the router |
| Pairing PIN is rejected | PIN expired or typed into the wrong place | Start pairing again on the TV; enter the PIN in Sunshine's web UI *PIN* tab. Never share PINs in chat |
| Black screen after choosing an app | Desktop session not logged in, or Flatpak app failed to start | Make sure the desktop is logged in; run the app's launch command in a terminal on the host to read the error |
| Web UI complains about the origin | The address you use is not in the allowed-origins list | Add it to the allowed origins in `sunshine.conf` ([sample](../configs/sunshine.conf.sample)) and restart *only the Sunshine user service* |
| No sound | Wrong default audio sink | Check the default sink with `pactl info`; set the right one in the desktop sound settings |
| Controller buttons swapped | Mapping differs per emulator | Fix it in the emulator, not on the TV |
| Stutter, load high | CPU contention | [docs/performance-tuning.md](performance-tuning.md) |
| Random shutdown under load | Overheating, or a loose power connector | Check temperatures and cabling |

## Emulators

| Symptom | Likely cause | What to do |
|---|---|---|
| A "ROM" will not load, or the emulator ignores it | The file is not a game: an HTML error page saved with a ROM extension, an empty or truncated file, or a broken zip | Run [scripts/rom_validate.py](../scripts/rom_validate.py); re-dump your own copy |
| RetroArch "Failed to load content" for DS | Older core, missing system files, or bad file | Use the newer melonDS DS core; provide system files from your own console |
| PCSX2 opens a setup wizard every time | `SetupWizardIncomplete` is not `false` | See [docs/pcsx2.md](pcsx2.md); edit the ini with PCSX2 closed |
| PCSX2 says no BIOS | BIOS folder empty or not selected | Dump your own BIOS and select it in Settings → BIOS |
| Games missing from RetroArch menu | Playlist not generated or RetroArch rewrote it on exit | Close RetroArch, run [scripts/gen_playlist.py](../scripts/gen_playlist.py) with `--write` |

## The fake-ROM incident

Several files downloaded as "ROMs" turned out to be small **HTML pages** (a website error or consent page saved under a ROM name). The assistant spotted that they started with `<!DOCTYPE html>` and were far smaller than any real cartridge, told the owner, and removed those files. That became [scripts/rom_validate.py](../scripts/rom_validate.py), which now flags such files and can move them to a quarantine folder instead of deleting.

Takeaway: a file with the right extension and the right name proves nothing. Validate content (header and size) and only use dumps you made yourself.

## Safety rules for fixes

- **Never restart the display manager or the desktop session remotely.** It closes everything graphical, including the stream and the emulators. Prefer restarting only the Sunshine user service, and warn first. If a full reset is needed, reboot with approval.
- **Do not print secrets** while debugging: the Sunshine credentials file and state file, pairing PINs, tokens, MAC addresses. Share the *keys* of a config, not values.
- **Take a copy** (`file.bak`) before editing a config, and edit emulator configs while the emulator is closed.
