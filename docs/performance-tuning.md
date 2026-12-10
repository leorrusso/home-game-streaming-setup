# Performance tuning

The golden rule of this setup: **measure first, change one thing, measure again.** The host is a 4-core / 4-thread APU with 8 GB of single-channel RAM, so every background process matters.

Take a snapshot before and after any change:

```bash
bash scripts/host-health.sh      # read-only: load, governor, memory, temperatures, top processes
```

## Where the time goes

A stream host does four jobs at once: run the emulator, capture the screen, encode video and run the OS. On four cores:

| Consumer | Notes |
|---|---|
| Emulator (PS2) | Several busy threads (EE, GS, VU). Wants all the cores it can get |
| Sunshine capture + encode | Hardware encode (VAAPI) is cheap on the CPU, but not free |
| Desktop apps left open | A browser, an assistant app and a media server all compete |
| Background services | Media server transcoding or library scans can spike |

## Case: laggy PS2 game after the heat was fixed

Symptoms: stutter and slowdowns in a demanding PS2 racing game over the stream.

1. **Heat first.** Temperatures had been above 90 °C for long stretches (peak 104 °C). The thermal paste was dried out. After repasting, temperatures dropped and the shutdowns stopped. **The lag stayed.**
2. **Measure again.** With the game running, load average was **5.7–7.9 on 4 cores**, and the emulator's threads spent roughly **20 % of their time waiting for a CPU**. An always-open assistant desktop app used about 0.7 core by itself.
3. **Stream ruled out.** Sunshine used `hevc_vaapi` at ~7.3 Mbps with no dropped frames, so the encoder and the network were fine.
4. **Conclusion: CPU contention, not heat.**

Fixes, cheapest first:

- Close the browser and any assistant/desktop apps while playing. (Biggest and free.)
- Pause media-server scans or transcodes during play.
- Add a **second RAM stick** to get dual channel. APU graphics and the CPU share memory bandwidth, and the single stick halves it. This is the best hardware upgrade for this machine.
- Optional: set the CPU governor to `performance` (below).
- Lower the stream resolution or bitrate in Moonlight's settings only if the stats overlay shows network or decode trouble.

## CPU governor

The host runs `conservative`, which ramps frequency slowly. Emulation load is spiky, so `performance` can remove micro-stutter at the cost of a little more heat at idle. It is a **system change**, so the assistant proposes it and waits for approval.

```bash
cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor
# temporary, until reboot (needs admin rights):
echo performance | sudo tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor
```

Make it permanent only after it proves useful (for example with `cpupower` or a small systemd unit), and re-check temperatures.

## Thermals

- Check with `scripts/host-health.sh` (reads `/sys/class/hwmon`) or `sensors`. On this CPU the sensor is `k10temp`.
- Idle was about 57 °C with the dried-out paste and the stock cooler; repasted and idle it is in the low 40s.
- Sustained 90 °C or more is the line where the assistant stops recommending long sessions and asks to inspect cooling. A larger tower cooler is the planned permanent fix.
- Dust and loose power connectors cause "mystery" shutdowns too. Rule them out physically.

## Memory

`free -h` shows about 5.7 GiB usable of the 8 GB installed (the integrated GPU reserves part of it). With a browser, a desktop assistant and the emulator running, `available` gets low and the system swaps. Check which stick layout you have before buying RAM:

```bash
sudo dmidecode -t memory | grep -E 'Size|Locator|Speed'
```

## Stream settings

- Start at 1080p / 60 fps / roughly 10–20 Mbps on wired or 5 GHz Wi-Fi. For 8/16-bit systems, lower bitrates are plenty.
- Keep HDR and 10-bit off on this GPU (not supported by its encoder).
- Use Moonlight's performance overlay to read decode time, network jitter and dropped frames before changing anything.
