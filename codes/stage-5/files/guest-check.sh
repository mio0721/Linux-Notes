#!/bin/sh
# Run in the guest AFTER logging in and waiting the same settling interval.
set -eu
printf '%s\n' '--- uptime ---'
cat /proc/uptime
printf '%s\n' '--- memory KiB ---'
grep -E '^(MemTotal|MemFree|MemAvailable|Buffers|Cached):' /proc/meminfo
printf '%s\n' '--- sampler ---'
/usr/bin/sampler
printf '%s\n' '--- mounts ---'
mount
printf '%s\n' '--- persistent samples ---'
tail -n 3 /data/samples.log
