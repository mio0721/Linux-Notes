#!/bin/sh
# Ubuntu host. One QEMU at a time for a given data image.
set -eu
if [ "$#" -lt 2 ] || [ "$#" -gt 3 ]; then
    echo "usage: sh boot.sh OUTPUT_DIR DATA_IMAGE [ext4|squashfs]" >&2
    exit 2
fi
out=$1
data=$2
fs=${3:-ext4}
case "$fs" in
    ext4) root="$out/images/rootfs.ext4" ;;
    squashfs) root="$out/images/rootfs.squashfs" ;;
    *) echo "unsupported root filesystem: $fs" >&2; exit 2 ;;
esac
test -r "$out/images/Image"
test -r "$root"
test -f "$data"
exec qemu-system-aarch64     -M virt -cpu cortex-a53 -m 512 -nographic     -kernel "$out/images/Image"     -append "rootwait root=/dev/vda ro rootfstype=$fs console=ttyAMA0"     -drive "file=$root,if=none,format=raw,readonly=on,id=rootdisk"     -device virtio-blk-device,drive=rootdisk     -drive "file=$data,if=none,format=raw,id=datadisk"     -device virtio-blk-device,drive=datadisk     -net none
