// The Nintendo 3DS side of PAL Sports: GPU, sound, music and video, buttons, saving.
#include <3ds.h>
#include <citro3d.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <sys/stat.h>
#include <dirent.h>
#include <malloc.h>
#include <unistd.h>
#include <sys/socket.h>
#include "../src/gfx.h"
#include "../src/sndids.h"
#include "v_shbin.h"
u32 __stacksize__=256*1024;
// How the memory is shared out. libctru gives at most 32 MB to the graphics and sound memory ("linear"), and the game needs more than that:
// a New 3DS has plenty, an old one keeps 16 MB for everything else.
extern char*fake_heap_start,*fake_heap_end;extern u32 __ctru_heap,__ctru_linear_heap,__ctru_heap_size,__ctru_linear_heap_size;
void __system_allocateHeaps(void){Handle r=0;s64 lim=0,cur=0;ResourceLimitType t=RESLIMIT_COMMIT;if(R_FAILED(svcGetResourceLimit(&r,CUR_PROCESS_HANDLE)))svcBreak(USERBREAK_PANIC);svcGetResourceLimitLimitValues(&lim,r,&t,1);svcGetResourceLimitCurrentValues(&cur,r,&t,1);svcCloseHandle(r);u32 all=(u32)(lim-cur)&~0xFFF,lin=all>88<<20?56<<20:all>40<<20?all-(16<<20):all/2&~0xFFF;
  for(;;){if(R_SUCCEEDED(svcControlMemory(&__ctru_linear_heap,0,0,lin,MEMOP_ALLOC_LINEAR,MEMPERM_READ|MEMPERM_WRITE)))break;if(lin<=16<<20)svcBreak(USERBREAK_PANIC);lin-=1<<20;} // not in one piece: a little less
  __ctru_linear_heap_size=lin;__ctru_heap_size=all-lin;if(R_FAILED(svcControlMemory(&__ctru_heap,OS_HEAP_AREA_BEGIN,0,__ctru_heap_size,MEMOP_ALLOC,MEMPERM_READ|MEMPERM_WRITE)))svcBreak(USERBREAK_PANIC);mappableInit(OS_MAP_AREA_BEGIN,OS_MAP_AREA_END);fake_heap_start=(char*)__ctru_heap;fake_heap_end=fake_heap_start+__ctru_heap_size;}
#define DTF(s) (GX_TRANSFER_FLIP_VERT(0)|GX_TRANSFER_OUT_TILED(0)|GX_TRANSFER_RAW_COPY(0)|GX_TRANSFER_IN_FORMAT(GX_TRANSFER_FMT_RGBA8)|GX_TRANSFER_OUT_FORMAT(GX_TRANSFER_FMT_RGB8)|GX_TRANSFER_SCALING(s))
static C3D_Tex tx[80];static u8 tmode[80];static int ntx;static Vtx*vb[8];static int nvb;static int uM,uT,uO,uA,uK,uG;static C3D_Mtx proj,view,pv;static bool two,bottom;static float iod;static int curTex=-1,curFl=-1,curVb=-2;
#define DYN 40000
static Vtx*dyn[2];static int dn,di;static bool romok;static void fail(const char*w,const char*n);
// ---- starting up: a picture with a bar while the files load. A start that never got as far as the first pictures is remembered, and the next one leaves out what could be in the way
#define DIR_ "sdmc:/3ds/PALSports"
#define TX_FILES 30 // about as many files as load besides the sounds
#define BOOT DIR_"/start.txt"
static bool booting,safe;static int bootn;static char at_[48]="the beginning";
static void bootlog(const char*s){FILE*f=fopen(BOOT,"w");if(f){fprintf(f,"%s\n",s);fclose(f);}}
static void box(u8*fb,int x,int y,int w,int h,int r,int g,int b){for(int i=x;i<x+w;i++)for(int j=y;j<y+h;j++){u8*p=fb+(i*240+239-j)*3;p[0]=b;p[1]=g;p[2]=r;}}
static void bar(void){u8*fb=gfxGetFramebuffer(GFX_BOTTOM,GFX_LEFT,NULL,NULL);int k=bootn*200/(TX_FILES+S_COUNT);box(fb,0,0,320,240,26,72,92);box(fb,56,112,208,16,14,40,54);box(fb,60,116,k>200?200:k,8,255,206,58);gfxFlushBuffers();gfxScreenSwapBuffers(GFX_BOTTOM,false);}
static void at_file(const char*n){snprintf(at_,sizeof at_,"%s",n);if(booting){bootn++;if(bootn%3==1)bar();}}
static FILE*open_(const char*n){char b[80];snprintf(b,80,"romfs:/%s",n);FILE*f=fopen(b,"rb");if(!f)fail("A file of the game is missing",n);setvbuf(f,NULL,_IONBF,0);return f;} // in one go: small pieces take a real console many seconds
void*plat_load(const char*n,int*s){at_file(n);FILE*f=open_(n);fseek(f,0,SEEK_END);*s=ftell(f);rewind(f);void*p=malloc(*s);if(!p)fail("Out of memory at",n);fread(p,1,*s,f);fclose(f);return p;}
static u8 M8[8];static void mort_init(void){for(int x=0;x<8;x++)M8[x]=(x&1)|(x&2)<<1|(x&4)<<2;}
static void fill(C3D_Tex*t,const char*name,int mode){char b[40];int n;snprintf(b,40,"%s.tex",name);u8*d=plat_load(b,&n),*s=d+4;int w=d[0]|d[1]<<8,h=d[2]|d[3]<<8;bool m=mode&&w>=64;
  if(!t->data){bool ok;int fm=mode==1?GPU_RGB565:GPU_RGBA8;if(m)ok=C3D_TexInitMipmap(t,w,h,fm);else ok=C3D_TexInit(t,w,h,fm);if(!ok)fail("No room for the picture",name);}
  for(int l=0;l<=t->maxLevel;l++){int W=w>>l,H=h>>l;u8*o=C3D_TexGetImagePtr(t,t->data,l,NULL);
    for(int y=0;y<H;y++){int by=(y>>3)*(W>>3)*64+M8[y&7]*2;u8*c=s+y*W*4;if(mode==1){u16*q=(u16*)o;for(int x=0;x<W;x++,c+=4)q[by+(x>>3)*64+M8[x&7]]=(c[0]>>3)<<11|(c[1]>>2)<<5|c[2]>>3;}else{u32*q=(u32*)o;for(int x=0;x<W;x++,c+=4)q[by+(x>>3)*64+M8[x&7]]=(u32)c[0]<<24|c[1]<<16|c[2]<<8|c[3];}}
    if(l<t->maxLevel)for(int y=0;y<H/2;y++)for(int x=0;x<W/2;x++){u8*q[4]={s+(y*2*W+x*2)*4,s+(y*2*W+x*2+1)*4,s+((y*2+1)*W+x*2)*4,s+((y*2+1)*W+x*2+1)*4},*e=s+(y*(W/2)+x)*4;int al=q[0][3]+q[1][3]+q[2][3]+q[3][3];u8 r[4];for(int j=0;j<3;j++)r[j]=al?(q[0][j]*q[0][3]+q[1][j]*q[1][3]+q[2][j]*q[2][3]+q[3][j]*q[3][3])/al:q[0][j];r[3]=al/4;memcpy(e,r,4);}}
  free(d);C3D_TexFlush(t);C3D_TexSetFilter(t,GPU_LINEAR,GPU_LINEAR);if(m)C3D_TexSetFilterMipmap(t,GPU_LINEAR);C3D_TexSetWrap(t,GPU_REPEAT,GPU_REPEAT);}
int gfx_tex(const char*name,int mode){if(ntx>=80)fail("Too many pictures at",name);tmode[ntx]=mode;fill(&tx[ntx],name,mode);return ntx++;}
void gfx_texload(int id,const char*name){fill(&tx[id],name,tmode[id]);curTex=-1;}
int gfx_vtex(int w,int h){C3D_Tex*t=&tx[ntx];if(!C3D_TexInit(t,w,h,GPU_RGB565))fail("No room for the picture","video");memset(t->data,0,t->size);C3D_TexFlush(t);C3D_TexSetFilter(t,GPU_LINEAR,GPU_LINEAR);return ntx++;}
static bool y2r;
void gfx_yuv(int id,const u8*const p[3],const int s[3],int w,int h){C3D_Tex*t=&tx[id];int W=t->width;w&=~7;h&=~7;
  if(y2r){Y2RU_ConversionParams c={0};c.input_format=INPUT_YUV420_INDIV_8;c.output_format=OUTPUT_RGB_16_565;c.rotation=ROTATION_NONE;c.block_alignment=BLOCK_8_BY_8;c.input_line_width=w;c.input_lines=h;c.standard_coefficient=COEFFICIENT_ITU_R_BT_601_SCALING;c.alpha=0xff;
    bool busy=false;Y2RU_StopConversion();for(int i=0;i<50;i++){Y2RU_IsBusyConversion(&busy);if(!busy)break;svcSleepThread(100000);}Handle ev=0;Result r=Y2RU_SetConversionParams(&c);if(R_SUCCEEDED(r))r=Y2RU_SetTransferEndInterrupt(true);if(R_SUCCEEDED(r))r=Y2RU_GetTransferEndEvent(&ev);
    if(R_SUCCEEDED(r)){svcClearEvent(ev);for(int i=0;i<3;i++)svcFlushProcessDataCache(CUR_PROCESS_HANDLE,(u32)p[i],s[i]*(i?h/2:h));
      r|=Y2RU_SetSendingY(p[0],w*h,w,s[0]-w);r|=Y2RU_SetSendingU(p[1],w*h/4,w/2,s[1]-w/2);r|=Y2RU_SetSendingV(p[2],w*h/4,w/2,s[2]-w/2);r|=Y2RU_SetReceiving(t->data,w*h*2,w*8*2,(W-w)*8*2);if(R_SUCCEEDED(r))r=Y2RU_StartConversion();if(R_SUCCEEDED(r))r=svcWaitSynchronization(ev,40000000LL)==0?0:-1;}
    if(ev)svcCloseHandle(ev);if(R_SUCCEEDED(r)){GSPGPU_InvalidateDataCache(t->data,t->size);return;}y2r=false;}
  #define C8(v) ((v)<0?0:(v)>255?255:(v))
  for(int y=0;y<h;y++){const u8*Y=p[0]+y*s[0],*U=p[1]+(y>>1)*s[1],*V=p[2]+(y>>1)*s[2];u16*d=(u16*)t->data+(y>>3)*W*8+M8[y&7]*2;for(int x=0;x<w;x++){int c=298*(Y[x]-16)+128,u=U[x>>1]-128,v=V[x>>1]-128,r=(c+409*v)>>8,g=(c-100*u-208*v)>>8,b=(c+516*u)>>8;d[(x>>3)*64+M8[x&7]]=(C8(r)>>3)<<11|(C8(g)>>2)<<5|C8(b)>>3;}}C3D_TexFlush(t);}
int gfx_vbuf(const Vtx*v,int n){Vtx*p=linearAlloc(n*sizeof(Vtx));if(!p||nvb>=8)fail("No room for the models","");vb[nvb]=p;memcpy(p,v,n*sizeof(Vtx));GSPGPU_FlushDataCache(p,n*sizeof(Vtx));return nvb++;}
typedef struct{u16*ix;int nb,*b;}Pack;static Pack pk[8]; // triangles that name their corners by number, in blocks of at most 65535 corners
int gfx_vfile(const char*name,void**head){at_file(name);FILE*f=open_(name);int h[5];bool ok=fread(h,4,5,f)==5;if(nvb>=8)fail("Too many models",name);Pack*q=&pk[nvb];int*b=malloc(h[4]*8);void*hd=malloc(h[1]);int si=(h[2]*2+15)&~15,sv=h[3]*sizeof(Vtx);q->ix=linearAlloc(si);Vtx*p=linearAlloc(sv);if(!b||!hd||!q->ix||!p)fail("No room for the models",name);
  ok=ok&&fread(b,8,h[4],f)==(size_t)h[4]&&fread(hd,1,h[1],f)==(size_t)h[1]&&fread(q->ix,1,si,f)==(size_t)si&&fread(p,1,sv,f)==(size_t)sv;fclose(f);if(!ok)fail("A file of the game can't be read",name);q->nb=h[4];q->b=b;*head=hd;GSPGPU_FlushDataCache(q->ix,si);GSPGPU_FlushDataCache(p,sv);vb[nvb]=p;return nvb++;}
void gfx_vupdate(int b,const Vtx*v,int n){memcpy(vb[b],v,n*sizeof(Vtx));GSPGPU_FlushDataCache(vb[b],n*sizeof(Vtx));}
static void conv(C3D_Mtx*o,const M4*a){for(int i=0;i<4;i++){o->r[i].x=a->m[i][0];o->r[i].y=a->m[i][1];o->r[i].z=a->m[i][2];o->r[i].w=a->m[i][3];}}
void gfx_camera(const M4*v,float f){two=false;Mtx_PerspStereoTilt(&proj,f,C3D_AspectRatioTop,gfx_near,gfx_far,iod*app_depth*app_focus,app_focus,false);conv(&view,v);Mtx_Multiply(&pv,&proj,&view);}
void gfx_2d(void){two=true;Mtx_OrthoTilt(&proj,0,bottom?320:400,240,0,-1,1,true);}
static void state(int t,int fl){if(t!=curTex){C3D_TexBind(0,&tx[t]);curTex=t;}if(fl==curFl)return;curFl=fl;
  C3D_DepthTest(true,(fl&F_NOTEST)?GPU_ALWAYS:GPU_GEQUAL,(fl&F_NOWRITE)?GPU_WRITE_COLOR:GPU_WRITE_ALL);C3D_CullFace((fl&F_CULL)?GPU_CULL_BACK_CCW:GPU_CULL_NONE);
  if(fl&(F_BLEND|F_ADD)){int d=(fl&F_ADD)?GPU_ONE:GPU_ONE_MINUS_SRC_ALPHA;C3D_AlphaBlend(GPU_BLEND_ADD,GPU_BLEND_ADD,GPU_SRC_ALPHA,d,GPU_ONE,d);C3D_AlphaTest(true,GPU_GREATER,3);}else{C3D_AlphaBlend(GPU_BLEND_ADD,GPU_BLEND_ADD,GPU_ONE,GPU_ZERO,GPU_ONE,GPU_ZERO);C3D_AlphaTest(false,GPU_ALWAYS,0);}}
static void src(int id,Vtx*p){if(curVb==id)return;curVb=id;C3D_BufInfo*b=C3D_GetBufInfo();BufInfo_Init(b);BufInfo_Add(b,p,sizeof(Vtx),3,0x210);}
// the light and the color of a part: only what has changed is sent again
static float ul[20];static bool uok;static void uni(int k,int reg,float a,float b,float c,float d){float*p=ul+k*4;if(uok&&p[0]==a&&p[1]==b&&p[2]==c&&p[3]==d)return;p[0]=a;p[1]=b;p[2]=c;p[3]=d;C3D_FVUnifSet(GPU_VERTEX_SHADER,reg,a,b,c,d);}
static void unis(const float*t,float u,float v){uni(0,uA,gfx_la[0],gfx_la[1],gfx_la[2],1);uni(1,uK,gfx_lk[0],gfx_lk[1],gfx_lk[2],0);uni(2,uG,gfx_lg[0],gfx_lg[1],gfx_lg[2],gfx_lg[3]);if(t)uni(3,uT,t[0],t[1],t[2],t[3]);else uni(3,uT,1,1,1,1);uni(4,uO,u,v,0,0);uok=true;}
// broken numbers (endless, or not a number at all) can stop the real graphics chip for good: such a part is left out
static bool okm(const C3D_Mtx*m){u32 q[16];memcpy(q,m->m,64);for(int i=0;i<16;i++)if((q[i]&0x7f800000)>=0x53800000)return false;return true;} // everything below about 1e12
void gfx_draw(int b,int first,int n,int t,const M4*m,const float*tint,float u,float v,int fl){if(n<3)return; // nothing to draw freezes the real graphics chip (an emulator doesn't mind)
  C3D_Mtx M,R;conv(&M,m);Mtx_Multiply(&R,&pv,&M);if(!okm(&R)||t<0||t>=ntx||!tx[t].data)return;state(t,fl);Pack*q=&pk[b];int k=0;if(q->ix){while(k+1<q->nb&&first>=q->b[k*2+2])k++;src(b*16+k,vb[b]+q->b[k*2+1]);}else src(b*16,vb[b]);C3D_FVUnifMtx4x4(GPU_VERTEX_SHADER,uM,&R);unis(tint,u,v);if(q->ix)C3D_DrawElements(GPU_TRIANGLES,n,C3D_UNSIGNED_SHORT,q->ix+first);else C3D_DrawArrays(GPU_TRIANGLES,first,n);}
void gfx_dyn(const Vtx*v,int n,int t,const float*tint,int fl){if(dn+n>DYN||n<3||t<0||t>=ntx||!tx[t].data||!okm(two?&proj:&pv))return;Vtx*d=dyn[di]+dn;memcpy(d,v,n*sizeof(Vtx));GSPGPU_FlushDataCache(d,n*sizeof(Vtx));state(t,fl);src(200+di,dyn[di]);C3D_FVUnifMtx4x4(GPU_VERTEX_SHADER,uM,two?&proj:&pv);unis(tint,0,0);C3D_DrawArrays(GPU_TRIANGLES,dn,n);dn+=n;}
// ---- sound: channel 0 the game's music, 1 to 18 the effects, 19 the background, 20 the media player
static ndspWaveBuf wb[24];static s16*pcm[S_COUNT];static int pl[S_COUNT];static bool snd;
static void sound_init(void){snd=R_SUCCEEDED(ndspInit());if(!snd)return;ndspSetOutputMode(NDSP_OUTPUT_STEREO);for(int i=0;i<S_COUNT;i++){char b[40];int n;snprintf(b,40,"%s.pcm",SNDN[i]);void*d=plat_load(b,&n);pcm[i]=linearAlloc(n);if(pcm[i]){memcpy(pcm[i],d,n);DSP_FlushDataCache(pcm[i],n);pl[i]=n/2;}free(d);}}
static void chan(int c,int s,float l,float r,float p,bool loop){float m[12]={0};m[0]=l;m[1]=r;ndspChnWaveBufClear(c);ndspChnReset(c);ndspChnSetInterp(c,NDSP_INTERP_LINEAR);ndspChnSetRate(c,22050*p);ndspChnSetFormat(c,NDSP_FORMAT_MONO_PCM16);ndspChnSetMix(c,m);memset(&wb[c],0,sizeof wb[c]);wb[c].data_vaddr=pcm[s];wb[c].nsamples=pl[s];wb[c].looping=loop;ndspChnWaveBufAdd(c,&wb[c]);}
void plat_play(int s,float v,float pan,float p){if(!snd||!pcm[s])return;static int c;for(int k=0;k<18;k++){c=(c+1)%18;if(!ndspChnIsPlaying(c+1))break;}if(v>1)v=1;chan(c+1,s,v*(1-(pan>0?pan:0)),v*(1+(pan<0?pan:0)),p,false);}
void plat_amb(int s,float v){static int cur=-1;static float cv;if(!snd)return;if(s!=cur){cur=s;cv=v;ndspChnWaveBufClear(19);if(s>=0&&pcm[s])chan(19,s,v,v,1,true);}else if(s>=0&&fabsf(v-cv)>.01f){cv=v;float m[12]={v,v};ndspChnSetMix(19,m);}}
void plat_music(int w){static int cur;if(!snd||w==cur)return;cur=w;ndspChnWaveBufClear(0);int s=w==1?S_MUSIC:w==2?S_CLUB:w==4?S_SERENADE:S_DISCO;float v=w==6?.28f:w==4?.62f:.5f;if(w&&pcm[s])chan(0,s,v,v,1,true);}
#define NB 24
#define BF 2048
#define MC 20
static ndspWaveBuf qb[NB];static s16*mm_;static int head,tail,mrate=44100;static u64 done;static double lastp;static LightLock sl;static bool mp_;static float mv_=1;
static void mreset(void){ndspChnWaveBufClear(MC);memset(qb,0,sizeof qb);head=tail=0;done=0;lastp=0;}
bool mus_open(int r){if(!snd)return false;if(!mm_)mm_=linearAlloc(NB*BF*4);if(!mm_)return false;LightLock_Lock(&sl);mrate=r;ndspChnReset(MC);ndspChnSetInterp(MC,NDSP_INTERP_POLYPHASE);ndspChnSetRate(MC,r);ndspChnSetFormat(MC,NDSP_FORMAT_STEREO_PCM16);float m[12]={mv_,mv_};ndspChnSetMix(MC,m);mreset();mp_=false;LightLock_Unlock(&sl);return true;}
void mus_close(void){if(!snd)return;LightLock_Lock(&sl);mreset();LightLock_Unlock(&sl);}
void mus_flush(void){if(!snd)return;LightLock_Lock(&sl);mreset();ndspChnSetPaused(MC,mp_);LightLock_Unlock(&sl);}
void mus_pause(bool p){if(!snd)return;mp_=p;ndspChnSetPaused(MC,p);}
void mus_vol(float v){mv_=v;if(!snd)return;float m[12]={v,v};ndspChnSetMix(MC,m);}
static void reap(void){while(tail<head&&qb[tail%NB].status==NDSP_WBUF_DONE){done+=qb[tail%NB].nsamples;tail++;}}
int mus_space(void){if(!snd)return 0;LightLock_Lock(&sl);reap();int n=head-tail<NB?BF:0;LightLock_Unlock(&sl);return n;}
void mus_write(const s16*p,int n){LightLock_Lock(&sl);int i=head%NB;s16*d=mm_+i*BF*2;memcpy(d,p,n*4);DSP_FlushDataCache(d,n*4);memset(&qb[i],0,sizeof qb[i]);qb[i].data_vaddr=d;qb[i].nsamples=n;ndspChnWaveBufAdd(MC,&qb[i]);head++;LightLock_Unlock(&sl);}
double mus_played(void){if(!snd)return 0;LightLock_Lock(&sl);reap();u32 pos=0;if(tail<head&&qb[tail%NB].status==NDSP_WBUF_PLAYING){pos=ndspChnGetSamplePos(MC);if(pos>qb[tail%NB].nsamples)pos=0;}double p=(done+pos)/(double)mrate;if(p<lastp)p=lastp;lastp=p;LightLock_Unlock(&sl);return p;}
// ---- a second thread for decoding: the spare core of a New 3DS, or a share of the system's core
static bool isnew;bool plat_new3ds(void){return isnew;}double plat_time(void){return svcGetSystemTick()/(double)SYSCLOCK_ARM11;}
static LightLock pl_;static Thread th;static volatile bool run;static bool(*volatile step)(void);
void plat_lock(void){LightLock_Lock(&pl_);}void plat_unlock(void){LightLock_Unlock(&pl_);}
static void loop(void*a){while(run){if(!step())svcSleepThread(4000000);else svcSleepThread(50000);}}
void plat_worker(bool(*f)(void)){if(!f){run=false;if(th){threadJoin(th,3000000000ULL);threadFree(th);th=NULL;}return;}LightLock_Init(&pl_);step=f;run=true;s32 pr=0x30;svcGetThreadPriority(&pr,CUR_THREAD_HANDLE);
  if(isnew&&!safe)th=threadCreate(loop,NULL,256*1024,pr-1,2,false);if(!th){APT_SetAppCpuTimeLimit(isnew?80:70);th=threadCreate(loop,NULL,256*1024,pr-1,1,false);}if(!th)th=threadCreate(loop,NULL,256*1024,pr+1,-2,false);}
// ---- files
int plat_dir(const char*p,char(*o)[96],int m){DIR*d=opendir(p);if(!d)return 0;struct dirent*e;int n=0;while((e=readdir(d))&&n<m)if(e->d_name[0]!='.'&&strlen(e->d_name)<95)strcpy(o[n++],e->d_name);closedir(d);return n;}
int plat_list(const char*p,char(*o)[96],int m){char b[200];snprintf(b,200,DIR_"/%s",p);return plat_dir(b,o,m);}
FILE*plat_fopen(const char*p){return fopen(p,"rb");}
char*plat_text(const char*p){char b[200];snprintf(b,200,DIR_"/%s",p);FILE*f=fopen(b,"rb");if(!f)return 0;fseek(f,0,SEEK_END);long z=ftell(f);rewind(f);if(z<0||z>65536)z=65536;char*t=calloc(1,z+1);if(t)fread(t,1,z,f);fclose(f);return t;}
static void folders(void){static const char*const n[]={"sdmc:/3ds",DIR_,DIR_"/music",DIR_"/videos",DIR_"/npcs"};for(int i=0;i<5;i++)mkdir(n[i],0777);}
void plat_puttext(const char*p,const char*t){char b[200];snprintf(b,200,DIR_"/%s",p);FILE*f=fopen(b,"wb");if(f){fwrite(t,1,strlen(t),f);fclose(f);}}
void plat_save(const void*d,int n){FILE*f=fopen(DIR_"/save.new","wb");if(!f)return;bool ok=fwrite(d,1,n,f)==(size_t)n;ok&=!fclose(f);if(ok){remove(DIR_"/save.bin");rename(DIR_"/save.new",DIR_"/save.bin");}}
bool plat_load_save(void*d,int n){FILE*f=fopen(DIR_"/save.bin","rb");if(!f)f=fopen(DIR_"/save.new","rb");if(!f)return false;bool ok=fread(d,1,n,f)==(size_t)n;fclose(f);return ok;}
bool plat_old_pal(u8*o,int n){FILE*f=fopen("sdmc:/3ds/Fizzkeg/save.bin","rb");if(!f)return false;u8 b[64];int k=fread(b,1,4+n,f);fclose(f);int m;memcpy(&m,b,4);if(k!=4+n||m!=0x465A4B36)return false;memcpy(o,b+4,n);return true;}
bool plat_ask(char*b,int m,const char*hint){static SwkbdState k;char o[512];swkbdInit(&k,SWKBD_TYPE_WESTERN,2,m);swkbdSetInitialText(&k,b);swkbdSetHintText(&k,hint);swkbdSetValidation(&k,SWKBD_NOTEMPTY_NOTBLANK,0,0);if(swkbdInputText(&k,o,m+1<512?m+1:512)!=SWKBD_BUTTON_CONFIRM)return false;int j=0;for(int i=0;o[i]&&j<m;i++)if(o[i]>=32&&o[i]<127)b[j++]=o[i];b[j]=0;return j>0;}
static void fail(const char*w,const char*n){bootlog("starting");gfxSetDoubleBuffering(GFX_BOTTOM,false);consoleInit(GFX_BOTTOM,NULL);printf("\n\n  PAL Sports can't go on.\n\n  %s\n  %s\n\n  Free: %lu KB linear\n\n  Please send a photo of this.\n  Press START to close it. The next\n  start leaves out sound and extras.",w,n,(unsigned long)linearSpaceFree()/1024);for(;;){gfxFlushBuffers();gfxScreenSwapBuffers(GFX_BOTTOM,false);gspWaitForVBlank();hidScanInput();if(hidKeysHeld()&KEY_START)svcExitProcess();}}
#ifdef TESTLOG
FILE*tl_;static float tg,tc,tmx;static int tf;
#endif
// network
const char*plat_netfile(void){return DIR_"/net.txt";}
bool plat_net(bool on){static u32*mem;static bool up;if(!on){if(up)socExit();up=false;return true;}if(up)return true;u32 w=0;if(R_SUCCEEDED(acInit())){if(R_FAILED(ACU_GetWifiStatus(&w)))w=0;acExit();}if(!w)return false;if(!mem)mem=memalign(0x1000,0x80000);if(!mem)return false;up=R_SUCCEEDED(socInit(mem,0x80000));return up;}
uint32_t plat_ip(void){return gethostid();}
void net_sha(const uint8_t*m,int n,uint8_t o[32]);
void plat_random(uint8_t*b,int n){static u8 pool[32];static u32 c;while(n>0){struct{u8 p[32];u64 t,o;u32 c;touchPosition tp;angularRate g;accelVector a;}s;memset(&s,0,sizeof s);memcpy(s.p,pool,32);s.t=svcGetSystemTick();s.o=osGetTime();s.c=c++;hidTouchRead(&s.tp);hidGyroRead(&s.g);hidAccelRead(&s.a);u8 h[33];net_sha((u8*)&s,sizeof s,h);memcpy(pool,h,32);h[32]=1;u8 o[32];net_sha(h,33,o);int k=n<32?n:32;memcpy(b,o,k);b+=k;n-=k;}}
static u8 xstack[8192]__attribute__((aligned(8)));static ERRF_ExceptionData xdata;
static void on_crash(ERRF_ExceptionInfo*i,CpuRegisters*r){static bool once;if(once)for(;;)svcSleepThread(1000000000);once=true;static char b[96];static const char*const k[]={"prefetch","data","undefined","vfp"};snprintf(b,96,"%s pc %08lx lr %08lx\n  at %08lx, %s",k[i->type&3],r->pc,r->lr,i->far,at_);fail("The game crashed.",b);}
static void hello(void){FILE*f=fopen(BOOT,"r");char l[32]="";if(f){fgets(l,32,f);fclose(f);safe=!strncmp(l,"starting",8);}bootlog(safe?"simple start":"starting"); // a simple start isn't followed by another
  int n;u8*d=plat_load("logo.tex",&n),*s=d+4;for(int e=0;e<2;e++){u8*fb=gfxGetFramebuffer(GFX_TOP,e?GFX_RIGHT:GFX_LEFT,NULL,NULL);box(fb,0,0,400,240,26,72,92);for(int y=0;y<128;y++)for(int x=0;x<256;x++){int c[4]={0};for(int k=0;k<4;k++){u8*q=s+((y*2+(k>>1))*512+x*2+(k&1))*4;for(int j=0;j<3;j++)c[j]+=q[j]*q[3];c[3]+=q[3];}u8*p=fb+((x+72)*240+239-(y+56))*3;for(int j=0;j<3;j++)p[2-j]=(c[j]+p[2-j]*(1020-c[3]))/1020;}}
  free(d);gfxFlushBuffers();gfxScreenSwapBuffers(GFX_TOP,true);booting=true;bar();}
static u64 frames;static Speed spd;void plat_speed(Speed*s){*s=spd;}
// waits for the graphics chip, but not for ever
static void frame_begin(void){u64 t=svcGetSystemTick();C3D_FrameSync();while(!C3D_FrameBegin(C3D_FRAME_NONBLOCK)){if(svcGetSystemTick()-t>6ULL*SYSCLOCK_ARM11){char b[80];extern int app_screen(void),app_game(void);snprintf(b,80,"Picture %llu, screen %d, game %d, place %d",frames,app_screen(),app_game(),gfx_place);fail("The graphics chip stopped answering.",b);}svcSleepThread(200000);}frames++;}
int main(void){
  APT_CheckNew3DS(&isnew);osSetSpeedupEnable(true);gfxInitDefault();gfxSet3D(true);mort_init();LightLock_Init(&sl);romok=R_SUCCEEDED(romfsInit());if(!romok)fail("The game's own files can't be read. Install it again.","");folders();threadOnException(on_crash,xstack+sizeof xstack,&xdata);hello();C3D_Init(C3D_DEFAULT_CMDBUF_SIZE*4);irrstInit();y2r=!safe&&R_SUCCEEDED(y2rInit());
  // with the 3D slider down there is time to draw the top screen twice as fine and shrink it: smooth edges
  C3D_RenderTarget*A=safe?NULL:C3D_RenderTargetCreate(480,800,GPU_RB_RGBA8,GPU_RB_DEPTH24_STENCIL8),*L=C3D_RenderTargetCreate(240,400,GPU_RB_RGBA8,GPU_RB_DEPTH24_STENCIL8),*R=C3D_RenderTargetCreate(240,400,GPU_RB_RGBA8,GPU_RB_DEPTH24_STENCIL8),*B=C3D_RenderTargetCreate(240,320,GPU_RB_RGBA8,GPU_RB_DEPTH16);
  if(!L||!R||!B)fail("The screens can't be set up.","");
  C3D_RenderTargetSetOutput(L,GFX_TOP,GFX_LEFT,DTF(GX_TRANSFER_SCALE_NO));C3D_RenderTargetSetOutput(R,GFX_TOP,GFX_RIGHT,DTF(GX_TRANSFER_SCALE_NO));C3D_RenderTargetSetOutput(B,GFX_BOTTOM,GFX_LEFT,DTF(GX_TRANSFER_SCALE_NO));
  DVLB_s*dv=DVLB_ParseFile((u32*)v_shbin,v_shbin_size);shaderProgram_s pr;shaderProgramInit(&pr);shaderProgramSetVsh(&pr,&dv->DVLE[0]);C3D_BindProgram(&pr);uM=shaderInstanceGetUniformLocation(pr.vertexShader,"mvp");uT=shaderInstanceGetUniformLocation(pr.vertexShader,"tint");uO=shaderInstanceGetUniformLocation(pr.vertexShader,"uvo");uA=shaderInstanceGetUniformLocation(pr.vertexShader,"la");uK=shaderInstanceGetUniformLocation(pr.vertexShader,"lk");uG=shaderInstanceGetUniformLocation(pr.vertexShader,"lg");
  C3D_AttrInfo*a=C3D_GetAttrInfo();AttrInfo_Init(a);AttrInfo_AddLoader(a,0,GPU_FLOAT,3);AttrInfo_AddLoader(a,1,GPU_FLOAT,2);AttrInfo_AddLoader(a,2,GPU_UNSIGNED_BYTE,4);
  C3D_TexEnv*e=C3D_GetTexEnv(0);C3D_TexEnvInit(e);C3D_TexEnvSrc(e,C3D_Both,GPU_TEXTURE0,GPU_PRIMARY_COLOR,0);C3D_TexEnvFunc(e,C3D_Both,GPU_MODULATE);
  for(int i=0;i<2;i++)if(!(dyn[i]=linearAlloc(DYN*sizeof(Vtx))))fail("Out of memory.","");app_init();if(!safe)sound_init();booting=false;snprintf(at_,sizeof at_,"the title");
#ifdef TESTLOG
  tl_=fopen(DIR_"/log.txt","w");fprintf(tl_,"smooth target %d, linear free %lu KB of %lu, other memory used %d KB of %lu, new %d, sound %d, y2r %d\n",A!=0,(unsigned long)linearSpaceFree()/1024,__ctru_linear_heap_size/1024,mallinfo().uordblks/1024,__ctru_heap_size/1024,isnew,snd,y2r);fflush(tl_);
#endif
  u64 last=svcGetSystemTick();bool fine=false,half=false;int slow=0,lastpl=-9;static u8 ease[8];float cpu_=0,gpu_=0,fps_=0;aptSetSleepAllowed(true);
  while(aptMainLoop()){hidScanInput();irrstScanInput();u64 now=svcGetSystemTick();float dt=(now-last)/(float)SYSCLOCK_ARM11;last=now;if(dt>.05f)dt=.05f;if(dt<.004f)dt=.004f;
    Pad p;memset(&p,0,sizeof p);p.held=hidKeysHeld();p.down=hidKeysDown();circlePosition c;hidCircleRead(&c);
    #define AX(v,d,m) (abs(v)<(d)?0.f:((v)>0?(float)((v)-(d)):(float)((v)+(d)))/((m)-(d)))
    p.cx=AX(c.dx,18,150);p.cy=AX(c.dy,18,150);if(isnew){irrstCstickRead(&c);p.sx=AX(c.dx,12,130);p.sy=AX(c.dy,12,130);}
    float*ax[4]={&p.cx,&p.cy,&p.sx,&p.sy};for(int i=0;i<4;i++){if(*ax[i]>1)*ax[i]=1;if(*ax[i]<-1)*ax[i]=-1;}
    touchPosition t;hidTouchRead(&t);p.touch=p.held&KEY_TOUCH;p.touchDown=p.down&KEY_TOUCH;p.tx=t.px;p.ty=t.py;
#ifdef TESTLOG
    extern void test_pad(Pad*p,float dt);test_pad(&p,dt);
#endif
    if(!app_update(&p,dt))break;
    const Gset*g=app_gset();if(g->half!=half){half=g->half;C3D_FrameRate(half?30:60);}
    int pl=gfx_place+1;u8*ez=&ease[pl&7];float s=g->flat?0:osGet3DSliderState();bool f=A&&s<=0&&(g->edges==1||(!g->edges&&*ez<2));
    cpu_=C3D_GetProcessingTime();frame_begin();gpu_=C3D_GetDrawingTime();if(frames==60)bootlog("ready");
#ifdef TESTFAIL
    if(frames==40)fail("A test","of this screen");
#endif
    // too much for this place: first the touch screen is drawn in every second picture, then the smooth edges go. Each place finds its own way
    if(pl!=lastpl){lastpl=pl;slow=0;}else if((gpu_>cpu_?gpu_:cpu_)>(half?31.f:15.4f)){if(++slow>45&&*ez<2){++*ez;slow=0;}}else if(slow>0)slow--;
    {static u64 t0;static int k0;u64 t1=svcGetSystemTick();k0++;if(t1-t0>SYSCLOCK_ARM11/2){fps_=k0*(float)SYSCLOCK_ARM11/(t1-t0);t0=t1;k0=0;spd=(Speed){fps_,cpu_,gpu_,(f?0:1)};}}
    if(f!=fine){fine=f;C3D_RenderTargetSetOutput(f?A:L,GFX_TOP,GFX_LEFT,DTF(f?GX_TRANSFER_SCALE_XY:GX_TRANSFER_SCALE_NO));}
    bool low=(g->touch==2||(!g->touch&&*ez>0&&!half))&&(frames&1);uok=false;
    di^=1;dn=0;curTex=curFl=-1;curVb=-2;C3D_RenderTarget*q=f?A:L;C3D_RenderTargetClear(q,C3D_CLEAR_ALL,0x000000FF,0);C3D_FrameDrawOn(q);bottom=false;iod=-s*.026f;app_top(-1);
    if(s>0){C3D_RenderTargetClear(R,C3D_CLEAR_ALL,0x000000FF,0);C3D_FrameDrawOn(R);iod=s*.026f;app_top(1);}
    if(!low){C3D_RenderTargetClear(B,C3D_CLEAR_ALL,0x1A222EFF,0);C3D_FrameDrawOn(B);bottom=true;iod=0;app_bottom();}
#ifdef TESTLOG
    extern int app_screen(void);
    tg+=C3D_GetDrawingTime();tc+=C3D_GetProcessingTime();if(dn>tmx)tmx=dn;if(++tf==120){fprintf(tl_,"draw %.1f ms, program %.1f ms, moving vertices %.0f of %d, commands %.0f%%, fine %d slow %d, linear free %lu KB, other used %d KB, held %d KB, state %d\n",tg/120,tc/120,tmx,DYN,C3D_GetCmdBufUsage()*100,fine,slow,(unsigned long)linearSpaceFree()/1024,mallinfo().uordblks/1024,mallinfo().arena/1024,app_screen());fflush(tl_);tf=0;tg=tc=tmx=0;}
#endif
    C3D_FrameEnd(0);}
  bootlog("ready");extern void media_exit(void);media_exit();if(y2r)y2rExit();if(snd)ndspExit();C3D_Fini();irrstExit();romfsExit();gfxExit();return 0;}
