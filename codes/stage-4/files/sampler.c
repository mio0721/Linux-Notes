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
