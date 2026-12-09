#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "ns-eel.h"
#include "ns-eel-int.h"
static EEL_F NSEEL_CGEN_CALL stub(void *o, INT_PTR np, EEL_F **p){ return 0; }
static EEL_F onstr(void *c, struct eelStringSegmentRec *l){ return 1; }
static EEL_F onnamed(void *c, const char *n){ return 1; }
static const char *names[]={"gfx_set","gfx_rect","gfx_line","gfx_circle","gfx_roundrect","gfx_arc","gfx_triangle","gfx_blit",
"gfx_setfont","gfx_drawstr","gfx_printf","gfx_getchar","gfx_getdropfile","gfx_measurestr","gfx_gradrect",
"sliderchange","slider_automate","midirecv","midisend","file_open","file_close","file_riff","file_avail","file_mem","file_var","file_string",
"atomic_setifequal","atomic_set","atomic_get","atomic_add","atomic_exch","fft","ifft","fft_permute","fft_ipermute","time_precise",
"gfx_rectto","gfx_lineto","gfx_drawchar","gfx_drawnumber","gfx_blitext","gfx_blurto","gfx_loadimg","gfx_getimgdim","gfx_setimgdim","gfx_dock","gfx_deltablit","gfx_transformblit","gfx_setpixel","gfx_getpixel","gfx_showmenu","gfx_setcursor","gfx_muladdrect",
"midisyx","midirecv_buf","midisend_buf","midirecv_str","midisend_str","slider_show","slider_next_chg","file_text","file_rewind","freembuf","mem_set_values","mem_get_values","mem_multiply_sum","mem_insert_shuffle","export_buffer_to_project","get_host_numchan","set_host_numchan","get_pin_mapping","set_pin_mapping","get_host_placement","match","matchi","printf","strcat","strncpy","strcmp","stricmp","strncmp","strncat","str_delsub","str_insert","strcpy_substr",
"strcpy","strcpy_from","strlen","str_getchar","str_setchar","sprintf","memset","memcpy",NULL};
int main(int argc,char**argv){
  NSEEL_init();
  for(int i=0;names[i];i++) NSEEL_addfunc_varparm(names[i],0,NSEEL_PProc_THIS,&stub);
  NSEEL_VMCTX vm=NSEEL_VM_alloc();
  NSEEL_VM_SetStringFunc(vm,onstr,onnamed);
  int bad=0;
  for(int a=1;a<argc;a+=2){
    int flags=atoi(argv[a]); FILE*f=fopen(argv[a+1],"rb"); fseek(f,0,2); long n=ftell(f); fseek(f,0,0);
    char*b=calloc(n+1,1); fread(b,1,n,f); fclose(f);
    NSEEL_CODEHANDLE h=NSEEL_code_compile_ex(vm,b,0,flags);
    char*e=NSEEL_code_getcodeerror(vm);
    if(!h && e){ printf("FAIL %s: %s\n",argv[a+1],e); bad++; } else printf("ok   %s\n",argv[a+1]);
  }
  return bad;
}
void NSEEL_HOSTSTUB_EnterMutex(){} void NSEEL_HOSTSTUB_LeaveMutex(){}
