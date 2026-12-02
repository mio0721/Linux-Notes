#!/bin/sh
# Ubuntu host. Creates a NEW stage-6 external tree only.
set -eu
S6=${1:?usage: sh prepare-project.sh STAGE6_DIRECTORY}
case "$S6" in
    /*) ;;
    *) echo "Use an absolute stage-6 directory" >&2; exit 2 ;;
esac
EXT="$S6/external"
if [ -e "$EXT" ]; then
    echo "Refusing to overwrite existing external tree: $EXT" >&2
    exit 1
fi
mkdir -p "$S6/records" "$EXT"
cat > "$EXT/external.desc" <<'STAGE6_EOF'
name: LAB
desc: Raspberry Pi 4B learning project
STAGE6_EOF
cat > "$EXT/Config.in" <<'STAGE6_EOF'
source "$BR2_EXTERNAL_LAB_PATH/package/sampler/Config.in"
STAGE6_EOF
cat > "$EXT/external.mk" <<'STAGE6_EOF'
include $(sort $(wildcard $(BR2_EXTERNAL_LAB_PATH)/package/*/*.mk))
STAGE6_EOF
mkdir -p "$EXT/package/sampler"
cat > "$EXT/package/sampler/Config.in" <<'STAGE6_EOF'
config BR2_PACKAGE_SAMPLER
	bool "sampler"
	help
	  Simulated sampling program for the learning project.
STAGE6_EOF
mkdir -p "$EXT/package/sampler"
cat > "$EXT/package/sampler/sampler.mk" <<'STAGE6_EOF'
SAMPLER_VERSION = 1.0
SAMPLER_SITE = $(BR2_EXTERNAL_LAB_PATH)/package/sampler/src
SAMPLER_SITE_METHOD = local

define SAMPLER_BUILD_CMDS
	$(TARGET_CC) $(TARGET_CFLAGS) $(@D)/sampler.c -o $(@D)/sampler $(TARGET_LDFLAGS)
endef

define SAMPLER_INSTALL_TARGET_CMDS
	$(INSTALL) -D -m 0755 $(@D)/sampler $(TARGET_DIR)/usr/bin/sampler
endef

$(eval $(generic-package))
STAGE6_EOF
mkdir -p "$EXT/package/sampler/src"
cat > "$EXT/package/sampler/src/sampler.c" <<'STAGE6_EOF'
#include <stdio.h>
#include <string.h>
#include <signal.h>
#include <unistd.h>

static volatile sig_atomic_t running = 1;
static void stop_sampling(int signo)
{
    (void)signo;
    running = 0;
}

int main(int argc, char **argv)
{
    if (argc == 1) {
        puts("count=3 average=22.0");
        return 0;
    }
    if (argc != 3 || strcmp(argv[1], "--loop") != 0) {
        fprintf(stderr, "usage: sampler [--loop LOGFILE]\n");
        return 2;
    }
    signal(SIGTERM, stop_sampling);
    signal(SIGINT, stop_sampling);
    unsigned long sequence = 0;
    while (running) {
        FILE *log = fopen(argv[2], "a");
        if (log == NULL) {
            perror("open log");
            return 3;
        }
        if (fprintf(log, "sample=%lu average=22.0\n", sequence++) < 0) {
            perror("write log");
            fclose(log);
            return 4;
        }
        if (fclose(log) != 0) {
            perror("close log");
            return 4;
        }
        if (running) sleep(5);
    }
    return 0;
}
STAGE6_EOF
mkdir -p "$EXT/board/overlay/etc/init.d"
cat > "$EXT/board/overlay/etc/init.d/S99sampler" <<'STAGE6_EOF'
#!/bin/sh
PIDFILE=/var/run/sampler.pid
PROGRAM=/usr/bin/sampler
LOG=/var/log/sampler.log
case "$1" in
    start)
        mkdir -p /var/run "$(dirname "$LOG")"
        start-stop-daemon -S -b -m -p "$PIDFILE" -x "$PROGRAM" -- --loop "$LOG"
        ;;
    stop)
        start-stop-daemon -K -p "$PIDFILE" -x "$PROGRAM"
        status=$?
        if [ "$status" -eq 0 ]; then rm -f "$PIDFILE"; fi
        exit "$status"
        ;;
    restart)
        "$0" stop || exit $?
        sleep 1
        "$0" start
        ;;
    *) echo "usage: $0 {start|stop|restart}" >&2; exit 2 ;;
esac
STAGE6_EOF
mkdir -p "$EXT/board/overlay/etc/default"
cat > "$EXT/board/overlay/etc/default/dropbear" <<'STAGE6_EOF'
DROPBEAR_ARGS="-s"
STAGE6_EOF
chmod 755 "$EXT/board/overlay/etc/init.d/S99sampler"
printf 'Prepared %s\n' "$EXT"
