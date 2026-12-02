#!/bin/sh
# Run ON the Raspberry Pi Buildroot system.
set -eu
printf '%s\n' '--- board ---'
tr -d '\000' < /proc/device-tree/model
printf '\n'
uname -m
cat /proc/1/comm
printf '%s\n' '--- root mount ---'
mount
printf '%s\n' '--- sampler ---'
/usr/bin/sampler
tail -n 3 /var/log/sampler.log
printf '%s\n' '--- memory ---'
grep -E '^(MemTotal|MemAvailable):' /proc/meminfo
printf '%s\n' '--- network ---'
ip addr show eth0
ip route
