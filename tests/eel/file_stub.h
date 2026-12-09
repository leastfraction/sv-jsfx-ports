/* JSFX file_* / @serialize emulation shared by jsfx_run.c and gfx_run.c (test harness only).
   handle 0 = the @serialize stream (read or write mode), handle 1 = one data file given on the command line
   (raw float32 samples; kind: wav = decoded interleaved samples with nch channels, txt = one number per line, raw).
   Written / read values are 32-bit floats, like REAPER's @serialize. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static NSEEL_VMCTX fs_vm;
static float *fs_ser; static int fs_ser_n, fs_ser_pos, fs_ser_write, fs_ser_cap;
static float *fs_dat; static int fs_dat_n, fs_dat_pos, fs_dat_ok, fs_eof; static char fs_kind[16] = "wav"; static int fs_nch = 1;
static float *fs_buf(int h) { return h == 0 ? fs_ser : fs_dat; }
static EEL_F *fs_ram(unsigned addr, int *valid) { return NSEEL_VM_getramptr(fs_vm, addr, valid); }
static void fs_push(float v) { if (fs_ser_n >= fs_ser_cap) { fs_ser_cap = fs_ser_cap ? fs_ser_cap * 2 : 1024; fs_ser = realloc(fs_ser, fs_ser_cap * sizeof(float)); } fs_ser[fs_ser_n++] = v; }
static void fs_load_data(const char *path, const char *kind, int nch)
{
  FILE *f = fopen(path, "rb"); if (!f) { fs_dat_ok = 0; return; }
  fseek(f, 0, 2); long n = ftell(f); fseek(f, 0, 0); fs_dat = realloc(fs_dat, n + 4); fs_dat_n = fread(fs_dat, 4, n / 4, f); fclose(f);
  fs_dat_pos = 0; fs_eof = 0; fs_dat_ok = 1; snprintf(fs_kind, sizeof fs_kind, "%s", kind); fs_nch = nch;
}
static void fs_ser_begin_write(void) { fs_ser_n = 0; fs_ser_write = 1; }
static void fs_ser_begin_read(const char *path)
{
  fs_ser_write = 0; fs_ser_pos = 0; fs_ser_n = 0;
  FILE *f = strcmp(path, "-") ? fopen(path, "rb") : NULL;
  if (f) { fseek(f, 0, 2); long n = ftell(f); fseek(f, 0, 0); fs_ser = realloc(fs_ser, n + 4); fs_ser_n = fread(fs_ser, 4, n / 4, f); fclose(f); }
}
static void fs_ser_save(const char *path) { FILE *f = fopen(path, "wb"); if (fs_ser_n) fwrite(fs_ser, 4, fs_ser_n, f); fclose(f); }
#define FP(i) (*p[i])
static EEL_F NSEEL_CGEN_CALL f_file_open(void *o, INT_PTR np, EEL_F **p) { fs_dat_pos = 0; fs_eof = 0; return fs_dat_ok ? 1 : -1; }
static EEL_F NSEEL_CGEN_CALL f_file_close(void *o, INT_PTR np, EEL_F **p) { return 0; }
static EEL_F NSEEL_CGEN_CALL f_file_riff(void *o, INT_PTR np, EEL_F **p) { int w = !strcmp(fs_kind, "wav"); *p[1] = w ? fs_nch : 0; *p[2] = w ? 44100 : 0; return 0; }
static EEL_F NSEEL_CGEN_CALL f_file_text(void *o, INT_PTR np, EEL_F **p) { return !strcmp(fs_kind, "txt"); }
static EEL_F NSEEL_CGEN_CALL f_file_avail(void *o, INT_PTR np, EEL_F **p)
{
  int h = (int)(FP(0) + 0.5);
  if (h == 0) return fs_ser_write ? -1 : fs_ser_n - fs_ser_pos;
  if (!strcmp(fs_kind, "txt")) return fs_eof ? 0 : 1;   /* text mode: 0 once a read ran into EOF (that last read is invalid) */
  return fs_dat_n - fs_dat_pos;
}
static EEL_F NSEEL_CGEN_CALL f_file_var(void *o, INT_PTR np, EEL_F **p)
{
  int h = (int)(FP(0) + 0.5);
  if (h == 0) { if (fs_ser_write) fs_push((float)*p[1]); else if (fs_ser_pos < fs_ser_n) *p[1] = fs_ser[fs_ser_pos++]; return 0; }
  if (fs_dat_pos < fs_dat_n) *p[1] = fs_dat[fs_dat_pos++]; else fs_eof = 1;
  return 0;
}
static EEL_F NSEEL_CGEN_CALL f_file_mem(void *o, INT_PTR np, EEL_F **p)
{
  int h = (int)(FP(0) + 0.5); unsigned addr = (unsigned)(FP(1) + 0.5); int len = (int)(FP(2) + 0.5), done = 0;
  for (int i = 0; i < len; i++) {
    int valid = 0; EEL_F *q = fs_ram(addr + i, &valid); if (!q || valid <= 0) break;
    if (h == 0 && fs_ser_write) { fs_push((float)*q); done++; }
    else if (h == 0) { if (fs_ser_pos >= fs_ser_n) break; *q = fs_ser[fs_ser_pos++]; done++; }
    else { if (fs_dat_pos >= fs_dat_n) break; *q = fs_dat[fs_dat_pos++]; done++; }
  }
  return done;
}
static void fs_register(void)
{
  NSEEL_addfunc_varparm("file_open", 1, NSEEL_PProc_THIS, &f_file_open); NSEEL_addfunc_varparm("file_close", 1, NSEEL_PProc_THIS, &f_file_close);
  NSEEL_addfunc_varparm("file_riff", 3, NSEEL_PProc_THIS, &f_file_riff); NSEEL_addfunc_varparm("file_text", 1, NSEEL_PProc_THIS, &f_file_text);
  NSEEL_addfunc_varparm("file_avail", 1, NSEEL_PProc_THIS, &f_file_avail); NSEEL_addfunc_varparm("file_var", 2, NSEEL_PProc_THIS, &f_file_var);
  NSEEL_addfunc_varparm("file_mem", 3, NSEEL_PProc_THIS, &f_file_mem);
}
