#!/bin/sh
# Ubuntu host. A private LOCAL archive; does not flash media or upload files.
set -eu
if [ "$#" -ne 3 ]; then
    echo 'usage: sh collect-release.sh OUTPUT_DIR EXTERNAL_TREE NEW_RELEASE_DIR' >&2
    exit 2
fi
OUT=$(realpath -e "$1")
EXT=$(realpath -e "$2")
DEST=$(realpath -m "$3")
case "$DEST" in
    "$EXT"|"$EXT"/*|"$OUT"|"$OUT"/*)
        echo 'Release directory must be outside the input and output trees' >&2
        exit 2 ;;
esac
SCRIPT_DIR=$(CDPATH= cd "$(dirname "$0")" && pwd)
test -f "$OUT/images/sdcard.img"
test -f "$OUT/.config"
test -f "$EXT/board/rpi4_defconfig"
test -f "$SCRIPT_DIR/check-log.py"
if [ -e "$DEST" ]; then
    echo "Refusing to overwrite existing release: $DEST" >&2
    exit 1
fi
umask 077
mkdir -p "$DEST/images" "$DEST/inputs" "$DEST/records" "$DEST/tools"
cp --sparse=always "$OUT/images/sdcard.img" "$DEST/images/sdcard.img"
cp "$OUT/.config" "$DEST/inputs/buildroot-full.config"
tar -C "$EXT" -cJf "$DEST/inputs/project-private.tar.xz" .
cp "$SCRIPT_DIR/check-log.py" "$DEST/tools/check-log.py"
cat > "$DEST/records/acceptance.txt" <<'EOF'
Buildroot source: 2025.02.20 (record source archive hash separately)
Board: Raspberry Pi 4B, AArch64
Application: sampler v2, source=sim
Boot and root mount: NOT TESTED
UART: NOT TESTED
SSH authentication and host identity persistence: NOT TESTED
Sampling and restart: NOT TESTED
Log capacity policy: NOT TESTED
Process crash recovery: NOT TESTED
Normal shutdown persistence: NOT TESTED
Sudden power loss: NOT TESTED
USB/GPIO: NOT TESTED
Rebuild and redeployment: NOT TESTED
Replace each entry with evidence; creating this archive does not pass tests.
This private archive may contain credentials in configuration files.
EOF
(
    cd "$DEST"
    sha256sum images/sdcard.img inputs/buildroot-full.config \
        inputs/project-private.tar.xz tools/check-log.py > SHA256SUMS
)
printf 'Collected private local release: %s\n' "$DEST"
