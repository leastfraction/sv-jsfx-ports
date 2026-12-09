/* Runs the main @init section and prints selected variables (memory-map extents). */
#include <stdio.h>
#include <stdlib.h>
#include "ns-eel.h"
#include "ns-eel-int.h"
static EEL_F NSEEL_CGEN_CALL stub(void *o, INT_PTR np, EEL_F **p){ return 0; }
int main(int argc,char**argv){
  NSEEL_init();
  const char*n[]={"gfx_rectto","gfx_drawchar","gfx_drawnumber","gfx_blit","gfx_blitext","midisend","midirecv","file_open","file_close","file_mem","file_var","file_avail","slider_automate",NULL};
  for(int i=0;n[i];i++) NSEEL_addfunc_varparm(n[i],0,NSEEL_PProc_THIS,&stub);
  NSEEL_VMCTX vm=NSEEL_VM_alloc();
  FILE*f=fopen(argv[1],"rb"); fseek(f,0,2); long len=ftell(f); fseek(f,0,0);
  char*b=calloc(len+1,1); fread(b,1,len,f); fclose(f);
  NSEEL_CODEHANDLE h=NSEEL_code_compile_ex(vm,b,0,1);
  if(!h){printf("compile fail %s\n",NSEEL_code_getcodeerror(vm));return 1;}
  NSEEL_code_execute(h);
  for(int a=2;a<argc;a++){ EEL_F*v=NSEEL_VM_regvar(vm,argv[a]); printf("%s=%g\n",argv[a],v?*v:-1); }
  return 0;
}
void NSEEL_HOSTSTUB_EnterMutex(){} void NSEEL_HOSTSTUB_LeaveMutex(){}
