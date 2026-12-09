/* Offline JSFX runner on WDL EEL2 (portable bytecode target).
   Extended from an earlier local EEL2 harness (harness.c, memtop.c; originals untouched).
   Runs sections in REAPER's order: imported @init + @init (with slider defaults set),
   @slider, then per block: scheduled slider changes (+@slider), MIDI queue, @block, @sample per frame.
   usage: jsfx_run <prepdir> <spec>
   spec: srate N | frames N | block N | tempo X | input f32 | output f32 |
         slider <t> <var> <value>  (t rounded down to block start) | midi <t> <b1> <b2> <b3> |
         curve <t> file.f32      (256 float32 values 0..1 written into `shape[]` as uint16, same conversion as SunVox) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "ns-eel.h"
#include "ns-eel-int.h"
#include "eel_fft.h"

typedef struct { int t; int b1, b2, b3; } MEv;
typedef struct { int t; char var[64]; double v; } SEv;
typedef struct { int t; char path[1024]; } CEv;
static MEv *mev; static int mev_n, mev_i, blk_pos, blk_len;
static CEv *cev; static int cev_n;
static long midisent;

static EEL_F NSEEL_CGEN_CALL f_midirecv(void *o, INT_PTR np, EEL_F **p)
{
  if (mev_i < mev_n && mev[mev_i].t < blk_pos + blk_len) {
    MEv *e = &mev[mev_i++];
    *p[0] = e->t - blk_pos;
    if (np >= 4) { *p[1] = e->b1; *p[2] = e->b2; *p[3] = e->b3; }
    else if (np == 3) { *p[1] = e->b1; *p[2] = e->b2 + e->b3 * 256; }
    return 1;
  }
  return 0;
}
static EEL_F NSEEL_CGEN_CALL f_midisend(void *o, INT_PTR np, EEL_F **p) { midisent++; return 0; }
static EEL_F NSEEL_CGEN_CALL stub(void *o, INT_PTR np, EEL_F **p) { return 0; }
/* the @gfx UI code lives in @init as functions (SpectraVoice): it only has to compile here, so strings and gfx_* are stubs */
static EEL_F onstr_stub(void *c, struct eelStringSegmentRec *l) { return 1; }
static EEL_F onnamed_stub(void *c, const char *n) { return 1; }

static char *slurp(const char *dir, const char *name)
{
  char path[2048]; snprintf(path, sizeof path, "%s/%s", dir, name);
  FILE *f = fopen(path, "rb"); if (!f) return calloc(1, 1);
  fseek(f, 0, 2); long n = ftell(f); fseek(f, 0, 0);
  char *b = calloc(n + 1, 1); fread(b, 1, n, f); fclose(f); return b;
}
static NSEEL_CODEHANDLE comp(NSEEL_VMCTX vm, const char *dir, const char *name, int flags)
{
  char *src = slurp(dir, name);
  NSEEL_CODEHANDLE h = NSEEL_code_compile_ex(vm, src, 0, flags);
  char *e = NSEEL_code_getcodeerror(vm);
  if (!h && e) { fprintf(stderr, "COMPILE FAIL %s: %s\n", name, e); exit(2); }
  return h;
}
static int cmpm(const void *a, const void *b) { const MEv *x = a, *y = b; return x->t != y->t ? x->t - y->t : (int)(x - y); }

static void write_curve(NSEEL_VMCTX vm, const char *path)
{
  float buf[256];
  FILE *f = fopen(path, "rb");
  if (!f) { perror(path); exit(1); }
  if (fread(buf, 4, 256, f) != 256) { fprintf(stderr, "short curve %s\n", path); exit(1); }
  fclose(f);
  EEL_F *shp = NSEEL_VM_regvar(vm, "shape");
  unsigned addr = (unsigned)(*shp + 0.5);
  int i = 0;
  while (i < 256) {
    int valid = 0;
    EEL_F *p = NSEEL_VM_getramptr(vm, addr + (unsigned)i, &valid);
    if (!p || valid <= 0) { fprintf(stderr, "curve ram at %u\n", addr + (unsigned)i); exit(1); }
    int n = valid < (256 - i) ? valid : (256 - i);
    for (int k = 0; k < n; k++) {
      float v = buf[i + k] * 65535.0f;
      if (v < 0) v = 0; if (v > 65535) v = 65535;
      p[k] = (float)(int)v; /* same as uint16_t assignment in PS_CMD_WRITE_CURVE */
    }
    i += n;
  }
}


static char dump_nm[64], dump_fn[1024]; static int dump_n;
int main(int argc, char **argv)
{
  if (argc < 3) { fprintf(stderr, "usage: jsfx_run prepdir spec\n"); return 1; }
  const char *dir = argv[1];
  int srate = 44100, frames = 44100, block = 256; double tempo = 125;
  char inpath[1024] = "", outpath[1024] = "out.f32"; int f64 = 0;
  SEv *sev = calloc(100000, sizeof(SEv)); int sev_n = 0;
  cev = calloc(1000, sizeof(CEv)); cev_n = 0;
  mev = calloc(1000000, sizeof(MEv));
  FILE *sp = fopen(argv[2], "r"); if (!sp) { perror("spec"); return 1; }
  char line[1024];
  while (fgets(line, sizeof line, sp)) {
    char k[64] = "";
    if (sscanf(line, "%63s", k) != 1 || k[0] == '#') continue;
    if (!strcmp(k, "srate")) sscanf(line, "%*s %d", &srate);
    else if (!strcmp(k, "frames")) sscanf(line, "%*s %d", &frames);
    else if (!strcmp(k, "block")) sscanf(line, "%*s %d", &block);
    else if (!strcmp(k, "tempo")) sscanf(line, "%*s %lf", &tempo);
    else if (!strcmp(k, "input")) sscanf(line, "%*s %1023s", inpath);
    else if (!strcmp(k, "output")) sscanf(line, "%*s %1023s", outpath);
    else if (!strcmp(k, "outf64")) f64 = 1;
    else if (!strcmp(k, "dump")) { sscanf(line, "%*s %63s %d %1023s", dump_nm, &dump_n, dump_fn); }
    else if (!strcmp(k, "slider")) { SEv *e = &sev[sev_n++]; sscanf(line, "%*s %d %63s %lf", &e->t, e->var, &e->v); }
    else if (!strcmp(k, "curve")) { CEv *e = &cev[cev_n++]; sscanf(line, "%*s %d %1023s", &e->t, e->path); }
    else if (!strcmp(k, "midi")) { MEv *e = &mev[mev_n++]; sscanf(line, "%*s %d %d %d %d", &e->t, &e->b1, &e->b2, &e->b3); }
  }
  fclose(sp);
  qsort(mev, mev_n, sizeof(MEv), cmpm);

  NSEEL_init();
  EEL_fft_register();
  NSEEL_addfunc_varparm("midirecv", 3, NSEEL_PProc_THIS, &f_midirecv);
  NSEEL_addfunc_varparm("midisend", 3, NSEEL_PProc_THIS, &f_midisend);
  NSEEL_addfunc_varparm("slider_automate", 1, NSEEL_PProc_THIS, &stub);
  NSEEL_addfunc_varparm("sliderchange", 1, NSEEL_PProc_THIS, &stub);
  { static const char *ui_stubs[] = { "gfx_set", "gfx_rect", "gfx_setfont", "gfx_drawstr", "gfx_showmenu", "gfx_getchar", "time_precise", "strcpy", "strcat", "sprintf", NULL };
    for (int i = 0; ui_stubs[i]; i++) NSEEL_addfunc_varparm(ui_stubs[i], 0, NSEEL_PProc_THIS, &stub); }
  NSEEL_VMCTX vm = NSEEL_VM_alloc();
  NSEEL_VM_SetStringFunc(vm, onstr_stub, onnamed_stub);
  NSEEL_VM_setramsize(vm, 8 * 1024 * 1024);
  EEL_F *v_srate = NSEEL_VM_regvar(vm, "srate"), *v_sb = NSEEL_VM_regvar(vm, "samplesblock");
  EEL_F *v_spl0 = NSEEL_VM_regvar(vm, "spl0"), *v_spl1 = NSEEL_VM_regvar(vm, "spl1");
  EEL_F *v_tempo = NSEEL_VM_regvar(vm, "tempo"), *v_ps = NSEEL_VM_regvar(vm, "play_state");
  *v_srate = srate; *v_tempo = tempo; *v_ps = 1; *v_sb = block;
  // slider defaults
  { char *s = slurp(dir, "sliders.txt"); char *l = strtok(s, "\n");
    while (l) { int n; char nm[64]; double d; if (sscanf(l, "%d %63s %lf", &n, nm, &d) == 3) *NSEEL_VM_regvar(vm, nm) = d; l = strtok(NULL, "\n"); } }
  // initial slider values (t < 0) override defaults before @init
  for (int i = 0; i < sev_n; i++) if (sev[i].t < 0) *NSEEL_VM_regvar(vm, sev[i].var) = sev[i].v;
  NSEEL_CODEHANDLE h_imp = comp(vm, dir, "imports_init.eel", NSEEL_CODE_COMPILE_FLAG_COMMONFUNCS);
  NSEEL_CODEHANDLE h_init = comp(vm, dir, "init.eel", NSEEL_CODE_COMPILE_FLAG_COMMONFUNCS);
  NSEEL_CODEHANDLE h_sl = comp(vm, dir, "slider.eel", 0);
  NSEEL_CODEHANDLE h_bl = comp(vm, dir, "block.eel", 0);
  NSEEL_CODEHANDLE h_sa = comp(vm, dir, "sample.eel", 0);
  if (h_imp) NSEEL_code_execute(h_imp);
  if (h_init) NSEEL_code_execute(h_init);
  if (h_sl) NSEEL_code_execute(h_sl);
  for (int i = 0; i < cev_n; i++) if (cev[i].t < 0) write_curve(vm, cev[i].path);

  float *in = calloc((size_t)frames * 2, sizeof(float)), *out = calloc((size_t)frames * 2, sizeof(float));
  double *outd = calloc((size_t)frames * 2, sizeof(double));
  if (inpath[0]) { FILE *fi = fopen(inpath, "rb"); if (!fi) { perror("input"); return 1; } fread(in, sizeof(float), (size_t)frames * 2, fi); fclose(fi); }
  clock_t t0 = clock();
  for (int pos = 0; pos < frames; pos += block) {
    int n = frames - pos < block ? frames - pos : block;
    int changed = 0;
    for (int i = 0; i < sev_n; i++) if (sev[i].t >= 0 && sev[i].t >= pos - (pos ? 0 : 0) && sev[i].t / block * block == pos) {
      *NSEEL_VM_regvar(vm, sev[i].var) = sev[i].v; changed = 1; }
    if (changed && h_sl) NSEEL_code_execute(h_sl);
    for (int i = 0; i < cev_n; i++)
      if (cev[i].t >= 0 && cev[i].t / block * block == pos) write_curve(vm, cev[i].path);
    blk_pos = pos; blk_len = n; *v_sb = n;
    if (h_bl) NSEEL_code_execute(h_bl);
    while (mev_i < mev_n && mev[mev_i].t < pos + n) mev_i++; // drop events the script did not read
    for (int i = 0; i < n; i++) {
      *v_spl0 = in[(pos + i) * 2]; *v_spl1 = in[(pos + i) * 2 + 1];
      if (h_sa) NSEEL_code_execute(h_sa);
      out[(pos + i) * 2] = (float)*v_spl0; out[(pos + i) * 2 + 1] = (float)*v_spl1;
      outd[(pos + i) * 2] = *v_spl0; outd[(pos + i) * 2 + 1] = *v_spl1;
      // store float32 cast; exact when the JSFX emits float32-representable values (bit-exact mode)
    }
  }
  double secs = (double)(clock() - t0) / CLOCKS_PER_SEC;
  FILE *fo = fopen(outpath, "wb");
  if (f64) fwrite(outd, sizeof(double), (size_t)frames * 2, fo); else fwrite(out, sizeof(float), (size_t)frames * 2, fo);
  fclose(fo);
  if (dump_n > 0) { FILE *df = fopen(dump_fn, "w"); unsigned base = (unsigned)(*NSEEL_VM_regvar(vm, dump_nm) + 0.5);
    for (int i = 0; i < dump_n; i++) { int valid = 0; EEL_F *q = NSEEL_VM_getramptr(vm, base + i, &valid); fprintf(df, "%.10g\n", q ? *q : 0.0); } fclose(df); }
  { EEL_F *mt = NSEEL_VM_regvar(vm, "sv_memtop"); if (mt && *mt > 0) fprintf(stderr, "memtop=%.0f\n", *mt); }
  fprintf(stderr, "jsfx_run: %d frames in %.3f s cpu (%.1fx realtime, portable bytecode), midisend=%ld\n",
          frames, secs, secs > 0 ? frames / (double)srate / secs : 0, midisent);
  return 0;
}
void NSEEL_HOSTSTUB_EnterMutex() {} void NSEEL_HOSTSTUB_LeaveMutex() {}
