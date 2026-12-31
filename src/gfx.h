#pragma once
#include <stdint.h>
#include <stdbool.h>
#include <stdio.h>
typedef struct { float x,y,z,u,v; uint8_t r,g,b,a; } Vtx;
typedef struct { float m[4][4]; } M4;             // rows, column vectors
enum { F_BLEND=1, F_NOWRITE=2, F_NOTEST=4, F_ADD=8, F_CULL=16 };
int  gfx_tex(const char*name,int mip);          // 0 sharp, 1 smaller copies without alpha, 2 with alpha
int  gfx_vbuf(const Vtx*v,int n);
int  gfx_vfile(const char*name,void**head); // a file packed by tools/pack.py: the triangles go to the graphics memory, the start of the original file into *head
void gfx_draw(int vb,int first,int n,int tex,const M4*model,const float*tint,float du,float dv,int flags);
void gfx_dyn(const Vtx*v,int n,int tex,const float*tint,int flags);   // world space, or pixels in 2D
void gfx_camera(const M4*view,float fovy);
void gfx_2d(void);
void gfx_vupdate(int vb,const Vtx*v,int n);  // new contents for a buffer, never longer than it was made
void gfx_texload(int id,const char*name);    // another picture of the same size into a texture
extern float gfx_la[3],gfx_lk[3],gfx_lg[4]; // base light, main light, and where in the model the main light falls: clamp(lg . (x,y,z,1))
extern float gfx_near,gfx_far,app_focus;
// platform
void *plat_load(const char*name,int*size);
void plat_play(int snd,float vol,float pan,float pitch);
void plat_amb(int s,float v); // the background of the place: a sound that goes on, or -1
void plat_music(int which);                  // 0 off, 1 menu tune, 2 club house tune, 3 crowd, 4 the singer's own song, 5 disco, 6 disco during a match
void plat_save(const void*d,int n); bool plat_load_save(void*d,int n);
bool plat_ask(char*buf,int max,const char*hint);
int  plat_list(const char*dir,char (*out)[96],int max); char*plat_text(const char*path); void plat_puttext(const char*path,const char*t); // small text files on the SD card
bool plat_old_pal(uint8_t*look,int n);        // the PAL from Counter Force, if there is one
bool plat_new3ds(void); double plat_time(void);
int  plat_dir(const char*dir,char (*out)[96],int max); FILE*plat_fopen(const char*path); // whole paths: sdmc:/ or romfs:/
void plat_lock(void); void plat_unlock(void); void plat_worker(bool(*step)(void));        // decoding beside the game; 0 ends it
bool mus_open(int rate); void mus_close(void); void mus_flush(void); int mus_space(void); void mus_write(const int16_t*stereo,int n); double mus_played(void); void mus_pause(bool p); void mus_vol(float v);
int  gfx_vtex(int w,int h); void gfx_yuv(int tex,const uint8_t*const p[3],const int stride[3],int w,int h); // pictures of a video
typedef struct { float cx,cy,sx,sy,gx,gy; uint32_t held,down; bool touch,touchDown; int tx,ty; int tab; } Pad; // tab: which tab the touch screen shows
enum { K_A=1,K_B=2,K_SELECT=4,K_START=8,K_RIGHT=16,K_LEFT=32,K_UP=64,K_DOWN=128,K_R=256,K_L=512,K_X=1024,K_Y=2048,K_ZL=1<<14,K_ZR=1<<15 };
void app_init(void); bool app_update(const Pad*p,float dt); void app_top(float eye); void app_bottom(void);
extern float app_depth;
// graphics settings: edges 0 automatic, 1 always smooth, 2 off; flat: no 3D depth; half: 30 pictures a second; touch: the bottom screen 0 automatic, 1 in every picture, 2 in every second one
typedef struct{unsigned char edges,flat,half,touch,speed;}Gset; const Gset*app_gset(void);
extern int gfx_place;                                          // which place is on the screen: 0 to 5, or -1
typedef struct{float fps,cpu,gpu;int ease;}Speed; void plat_speed(Speed*s); // ms per picture; ease: what was left out in this place to keep up
