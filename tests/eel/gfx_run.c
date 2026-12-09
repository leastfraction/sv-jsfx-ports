/* Offline @gfx harness for JSFX on WDL EEL2 (portable bytecode target): runs the REAL @init / @slider / @block / @gfx
   code of a JSFX (as split by jsfx_prep.py) against a scripted mouse, records every gfx_* draw call (JSON lines) and
   every slider_automate / sliderchange / gfx_showmenu call, so the UI can be tested and rendered without REAPER.
   usage: gfx_run <prepdir> <script>
   script commands (one per line, # = comment):
     size W H                  gfx_w / gfx_h
     mouse X Y CAP [WHEEL]     mouse_x, mouse_y, mouse_cap (1 L, 2 R, 4 ctrl, 8 shift), mouse_wheel
     time T                    value returned by time_precise()
     key N                     the next gfx_getchar() returns N (27 = Esc)
     menu N                    queue the answer of the next gfx_showmenu() (0 = cancelled)
     frame                     run @gfx once (the draw list of the previous frame is dropped)
     draw FILE                 write the draw list of the last frame (JSON lines)
     host NAME VALUE           the host changes slider variable NAME and runs @slider (user/automation edit)
     block                     run @block once (samplesblock 64, no MIDI)
     slider                    run @slider once
     hook 0|1                  1: slider_automate()/sliderchange() on a slider also run @slider (host-dependent behaviour)
     print NAME                prints NAME=value
     eval CODE                 compile + run an EEL2 snippet in the plugin's VM (set test state, compute checksums)
     datafile PATH KIND NCH    the data file file_open() returns (raw float32; KIND wav|txt|raw)
     serialize write|read PATH run @serialize (read "-" = empty state of an old project)
     echo TEXT
   Events are printed to stdout as they happen: "EV automate NAME end" / "EV sliderchange NAME|-1" / "EV menu <string> -> n".
   Strings: literals and #named strings are implemented (strcpy, strcat, sprintf with %d %f %s %%). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include "ns-eel.h"
#include "ns-eel-int.h"
#include "file_stub.h"

#define MAXS 16384
static char *S[MAXS]; static int nS = 1;
static char *Sname[MAXS]; static int Sname_id[MAXS], nSn;
static int newstr(const char *s) { int id = nS++; S[id] = strdup(s ? s : ""); return id; }
static const char *gs(EEL_F v) { int i = (int)(v + 0.5); return (i > 0 && i < nS) ? S[i] : ""; }
static void sets(EEL_F v, const char *s) { int i = (int)(v + 0.5); if (i > 0 && i < nS) { free(S[i]); S[i] = strdup(s); } }
static EEL_F onstr(void *c, struct eelStringSegmentRec *l)
{
  int n = nseel_stringsegments_tobuf(NULL, 0, l); char *b = calloc(n + 1, 1);
  nseel_stringsegments_tobuf(b, n, l);
  int id = newstr(b); free(b); return id;
}
static EEL_F onnamed(void *c, const char *name)
{
  for (int i = 0; i < nSn; i++) if (!strcmp(Sname[i], name)) return Sname_id[i];
  Sname[nSn] = strdup(name); Sname_id[nSn] = newstr(""); return Sname_id[nSn++];
}
typedef struct { NSEEL_VMCTX vm; } G;
static NSEEL_VMCTX vm;
static EEL_F *gfx_r, *gfx_g, *gfx_b, *gfx_a, *gfx_x, *gfx_y, *v_time;
static double g_time;
static int curfont = 0;
static char fontdef[16][300];          /* font table persists across frames, like in REAPER */
static char *dl; static size_t dl_n, dl_cap;
static void dlp(const char *fmt, ...)
{
  char tmp[4096]; __builtin_va_list ap; __builtin_va_start(ap, fmt); int n = vsnprintf(tmp, sizeof tmp, fmt, ap); __builtin_va_end(ap);
  if (dl_n + n + 1 > dl_cap) { dl_cap = (dl_n + n + 1) * 2; dl = realloc(dl, dl_cap); }
  memcpy(dl + dl_n, tmp, n); dl_n += n; dl[dl_n] = 0;
}
static void jesc(const char *s, char *o) { for (; *s; s++) { if (*s == '"' || *s == '\\') *o++ = '\\'; *o++ = *s; } *o = 0; }
#define P(i) (*p[i])
static EEL_F NSEEL_CGEN_CALL f_gfx_set(void *o, INT_PTR np, EEL_F **p)
{ *gfx_r = P(0); *gfx_g = np > 1 ? P(1) : P(0); *gfx_b = np > 2 ? P(2) : P(0); *gfx_a = np > 3 ? P(3) : 1.0; return 0; }
static EEL_F NSEEL_CGEN_CALL f_gfx_rect(void *o, INT_PTR np, EEL_F **p)
{ dlp("{\"t\":\"rect\",\"x\":%g,\"y\":%g,\"w\":%g,\"h\":%g,\"c\":[%g,%g,%g,%g]}\n", P(0), P(1), P(2), P(3), *gfx_r, *gfx_g, *gfx_b, *gfx_a); return 0; }
static EEL_F NSEEL_CGEN_CALL f_gfx_setfont(void *o, INT_PTR np, EEL_F **p)
{
  curfont = (int)P(0);
  if (np >= 3 && curfont >= 0 && curfont < 16) { char e[256]; jesc(gs(P(1)), e); snprintf(fontdef[curfont], sizeof fontdef[0], "{\"t\":\"font\",\"i\":%d,\"face\":\"%s\",\"sz\":%g,\"fl\":%d}\n", curfont, e, P(2), np > 3 ? (int)P(3) : 0); }
  return 0;
}
static EEL_F NSEEL_CGEN_CALL f_gfx_drawstr(void *o, INT_PTR np, EEL_F **p)
{
  char e[1024]; jesc(gs(P(0)), e);
  dlp("{\"t\":\"text\",\"s\":\"%s\",\"x\":%g,\"y\":%g,\"fl\":%d,\"r\":%g,\"b\":%g,\"f\":%d,\"c\":[%g,%g,%g,%g]}\n", e, *gfx_x, *gfx_y,
      np > 1 ? (int)P(1) : 0, np > 3 ? P(2) : 0.0, np > 3 ? P(3) : 0.0, curfont, *gfx_r, *gfx_g, *gfx_b, *gfx_a);
  return 0;
}
static int menu_q[256], menu_n, menu_i;
static EEL_F NSEEL_CGEN_CALL f_gfx_showmenu(void *o, INT_PTR np, EEL_F **p)
{
  int r = menu_i < menu_n ? menu_q[menu_i++] : 0; printf("EV menu %s -> %d\n", gs(P(0)), r); return r;
}
static EEL_F NSEEL_CGEN_CALL f_zero(void *o, INT_PTR np, EEL_F **p) { return 0; }
static int g_key;
static EEL_F NSEEL_CGEN_CALL f_getchar(void *o, INT_PTR np, EEL_F **p) { int k = g_key; g_key = 0; return k; }
static EEL_F NSEEL_CGEN_CALL f_time(void *o, INT_PTR np, EEL_F **p) { return g_time; }
static EEL_F NSEEL_CGEN_CALL f_strcpy(void *o, INT_PTR np, EEL_F **p) { sets(P(0), gs(P(1))); return P(0); }
static EEL_F NSEEL_CGEN_CALL f_strcat(void *o, INT_PTR np, EEL_F **p)
{ char *b = malloc(strlen(gs(P(0))) + strlen(gs(P(1))) + 1); strcpy(b, gs(P(0))); strcat(b, gs(P(1))); sets(P(0), b); free(b); return P(0); }
static EEL_F NSEEL_CGEN_CALL f_sprintf(void *o, INT_PTR np, EEL_F **p)
{
  const char *f = gs(P(1)); char out[2048]; int n = 0, ai = 2;
  while (*f && n < 2000) {
    if (*f != '%') { out[n++] = *f++; continue; }
    char spec[32]; int k = 0; spec[k++] = *f++;
    while (*f && !isalpha((unsigned char)*f) && *f != '%' && k < 20) spec[k++] = *f++;
    if (*f == '%') { out[n++] = '%'; f++; continue; }
    char c = *f ? *f++ : 'd'; spec[k++] = c; spec[k] = 0;
    double v = ai < np ? P(ai) : 0; ai++;
    if (c == 'd' || c == 'i') { spec[k - 1] = 0; strcat(spec, "d"); n += snprintf(out + n, 40, spec, (int)v); }
    else if (c == 's') { n += snprintf(out + n, 500, spec, gs(v)); }
    else n += snprintf(out + n, 60, spec, v);
  }
  out[n] = 0; sets(P(0), out); return P(0);
}
/* slider-variable identification for slider_automate / sliderchange */
static char *slname[200]; static EEL_F *slptr[200]; static int nsl;
static NSEEL_CODEHANDLE h_sl;
static int hook;
static const char *which(EEL_F *pp) { for (int i = 0; i < nsl; i++) if (slptr[i] == pp) return slname[i]; return "?"; }
static EEL_F NSEEL_CGEN_CALL f_automate(void *o, INT_PTR np, EEL_F **p)
{ printf("EV automate %s %d\n", which(p[0]), np > 1 ? (int)P(1) : 0); if (hook && h_sl) NSEEL_code_execute(h_sl); return 0; }
static EEL_F NSEEL_CGEN_CALL f_sliderchange(void *o, INT_PTR np, EEL_F **p)
{ if (P(0) == -1) printf("EV sliderchange -1\n"); else printf("EV sliderchange %s\n", which(p[0])); if (hook && h_sl && P(0) != -1) NSEEL_code_execute(h_sl); return 0; }
static EEL_F NSEEL_CGEN_CALL f_midirecv(void *o, INT_PTR np, EEL_F **p) { return 0; }

static char *slurp(const char *dir, const char *name)
{
  char path[2048]; snprintf(path, sizeof path, "%s/%s", dir, name);
  FILE *f = fopen(path, "rb"); if (!f) return calloc(1, 1);
  fseek(f, 0, 2); long n = ftell(f); fseek(f, 0, 0);
  char *b = calloc(n + 1, 1); fread(b, 1, n, f); fclose(f); return b;
}
static NSEEL_CODEHANDLE comp(const char *dir, const char *name, int flags)
{
  char *src = slurp(dir, name);
  NSEEL_CODEHANDLE h = NSEEL_code_compile_ex(vm, src, 0, flags);
  char *e = NSEEL_code_getcodeerror(vm);
  if (!h && e) { fprintf(stderr, "COMPILE FAIL %s: %s\n", name, e); exit(2); }
  return h;
}
#define V(n) (*NSEEL_VM_regvar(vm, n))
int main(int argc, char **argv)
{
  if (argc < 3) { fprintf(stderr, "usage: gfx_run prepdir script\n"); return 1; }
  const char *dir = argv[1];
  NSEEL_init();
#define ADD(name, np, fn) NSEEL_addfunc_varparm(name, np, NSEEL_PProc_THIS, &fn)
  ADD("gfx_set", 1, f_gfx_set); ADD("gfx_rect", 4, f_gfx_rect); ADD("gfx_setfont", 1, f_gfx_setfont); ADD("gfx_drawstr", 1, f_gfx_drawstr);
  ADD("gfx_showmenu", 1, f_gfx_showmenu); ADD("gfx_getchar", 0, f_getchar); ADD("time_precise", 0, f_time);
  ADD("strcpy", 2, f_strcpy); ADD("strcat", 2, f_strcat); ADD("sprintf", 2, f_sprintf);
  ADD("slider_automate", 1, f_automate); ADD("sliderchange", 1, f_sliderchange); ADD("midirecv", 3, f_midirecv); ADD("midisend", 3, f_zero);
  vm = NSEEL_VM_alloc(); fs_vm = vm; fs_register();
  NSEEL_VM_setramsize(vm, 8 * 1024 * 1024);
  NSEEL_VM_SetStringFunc(vm, onstr, onnamed);
  gfx_r = NSEEL_VM_regvar(vm, "gfx_r"); gfx_g = NSEEL_VM_regvar(vm, "gfx_g"); gfx_b = NSEEL_VM_regvar(vm, "gfx_b"); gfx_a = NSEEL_VM_regvar(vm, "gfx_a");
  gfx_x = NSEEL_VM_regvar(vm, "gfx_x"); gfx_y = NSEEL_VM_regvar(vm, "gfx_y");
  V("srate") = 44100; V("samplesblock") = 64; V("tempo") = 125; V("play_state") = 1; V("gfx_w") = 640; V("gfx_h") = 520;
  { char *s = slurp(dir, "sliders.txt"); char *l = strtok(s, "\n");
    while (l) { int n; char nm[64]; double d; if (sscanf(l, "%d %63s %lf", &n, nm, &d) == 3) { EEL_F *q = NSEEL_VM_regvar(vm, nm); *q = d; slname[nsl] = strdup(nm); slptr[nsl++] = q; } l = strtok(NULL, "\n"); } }
  NSEEL_CODEHANDLE h_imp = comp(dir, "imports_init.eel", NSEEL_CODE_COMPILE_FLAG_COMMONFUNCS);
  NSEEL_CODEHANDLE h_init = comp(dir, "init.eel", NSEEL_CODE_COMPILE_FLAG_COMMONFUNCS);
  h_sl = comp(dir, "slider.eel", 0);
  NSEEL_CODEHANDLE h_bl = comp(dir, "block.eel", 0), h_gfx = comp(dir, "gfx.eel", 0), h_ser = comp(dir, "serialize.eel", 0);
  if (h_imp) NSEEL_code_execute(h_imp);
  if (h_init) NSEEL_code_execute(h_init);
  if (h_sl) NSEEL_code_execute(h_sl);
  FILE *sp = fopen(argv[2], "r"); if (!sp) { perror("script"); return 1; }
  char line[2048];
  while (fgets(line, sizeof line, sp)) {
    char k[64] = ""; line[strcspn(line, "\r\n")] = 0;
    if (sscanf(line, "%63s", k) != 1 || k[0] == '#') continue;
    if (!strcmp(k, "size")) { double w, h; sscanf(line, "%*s %lf %lf", &w, &h); V("gfx_w") = w; V("gfx_h") = h; }
    else if (!strcmp(k, "mouse")) { double x, y, c, w = 0; int n = sscanf(line, "%*s %lf %lf %lf %lf", &x, &y, &c, &w); V("mouse_x") = x; V("mouse_y") = y; V("mouse_cap") = c; V("mouse_wheel") = n >= 4 ? w : 0; }
    else if (!strcmp(k, "key")) sscanf(line, "%*s %d", &g_key);
    else if (!strcmp(k, "time")) sscanf(line, "%*s %lf", &g_time);
    else if (!strcmp(k, "menu")) { int n; sscanf(line, "%*s %d", &n); menu_q[menu_n++] = n; }
    else if (!strcmp(k, "frame")) { dl_n = 0; if (dl) dl[0] = 0; curfont = 0; if (h_gfx) NSEEL_code_execute(h_gfx); }
    else if (!strcmp(k, "draw")) { char fn[1024]; sscanf(line, "%*s %1023s", fn); FILE *f = fopen(fn, "w"); for (int i = 0; i < 16; i++) fputs(fontdef[i], f); if (dl) fwrite(dl, 1, dl_n, f); fclose(f); }
    else if (!strcmp(k, "host")) { char nm[64]; double v; sscanf(line, "%*s %63s %lf", nm, &v); V(nm) = v; if (h_sl) NSEEL_code_execute(h_sl); }
    else if (!strcmp(k, "block")) { V("samplesblock") = 64; if (h_bl) NSEEL_code_execute(h_bl); }
    else if (!strcmp(k, "slider")) { if (h_sl) NSEEL_code_execute(h_sl); }
    else if (!strcmp(k, "datafile")) { char pth[1024], kd[16] = "wav"; int nc = 1; sscanf(line, "%*s %1023s %15s %d", pth, kd, &nc); fs_load_data(pth, kd, nc); }
    else if (!strcmp(k, "serialize")) { char md[16], pth[1024]; sscanf(line, "%*s %15s %1023s", md, pth); if (!strcmp(md, "write")) { fs_ser_begin_write(); if (h_ser) NSEEL_code_execute(h_ser); fs_ser_save(pth); } else { fs_ser_begin_read(pth); if (h_ser) NSEEL_code_execute(h_ser); } }
    else if (!strcmp(k, "eval")) { NSEEL_CODEHANDLE hh = NSEEL_code_compile_ex(vm, line + 5, 0, 0); char *er = NSEEL_code_getcodeerror(vm); if (!hh) { fprintf(stderr, "eval compile: %s\n", er); return 2; } NSEEL_code_execute(hh); }
    else if (!strcmp(k, "hook")) sscanf(line, "%*s %d", &hook);
    else if (!strcmp(k, "print")) { char nm[64]; sscanf(line, "%*s %63s", nm); printf("%s=%.10g\n", nm, V(nm)); }
    else if (!strcmp(k, "echo")) printf("%s\n", line + 5);
    else { fprintf(stderr, "unknown command: %s\n", line); return 3; }
  }
  return 0;
}
void NSEEL_HOSTSTUB_EnterMutex() {} void NSEEL_HOSTSTUB_LeaveMutex() {}
