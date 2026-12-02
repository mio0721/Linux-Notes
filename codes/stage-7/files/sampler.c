#define _POSIX_C_SOURCE 200809L
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <time.h>
#include <unistd.h>

#define MAX_LOG_BYTES (1024 * 1024)
static volatile sig_atomic_t running = 1;

static void stop_sampling(int signo)
{
    (void)signo;
    running = 0;
}

static long long monotonic_ms(void)
{
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t) < 0) return -1;
    return (long long)t.tv_sec * 1000 + t.tv_nsec / 1000000;
}

static int sync_fd(int fd)
{
    int rc;
    do { rc = fsync(fd); } while (rc < 0 && errno == EINTR);
    return rc;
}

static int sync_parent(const char *path)
{
    char parent[4096];
    if (strlen(path) >= sizeof(parent)) { errno = ENAMETOOLONG; return -1; }
    strcpy(parent, path);
    char *slash = strrchr(parent, '/');
    if (!slash) strcpy(parent, ".");
    else if (slash == parent) parent[1] = '\0';
    else *slash = '\0';
    int fd = open(parent, O_RDONLY | O_DIRECTORY | O_CLOEXEC);
    if (fd < 0) return -1;
    int rc = sync_fd(fd);
    int saved = errno;
    if (close(fd) < 0 && rc == 0) return -1;
    errno = saved;
    return rc;
}

static int append_record(const char *path, const char *record, size_t len)
{
    int fd = open(path, O_WRONLY | O_CREAT | O_APPEND | O_CLOEXEC | O_NOFOLLOW, 0640);
    if (fd < 0) { perror("open log"); return 3; }
    struct stat st;
    if (fstat(fd, &st) < 0) { perror("stat log"); close(fd); return 4; }
    if (!S_ISREG(st.st_mode)) {
        fprintf(stderr, "log must be a regular file\n"); close(fd); return 4;
    }
    if (st.st_size > MAX_LOG_BYTES - (off_t)len) {
        fprintf(stderr, "log limit reached (1 MiB); archive before restart\n");
        close(fd); return 5;
    }
    size_t done = 0;
    while (done < len) {
        ssize_t n = write(fd, record + done, len - done);
        if (n < 0 && errno == EINTR) continue;
        if (n <= 0) {
            if (n == 0) errno = EIO;
            perror("write log"); close(fd); return 4;
        }
        done += (size_t)n;
    }
    if (sync_fd(fd) < 0) { perror("sync log"); close(fd); return 4; }
    if (close(fd) < 0) { perror("close log"); return 4; }
    if (sync_parent(path) < 0) { perror("sync parent"); return 4; }
    return 0;
}

int main(int argc, char **argv)
{
    if (argc == 1) { puts("count=3 average=22.0 source=sim version=2"); return 0; }
    if (argc != 3 || (strcmp(argv[1], "--once") && strcmp(argv[1], "--loop"))) {
        fprintf(stderr, "usage: sampler [--once LOGFILE | --loop LOGFILE]\n");
        return 2;
    }
    int once = strcmp(argv[1], "--once") == 0;
    char boot[80];
    FILE *fp = fopen("/proc/sys/kernel/random/boot_id", "r");
    if (!fp) { perror("read boot id"); return 6; }
    if (!fgets(boot, sizeof(boot), fp)) { fclose(fp); return 6; }
    fclose(fp);
    boot[strcspn(boot, "\r\n")] = '\0';
    long long start = monotonic_ms();
    if (start < 0) { perror("clock"); return 6; }
    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_handler = stop_sampling;
    sigemptyset(&sa.sa_mask);
    if (sigaction(SIGTERM, &sa, NULL) < 0 || sigaction(SIGINT, &sa, NULL) < 0) {
        perror("signal setup"); return 6;
    }
    unsigned long seq = 0;
    while (running) {
        char line[320];
        long long now = monotonic_ms();
        if (now < 0) { perror("clock"); return 6; }
        int n = snprintf(line, sizeof(line),
            "run=%s:%ld:%lld seq=%lu mono_ms=%lld average=22.0 source=sim\n",
            boot, (long)getpid(), start, seq, now);
        if (n < 0 || (size_t)n >= sizeof(line)) return 6;
        int rc = append_record(argv[2], line, (size_t)n);
        if (rc) return rc;
        if (once) { printf("committed seq=%lu\n", seq); return 0; }
        ++seq;
        struct timespec delay = {5, 0};
        while (running && nanosleep(&delay, &delay) < 0) {
            if (errno != EINTR) { perror("sleep"); return 6; }
        }
    }
    return 0;
}
