# Sunshine + Moonlight on an LG webOS TV

The host runs **Sunshine** (server). The TV runs a **Moonlight** client. Both ends sit on the same home network.

## 1. Sunshine on the host

Install the package for your distribution from the [Sunshine releases](https://github.com/LizardByte/Sunshine/releases) page and follow the [official docs](https://docs.lizardbyte.dev/projects/sunshine/). In this setup it is a **.deb package** (not a Flatpak) running as a **systemd user service**:

```bash
systemctl --user enable --now app-dev.lizardbyte.app.Sunshine.service   # unit name comes from the package
systemctl --user is-active app-dev.lizardbyte.app.Sunshine.service
```

Things to know:

- **Create the web-UI admin account yourself** (the first visit to the web UI asks for it). The assistant never creates, reads back or stores that password.
- **Autostart with the desktop session.** Sunshine needs the graphical session, so a desktop autostart entry starts the user service after login ([configs/sunshine-autostart.desktop.sample](../configs/sunshine-autostart.desktop.sample)). The unit has a short `sleep` before start so the display is ready.
- **After a reboot, check that it is really running** before asking anyone to sit on the couch. In this setup an unclean power-off once left it stopped until it was started by hand.
- Config lives in a small `sunshine.conf`. Only three keys are used here ([configs/sunshine.conf.sample](../configs/sunshine.conf.sample)): the encoder (`vaapi`), the render device and the web-UI allowed origins. Everything else is default.

## 2. Applications

Each emulator is a Sunshine application with a detached launch command, and an "undo" command that closes it when the stream ends ([configs/sunshine-apps.sample.json](../configs/sunshine-apps.sample.json)):

| App | Launch |
|---|---|
| Desktop | built-in |
| RetroArch | `flatpak run org.libretro.RetroArch --fullscreen` |
| PCSX2 (PS2) | `flatpak run net.pcsx2.PCSX2 -bigpicture -fullscreen` |

The `undo` step runs `flatpak kill <app-id>` so the emulator does not keep running (and heating the CPU) after the TV disconnects.

## 3. Video encoding

With an AMD APU the encoder is **VAAPI**. The Sunshine log shows which encoders it found and which it uses:

- H.264 and HEVC VAAPI encoders are detected; the stream uses **HEVC** (`hevc_vaapi`, 8-bit).
- **AV1** (`av1_vaapi`) and **10-bit HEVC (Main10, used for HDR)** are not supported by this GPU's VAAPI driver. The log shows "No usable encoding profile found" for them at startup. That is expected and harmless: Sunshine falls back to what works. Do not enable HDR in the client on this host.
- Screen capture uses KMS (direct from the GPU), which keeps CPU use low.
- At a typical 1080p60 session the bitrate was around 7 Mbps with no dropped frames.

## 4. Moonlight on the LG TV (webOS)

Steam Link was not available in the TV's app store, and the stock store has no Moonlight. The route that worked:

1. **Developer Mode.** Create a free LG developer account, install the *Developer Mode* app on the TV, sign in and turn Developer Mode on (the TV restarts). It needs to be renewed periodically; the app shows a countdown.
2. **Homebrew Channel.** Follow the [webosbrew](https://webostv.dev/) / [Homebrew Channel](https://github.com/webosbrew/webos-homebrew-channel) instructions for your firmware to install it.
3. **Moonlight TV.** Install the community [Moonlight TV](https://github.com/mariotaku/moonlight-tv) build from the Homebrew Channel.
4. **Pair.** In Moonlight, add the host by its address on your network. It shows a 4-digit PIN; enter that PIN in Sunshine's web UI under *PIN*. (Never paste PINs into chats or docs; they are one-time secrets.)
5. **Choose the app.** The app list comes from the Sunshine applications above.

Firmware changes can break step 2. Check the webosbrew community notes for your exact model and version *before* updating the TV.

## 5. Controller

A Bluetooth gamepad is paired with the **TV**; Moonlight forwards its input to Sunshine, which presents it to the emulators as a virtual gamepad. If buttons look swapped, fix the mapping in the emulator (RetroArch: *Settings → Input*), not on the TV.

## 6. Network

- Prefer a wired host and 5 GHz Wi-Fi (or wired) for the TV.
- Limit firewall rules to your local subnet; never forward Sunshine's ports to the internet. For use away from home, use a private VPN instead.
- Reserve a fixed address for the host in the router so the TV's saved host entry keeps working.
