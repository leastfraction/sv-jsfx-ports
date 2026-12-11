/* svofficial_flanger.c: standalone copy of svofficial.c (taken 2026-12-11) with module "flanger" -> "Flanger"; `speed bpm tpl` (before the first
   line) and `speed T bpm tpl` set the song BPM / speed through the 0x1F / 0x0F pattern effects. */
/* Renders a svref spec through the OFFICIAL prebuilt SunVox library binary
   (sunvox_lib/linux/lib_x86_64/sunvox.so) via its public C API, for cross-checking svref.
   Generator: module -> Output.  Filter: Input -> Filter -> Output (sv_audio_callback2).
   Events are sent between sv_audio_callback() calls, so they land on chunk starts.
   usage: svofficial spec  (same spec format as svref; 'preroll N' adds N silent frames first) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <dlfcn.h>
#include <unistd.h>
#define SUNVOX_MAIN
#include "../../sunvox_lib/sunvox_lib/sunvox_lib/headers/sunvox.h"
static int g_mod;
/* sv_set_module_ctl_value() always round-trips through the 0..0x8000 event scale with truncation, so e.g.
   Filter Freq 2000 lands on 1999. Send the raw controller event with the smallest scaled value that the engine
   (psynth_set_ctl: real = min + ((max-min)*v >> 15)) maps to the exact target. */
static void setctl(int ctl, int v)
{
    int mn = sv_get_module_ctl_min(0, g_mod, ctl, 0), mx = sv_get_module_ctl_max(0, g_mod, ctl, 0);
    int type = sv_get_module_ctl_type(0, g_mod, ctl);
    long s = v;
    if (type == 0 && mx != mn) { s = ((long)(v - mn) * 0x8000 + (mx - mn) - 1) / (mx - mn); if (s < 0) s = 0; if (s > 0x8000) s = 0x8000; }
    sv_send_event(0, 15, 0, 0, g_mod + 1, (ctl + 1) << 8, (int)s);
}
typedef struct { int t, order; char k[16]; int a, b, c, d; int n; char path[1024]; } Ev;
static int cmp(const void* x, const void* y) { const Ev *a = x, *b = y; return a->t != b->t ? a->t - b->t : a->order - b->order; }
int main(int argc, char** argv)
{
    char module[64] = "generator", inpath[1024] = "", outpath[1024] = "";
    int srate = 44100, frames = 44100, block = 256, preroll = 0, settle_ms = 0, bpm_req = 0, tpl_req = 0;
    Ev* ev = calloc(100000, sizeof(Ev)); int n = 0;
    FILE* f = fopen(argv[1], "r"); char line[1024];
    while (fgets(line, sizeof line, f)) {
        char k[64] = ""; if (sscanf(line, "%63s", k) != 1 || k[0] == '#') continue;
        if (!strcmp(k, "module")) sscanf(line, "%*s %63s", module);
        else if (!strcmp(k, "srate")) sscanf(line, "%*s %d", &srate);
        else if (!strcmp(k, "frames")) sscanf(line, "%*s %d", &frames);
        else if (!strcmp(k, "block")) sscanf(line, "%*s %d", &block);
        else if (!strcmp(k, "input")) sscanf(line, "%*s %1023s", inpath);
        else if (!strcmp(k, "output")) sscanf(line, "%*s %1023s", outpath);
        else if (!strcmp(k, "preroll")) sscanf(line, "%*s %d", &preroll);
        else if (!strcmp(k, "settle")) sscanf(line, "%*s %d", &settle_ms);
        else if (!strcmp(k, "speed")) sscanf(line, "%*s %d %d", &bpm_req, &tpl_req);
        else if (!strcmp(k, "curve")) { Ev* e = &ev[n]; e->order = n; strcpy(e->k, k); e->n = sscanf(line, "%*s %d %1023s", &e->t, e->path); n++; }
        else { Ev* e = &ev[n]; e->order = n; strcpy(e->k, k); e->n = sscanf(line, "%*s %d %d %d %d %d", &e->t, &e->a, &e->b, &e->c, &e->d); n++; }
    }
    fclose(f);
    qsort(ev, n, sizeof(Ev), cmp);
    if (sv_load_dll2(getenv("SUNVOX_SO") ? getenv("SUNVOX_SO") : "../../sunvox_lib/sunvox_lib/sunvox_lib/linux/lib_x86_64/sunvox.so")) { fprintf(stderr, "dll load failed\n"); return 1; }
    int ver = sv_init(0, srate, 2, SV_INIT_FLAG_NO_DEBUG_OUTPUT | SV_INIT_FLAG_OFFLINE | SV_INIT_FLAG_AUDIO_FLOAT32 | SV_INIT_FLAG_ONE_THREAD);
    if (ver < 0) { fprintf(stderr, "sv_init failed\n"); return 1; }
    fprintf(stderr, "SunVox lib %d.%d.%d, rate %d\n", (ver >> 16) & 255, (ver >> 8) & 255, ver & 255, sv_get_sample_rate());
    sv_open_slot(0);
    sv_volume(0, 256);
    const char* mtype = !strcmp(module, "flanger") ? "Flanger" : !strcmp(module, "filter") ? "Filter" : !strcmp(module, "distortion") ? "Distortion" :
                        !strcmp(module, "reverb") ? "Reverb" : !strcmp(module, "drumsynth") ? "DrumSynth" :
                        !strcmp(module, "spectravoice") ? "SpectraVoice" : !strcmp(module, "fm") ? "FM" :
                        !strcmp(module, "pitch_shifter") ? "Pitch shifter" :
                        !strcmp(module, "waveshaper") ? "WaveShaper" : "Generator";
    int useinput = inpath[0] != 0;
    sv_lock_slot(0);
    int mod = sv_new_module(0, mtype, "m", 512, 0, 0);
    int inmod = -1;
    if (useinput) { inmod = sv_new_module(0, "Input", "in", 256, 0, 0); sv_connect_module(0, inmod, mod); }
    sv_connect_module(0, mod, 0);
    sv_unlock_slot(0);
    g_mod = mod;
    sv_update_input(); /* enables the Input module's audio input (required after creating it) */
    sv_set_event_t(0, 1, 0);
    int ei = 0;
    while (ei < n && ev[ei].t < 0) {
        Ev* e = &ev[ei];
        if (!strcmp(e->k, "ctl")) { if (e->n >= 4) sv_send_event(0, 15, 0, 0, g_mod + 1, (e->a + 1) << 8, e->c); else setctl(e->a, e->b); }
        else if (!strcmp(e->k, "curve")) {
            float cbuf[256];
            FILE* cf = fopen(e->path, "rb");
            if (!cf) { perror(e->path); return 1; }
            if (fread(cbuf, 4, 256, cf) != 256) { fprintf(stderr, "short curve %s\n", e->path); return 1; }
            fclose(cf);
            if (sv_module_curve(0, g_mod, 0, cbuf, 256, 1) != (!strcmp(module, "generator") ? 32 : 256)) { fprintf(stderr, "sv_module_curve failed\n"); return 1; }
        }
        ei++;
    }
    if (bpm_req) { sv_send_event(0, 0, 0, 0, 0, 0x1F, bpm_req); sv_send_event(0, 0, 0, 0, 0, 0x0F, tpl_req); }
    if (useinput) sv_set_module_ctl_value(0, inmod, 1, 1, 0); /* Input ctl 1 Channels: 1 = stereo */
    if (useinput) {
        for (int c = 0; c < sv_get_number_of_module_ctls(0, inmod); c++)
            fprintf(stderr, "Input ctl %d %s = %d (min %d max %d)\n", c, sv_get_module_ctl_name(0, inmod, c), sv_get_module_ctl_value(0, inmod, c, 0),
                    sv_get_module_ctl_min(0, inmod, c, 0), sv_get_module_ctl_max(0, inmod, c, 0));
    }
    float* in = calloc((size_t)(frames + preroll) * 2, sizeof(float));
    if (inpath[0]) { FILE* fi = fopen(inpath, "rb"); fread(in + (size_t)preroll * 2, sizeof(float), (size_t)frames * 2, fi); fclose(fi); }
    float* out = calloc((size_t)(frames + preroll) * 2, sizeof(float));
    int trk_id[16], trk_age[16] = {0}, age = 0; for (int k = 0; k < 16; k++) trk_id[k] = -1;
    int pos = 0, total = frames + preroll;
    int pending = ei > 0; /* t<0 controller events were sent before the first callback */
    while (pos < total) {
        int t = pos - preroll;
        while (ei < n && ev[ei].t <= t) {
            Ev* e = &ev[ei++];
            if (!strcmp(e->k, "ctl")) { pending = 1; if (e->n >= 4) sv_send_event(0, 15, 0, 0, g_mod + 1, (e->a + 1) << 8, e->c); else setctl(e->a, e->b); }
            else if (!strcmp(e->k, "on")) {
                /* one track per sounding note (a new note on a busy track would cut that track's note) */
                int tr = -1; for (int k = 0; k < 16; k++) if (trk_id[k] < 0) { tr = k; break; }
                if (tr < 0) { tr = 0; for (int k = 1; k < 16; k++) if (trk_age[k] < trk_age[tr]) tr = k; }
                trk_id[tr] = e->a; trk_age[tr] = ++age;
                int note = (30720 - e->b) / 256 + 1; int vel = e->c / 2 + 1; sv_send_event(0, tr, note, vel, mod + 1, 0, 0); }
            else if (!strcmp(e->k, "off")) { for (int k = 0; k < 16; k++) if (trk_id[k] == e->a) { sv_send_event(0, k, 128, 0, mod + 1, 0, 0); trk_id[k] = -1; } }
            else if (!strcmp(e->k, "alloff")) for (int tr = 0; tr < 16; tr++) { sv_send_event(0, tr, 128, 0, mod + 1, 0, 0); trk_id[tr] = -1; }
            else if (!strcmp(e->k, "curve")) {
                float cbuf[256];
                FILE* cf = fopen(e->path, "rb");
                if (!cf) { perror(e->path); return 1; }
                if (fread(cbuf, 4, 256, cf) != 256) { fprintf(stderr, "short curve %s\n", e->path); return 1; }
                fclose(cf);
                if (sv_module_curve(0, g_mod, 0, cbuf, 256, 1) != (!strcmp(module, "generator") ? 32 : 256)) { fprintf(stderr, "sv_module_curve failed\n"); return 1; }
            }
        }
        int len = block - (pos % block);
        if (ei < n && ev[ei].t - t < len && ev[ei].t > t) len = ev[ei].t - t;
        if (pos + len > total) len = total - pos;
        if (useinput) sv_audio_callback2(out + (size_t)pos * 2, len, 0, 0, 1, 2, in + (size_t)pos * 2);
        else sv_audio_callback(out + (size_t)pos * 2, len, 0, 0);
        pos += len;
        /* settle N: SpectraVoice regenerates its wavetable in a worker thread after a controller event; give it time */
        if (settle_ms && pending) { usleep(settle_ms * 1000); pending = 0; }
    }
    fprintf(stderr, "song bpm %d tpl %d\n", sv_get_song_bpm(0), sv_get_song_tpl(0));
    for (int c = 0; c < sv_get_number_of_module_ctls(0, mod); c++) fprintf(stderr, "ctl %d %s = %d\n", c, sv_get_module_ctl_name(0, mod, c), sv_get_module_ctl_value(0, mod, c, 0));
    FILE* fo = fopen(outpath, "wb"); fwrite(out + (size_t)preroll * 2, sizeof(float), (size_t)frames * 2, fo); fclose(fo);
    sv_close_slot(0); sv_deinit(); sv_unload_dll();
    return 0;
}
