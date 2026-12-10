#!/usr/bin/env bash
# Read-only health snapshot of a Linux game-streaming host.
# Changes nothing: no service restarts, no config writes, no sudo.
# Use it before and after tuning so you compare numbers, not feelings.
#
# Usage: host-health.sh
set -u

echo "== load / cores"
echo "cores: $(nproc)   loadavg: $(cut -d' ' -f1-3 /proc/loadavg)"

echo "== cpu governor"
g=/sys/devices/system/cpu/cpu0/cpufreq
[ -r "$g/scaling_governor" ] && echo "governor: $(cat $g/scaling_governor)  (available: $(cat $g/scaling_available_governors 2>/dev/null))"

echo "== memory"
free -h | sed -n '1,2p'
echo "(single channel? run: sudo dmidecode -t memory | grep -E 'Size|Locator|Speed')"

echo "== temperatures (hwmon)"
for h in /sys/class/hwmon/hwmon*; do
  [ -r "$h/name" ] || continue
  name=$(cat "$h/name")
  for t in "$h"/temp*_input; do
    [ -r "$t" ] || continue
    printf '%s %s: %s C\n' "$name" "$(basename "$t" _input)" "$(( $(cat "$t") / 1000 ))"
  done
done | head -8

echo "== top CPU consumers (lifetime average %CPU; use top/pidstat for live numbers)"
ps -eo pcpu,comm --sort=-pcpu | head -8

echo "== stream host"
if command -v systemctl >/dev/null 2>&1; then
  printf 'sunshine user service: '
  systemctl --user is-active app-dev.lizardbyte.app.Sunshine.service 2>/dev/null || echo "unknown (unit name differs?)"
fi
if [ -r "$HOME/.config/sunshine/sunshine.log" ]; then
  echo "encoder selections in the current log:"
  grep -o 'Creating encoder \[[a-z0-9_]*\]' "$HOME/.config/sunshine/sunshine.log" | sort | uniq -c
fi
