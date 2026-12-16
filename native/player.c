/* Minimal local-file MP3 playback experiment. No network or account handling. */
#define _POSIX_C_SOURCE 200809L
#define MINIMP3_IMPLEMENTATION
#define MINIMP3_NO_SIMD
#include "minimp3_ex.h"
#include <errno.h>
#include <inttypes.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <sys/wait.h>

int main(int argc, char **argv) {
    int raw = argc == 3 && strcmp(argv[1], "--decode") == 0;
    if (argc != 2 && !raw) {
        fprintf(stderr, "Usage: station-player [--decode] FILE.mp3\n");
        return 2;
    }
    const char *path = argv[raw ? 2 : 1];
    struct stat st;
    if (stat(path, &st) || !S_ISREG(st.st_mode) || st.st_size <= 0 ||
        st.st_size > 64 * 1024 * 1024) {
        fprintf(stderr, "input=invalid\n");
        return 2;
    }
    mp3dec_ex_t dec = {0};
    int open_result = mp3dec_ex_open(&dec, path, MP3D_SEEK_TO_SAMPLE);
    if (open_result) {
        fprintf(stderr, "decoder_open_error=%d\n", open_result);
        return 3;
    }
    int channels = dec.info.channels, rate = dec.info.hz;
    if ((channels != 1 && channels != 2) || rate < 8000 || rate > 48000 ||
        dec.info.layer != 3 || dec.samples == 0) {
        fprintf(stderr, "format=unsupported\n");
        mp3dec_ex_close(&dec);
        return 3;
    }
    fprintf(stderr, "sample_rate=%d\nchannels=%d\n", rate, channels);
    signal(SIGPIPE, SIG_IGN);
    FILE *out = stdout;
    if (!raw) {
        char cmd[128];
        snprintf(cmd, sizeof(cmd), "aplay -q -t raw -f S16_LE -c %d -r %d", channels, rate);
        out = popen(cmd, "w");
        if (!out) {
            fprintf(stderr, "aplay_start=failed\n");
            mp3dec_ex_close(&dec);
            return 4;
        }
    }
    mp3d_sample_t samples[4096];
    uint64_t total = 0;
    int bad = 0;
    for (;;) {
        size_t n = mp3dec_ex_read(&dec, samples, sizeof(samples)/sizeof(samples[0]));
        if (!n) break;
        if (fwrite(samples, sizeof(samples[0]), n, out) != n) { bad = 1; break; }
        total += n;
    }
    int decode_error = dec.last_error;
    uint64_t expected = dec.samples;
    mp3dec_ex_close(&dec);
    if (fflush(out) != 0) bad = 1;
    int playback_ok = 1;
    if (!raw) {
        int status = pclose(out);
        playback_ok = status != -1 && WIFEXITED(status) && WEXITSTATUS(status) == 0;
        fprintf(stderr, "aplay_ok=%s\n", playback_ok ? "yes" : "no");
    }
    fprintf(stderr, "decoded_samples=%" PRIu64 "\nexpected_samples=%" PRIu64 "\n", total, expected);
    struct rusage usage;
    if (getrusage(RUSAGE_SELF, &usage) == 0)
        fprintf(stderr, "peak_rss_kib=%ld\n", usage.ru_maxrss);
    if (decode_error || bad || !playback_ok || !total || total != expected) {
        fprintf(stderr, "result=error\ndecode_error=%d\n", decode_error);
        return 5;
    }
    fprintf(stderr, "result=ok\n");
    return 0;
}
