# PCSX2 (PlayStation 2)

Installed from Flathub as `net.pcsx2.PCSX2` (v2.8.2 here). PS2 is the heaviest system in this setup and the one that shows the host's limits.

## BIOS

PCSX2 needs a PS2 BIOS **dumped from your own console**. Put it in PCSX2's BIOS folder (Settings → BIOS) and select it. This repository has none and will not link to any.

## Fullscreen launch, no wizard

Two settings in `PCSX2.ini` made it behave like a console from Sunshine ([configs/PCSX2-excerpt.ini](../configs/PCSX2-excerpt.ini)):

```ini
[UI]
SetupWizardIncomplete = false   ; skip the first-run wizard
StartFullscreen = true
```

and the game folder is registered under `[GameList] RecursivePaths`, so the game list is populated at start. The Sunshine app starts it in Big Picture mode (`-bigpicture -fullscreen`), which is controller-friendly.

Edit `PCSX2.ini` **while PCSX2 is closed**, otherwise it is overwritten on exit. Keep a copy first.

## Settings that matter on a small APU

Verified values on this host (all other options are defaults):

| Setting | Value | Why |
|---|---|---|
| Renderer | Automatic (`-1`) | Picks Vulkan/OpenGL for the GPU |
| Upscale multiplier | 1x (native) | Vega graphics is the bottleneck; native is the safe default |
| MTVU (`vuThread`) | on | Offloads VU work to another core; helps on 4 cores, but uses a core |
| EE cycle rate / skip | 0 / 0 | Underclocking hacks off unless a game needs them |
| Fast boot | on | Skips the BIOS animation |
| Widescreen patches / cheats | off | Fewer surprises |
| Vsync in PCSX2 | off | Pacing is handled by the stream |

Per-game fixes belong in PCSX2's per-game settings, not the global ini.

## Heat

PS2 emulation keeps all cores busy for hours. On this host a game once held the CPU above 90 °C for about 100 minutes with a peak of 104 °C, and the machine shut itself off. The cause was dried-out thermal paste under a stock cooler. See [docs/performance-tuning.md](performance-tuning.md) and the case study in [docs/grok-bot-operations.md](grok-bot-operations.md).
