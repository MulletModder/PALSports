// Shared drawing: maths, 2D, camera, particles, baked places.
#include "core.h"
#include <stdarg.h>
int tex[TX_N];float app_depth=1,app_focus=6,gfx_near=.15f,gfx_far=140,T;M4 view;V3 eye;float fov=.9f;const uint8_t WHT[3]={255,255,255};
static uint32_t seed=2463534242u;static uint32_t xs(void){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed;}
float rnd(void){return (xs()>>8)/16777216.f;}float rnd2(void){return rnd()*2-1;}int irnd(int n){return n>0?(int)(xs()>>4)%n:0;}
uint32_t rnd_get(void){return seed;}void rnd_put(uint32_t s){seed=s?s:1;}int crnd(int n){static uint32_t c=88172645u;c^=c<<13;c^=c>>17;c^=c<<5;return n>0?(int)(c>>4)%n:0;}bool NET;int SIDE,TSIDE;Pad PADS[2];
void rnd_seed(uint32_t s){seed=s*2654435761u|1;for(int i=0;i<4;i++)xs();}
M4 ident(void){M4 r;memset(&r,0,sizeof r);for(int i=0;i<4;i++)r.m[i][i]=1;return r;}
M4 mm(M4 a,M4 b){M4 r;for(int i=0;i<3;i++)for(int j=0;j<4;j++)r.m[i][j]=a.m[i][0]*b.m[0][j]+a.m[i][1]*b.m[1][j]+a.m[i][2]*b.m[2][j]+(j==3?a.m[i][3]:0);r.m[3][0]=r.m[3][1]=r.m[3][2]=0;r.m[3][3]=1;return r;} // the last row is always 0 0 0 1
M4 mt(float x,float y,float z){M4 r=ident();r.m[0][3]=x;r.m[1][3]=y;r.m[2][3]=z;return r;}
M4 ms(float x,float y,float z){M4 r=ident();r.m[0][0]=x;r.m[1][1]=y;r.m[2][2]=z;return r;}
M4 ry(float a){M4 r=ident();r.m[0][0]=r.m[2][2]=cosf(a);r.m[0][2]=sinf(a);r.m[2][0]=-r.m[0][2];return r;}
M4 rx(float a){M4 r=ident();r.m[1][1]=r.m[2][2]=cosf(a);r.m[2][1]=sinf(a);r.m[1][2]=-r.m[2][1];return r;}
M4 rz(float a){M4 r=ident();r.m[0][0]=r.m[1][1]=cosf(a);r.m[1][0]=sinf(a);r.m[0][1]=-r.m[1][0];return r;}
V3 xf(const M4*m,V3 p){return v3(m->m[0][0]*p.x+m->m[0][1]*p.y+m->m[0][2]*p.z+m->m[0][3],m->m[1][0]*p.x+m->m[1][1]*p.y+m->m[1][2]*p.z+m->m[1][3],m->m[2][0]*p.x+m->m[2][1]*p.y+m->m[2][2]*p.z+m->m[2][3]);}
// ------------------------------------------------------------------ 2D
typedef struct{uint16_t x,y,w,h;float adv;}Met;static Met*met;static Vtx q2[6000];static int nq;uint8_t col[4]={255,255,255,255};
void flush2(void){if(nq)gfx_dyn(q2,nq,tex[TX_FONT],0,F_BLEND|F_NOTEST|F_NOWRITE);nq=0;}
void color(int r,int g,int b,int a){col[0]=clampf(r,0,255);col[1]=clampf(g,0,255);col[2]=clampf(b,0,255);col[3]=clampf(a,0,255);}
void col3(const uint8_t*c,int a){color(c[0],c[1],c[2],a);}
static void v2(float x,float y,float u,float v){q2[nq++]=(Vtx){x,y,0,u,v,col[0],col[1],col[2],col[3]};}
static void quad(float x,float y,float w,float h,float u0,float v0,float u1,float v1){if(nq+6>6000)flush2();v2(x,y,u0,v0);v2(x+w,y,u1,v0);v2(x+w,y+h,u1,v1);v2(x,y,u0,v0);v2(x+w,y+h,u1,v1);v2(x,y+h,u0,v1);}
#define WU (506/512.f)
#define WV (252/256.f)
void rect(float x,float y,float w,float h){quad(x,y,w,h,WU,WV,WU,WV);}
void tri2(float ax,float ay,float bx,float by,float cx,float cy){if(nq+3>6000)flush2();v2(ax,ay,WU,WV);v2(bx,by,WU,WV);v2(cx,cy,WU,WV);}
void line2(float ax,float ay,float bx,float by,float w){float dx=bx-ax,dy=by-ay,l=sqrtf(dx*dx+dy*dy)+1e-4f,nx=-dy/l*w/2,ny=dx/l*w/2;tri2(ax+nx,ay+ny,bx+nx,by+ny,bx-nx,by-ny);tri2(ax+nx,ay+ny,bx-nx,by-ny,ax-nx,ay-ny);}
void disc(float x,float y,float r){int n=r<5?10:r<16?16:28;for(int i=0;i<n;i++){float a=i*2*PI/n,b=(i+1)*2*PI/n;tri2(x,y,x+cosf(a)*r,y+sinf(a)*r,x+cosf(b)*r,y+sinf(b)*r);}}
void ring2(float x,float y,float r,float w){int n=r<10?14:28;for(int i=0;i<n;i++){float a=i*2*PI/n,b=(i+1)*2*PI/n;line2(x+cosf(a)*r,y+sinf(a)*r,x+cosf(b)*r,y+sinf(b)*r,w);}}
void box2(float x,float y,float w,float h,int r,int g,int b,int a){color(0,0,0,a*2/5);rect(x+1,y+2,w,h);color(r,g,b,a);rect(x+2,y,w-4,h);rect(x,y+2,2,h-4);rect(x+w-2,y+2,2,h-4);}
float tw(const char*s,int big,float k){float w=0;for(;*s;s++)if(*s>=32&&*s<127)w+=met[(big?95:0)+*s-32].adv*k;return w;}
void text(float x,float y,const char*s,int big,float k,int al){x-=tw(s,big,k)*al/2;x=floorf(x+.5f);for(;*s;s++){if(*s<32||*s>126)continue;Met*m=&met[(big?95:0)+*s-32];quad(x-k,y,m->w*k,m->h*k,m->x/512.f,m->y/256.f,(m->x+m->w)/512.f,(m->y+m->h)/256.f);x+=m->adv*k;}}
void stext(float x,float y,const char*s,int big,float k,int al){uint8_t c[4];memcpy(c,col,4);color(0,0,0,c[3]*3/4);text(x+1,y+1,s,big,k,al);color(c[0],c[1],c[2],c[3]);text(x,y,s,big,k,al);}
void otext(float x,float y,const char*s,float k,int al,const uint8_t*c){int a=col[3];color(24,28,54,a*9/10);for(int i=0;i<8;i++)text(x+cosf(i*PI/4)*2.2f,y+sinf(i*PI/4)*2.2f+(i>0&&i<4?1:0),s,1,k,al);color(c[0],c[1],c[2],a);text(x,y,s,1,k,al);}
void textf(float x,float y,int big,float k,int al,const char*f,...){char b[160];va_list a;va_start(a,f);vsnprintf(b,sizeof b,f,a);va_end(a);text(x,y,b,big,k,al);}
int wrap(float x,float y,const char*s,float w,float k,int al){char l[160];int n=0,rows=0;l[0]=0;while(*s){char wd[40];int j=0;while(*s&&*s!=' '&&j<38)wd[j++]=*s++;wd[j]=0;while(*s==' ')s++;char t[210];snprintf(t,sizeof t,"%s%s%s",l,n?" ":"",wd);if(n&&tw(t,0,k)>w){text(x,y+rows*18*k,l,0,k,al);rows++;snprintf(l,sizeof l,"%s",wd);}else snprintf(l,sizeof l,"%.159s",t);n=1;}text(x,y+rows*18*k,l,0,k,al);return rows+1;}
void grad(float x0,float y0,float x1,float y1,const uint8_t*a,const uint8_t*b){if(nq+6>6000)flush2();float X[4]={x0,x1,x1,x0},Y[4]={y0,y0,y1,y1};static const int o[6]={0,1,2,0,2,3};for(int i=0;i<6;i++){int k=o[i];col3(k<2?a:b,255);v2(X[k],Y[k],WU,WV);}}
void picture(int t,float x,float y,float w,float h,float u0,float v0,float u1,float v1,int fl){flush2();float X[4]={x,x+w,x+w,x},Y[4]={y,y,y+h,y+h},U[4]={u0,u1,u1,u0},W[4]={v0,v0,v1,v1};static const int o[6]={0,1,2,0,2,3};Vtx v[6];for(int i=0;i<6;i++){int k=o[i];v[i]=(Vtx){X[k],Y[k],0,U[k],W[k],col[0],col[1],col[2],col[3]};}gfx_dyn(v,6,t,0,fl|F_NOTEST|F_NOWRITE);}
void button(float x,float y,float w,float h,bool on,const char*s,const char*r){if(on)box2(x,y,w,h,255,168,40,255);else box2(x,y,w,h,58,84,140,255);color(255,255,255,255);if(on)color(50,30,10,255);text(x+(r?10:w/2),y+h/2-9,s,0,1.05f,r?0:1);if(r){if(on)color(90,50,10,255);else color(255,226,130,255);text(x+w-10,y+h/2-9,r,0,1.05f,2);}}
void gauge(float x,float y,float w,float h,float k,int r,int g,int b){color(12,16,34,230);rect(x-2,y-2,w+4,h+4);color(60,68,96,255);rect(x,y,w,h);color(r,g,b,255);rect(x,y,w*clampf(k,0,1),h);color(255,255,255,70);rect(x,y,w*clampf(k,0,1),h*.35f);}
void panel_title(const char*s){color(255,226,130,255);text(160,PY,s,1,.62f,1);}
// ------------------------------------------------------------------ 3D
static bool fin(float x){uint32_t u;memcpy(&u,&x,4);return (u&0x7f800000)<0x49800000;} // looks at the bits, because fast math believes that broken numbers don't exist
void setcam(V3 e,float yaw,float pitch,float f){if(!fin(e.x)||!fin(e.y)||!fin(e.z)||!fin(yaw)||!fin(pitch))e=v3(0,3,9),yaw=pitch=0;if(!fin(f)||f<.05f||f>2.9f)f=50*PI/180;eye=e;fov=f;view=mm(mm(rx(-pitch),ry(-yaw)),mt(-e.x,-e.y,-e.z));gfx_camera(&view,f);}
#ifdef HOSTCAM
bool film_on,film_hud=true;V3 film_e,film_a,film_ball,film_star;float film_f; // the promo video's own camera (host/promo.h), not in the game
#endif
static void lights_off(void);void look(V3 e,V3 at,float f){
#ifdef HOSTCAM
  if(film_on)e=film_e,at=film_a,f=film_f;
#endif
  lights_off();V3 d=sub(at,e);setcam(e,yaw_to(d.x,d.z),atan2f(d.y,hypotf(d.x,d.z)),f);}
void cam_to(Cam*c,V3 e,V3 a,float f,float rate,float dt){if(!c->set||rate<=0){c->e=e;c->a=a;c->f=f;c->set=true;return;}float k=1-expf(-rate*dt);c->e=mix3(c->e,e,k);c->a=mix3(c->a,a,k);c->f=mixf(c->f,f,k);}
static float jolt_,jolt_t;void jolt(float k){if(T-jolt_t>.32f||T<jolt_t||k>jolt_)jolt_=k,jolt_t=T;}
int face_cam;
void cam_face(Cam*c,V3 p,float yaw,float side,float back,float dt){if(face_cam<2)c->set=false;face_cam=3;float f=back*1.0f,sx=cosf(yaw),sz=-sinf(yaw),dx=-sinf(yaw),dz=-cosf(yaw);cam_to(c,v3(p.x+dx*f+sx*side,1.42f,p.z+dz*f+sz*side),v3(p.x,1.16f,p.z),46*PI/180,2,dt);}
void cam_use(const Cam*c){
#ifdef HOSTCAM
  const char*q=getenv("CAM");float v[6];if(q&&sscanf(q,"%f,%f,%f,%f,%f,%f",v,v+1,v+2,v+3,v+4,v+5)==6){look(v3(v[0],v[1],v[2]),v3(v[3],v[4],v[5]),40*PI/180);return;}
#endif
  float k=jolt_*(1-(T-jolt_t)/.32f);if(k>0&&T>=jolt_t){V3 o=v3(sinf(T*97)*k,sinf(T*83+1)*k,sinf(T*71+2)*k*.5f);look(add(c->e,o),add(c->a,mul(o,.6f)),c->f);return;}look(c->e,c->a,c->f);}
bool visible(V3 p,float r){V3 v=xf(&view,p);float th=tanf(fov/2),tx=th*400/240*1.08f,d=-v.z;return d>-r&&d<gfx_far+r&&fabsf(v.x)-d*tx<r*2&&fabsf(v.y)-d*th<r*1.6f;}
bool project(V3 p,float*x,float*y){V3 v=xf(&view,p);if(v.z>-.1f)return false;float k=120/tanf(fov/2)/-v.z;*x=200+v.x*k;*y=120-v.y*k;return true;}
static int vbMod,vbSc,*mod;typedef struct{int tex,first,n,flags;float c[3],h[3];}Chunk;static struct{int n;Chunk*c;}sc[SC_N];
#include "lamps.h"
// The light on somebody: a base light, and a main light from the side where the lamps are. The shader adds the main light by how far
// a corner lies on the lamps' side of the body. place_: -2 a bright room (menus, the maker), -1 the open air, 0 and up: a scene
float gfx_la[3]={1,1,1},gfx_lk[3],gfx_lg[4];static int place_=-2;static bool lit_on;static float ld_[4];
static void lights_off(void){place_=-2;}
void lamp_light(bool on,V3 p,float s){lit_on=on;if(!on){gfx_la[0]=gfx_la[1]=gfx_la[2]=1;gfx_lk[0]=gfx_lk[1]=gfx_lk[2]=0;return;}V3 d;
  if(place_<2){static const float A[2][6]={{.86f,.87f,.93f,.30f,.27f,.20f},{.80f,.83f,.92f,.42f,.38f,.27f}};int o=place_>-2;for(int i=0;i<3;i++)gfx_la[i]=A[o][i],gfx_lk[i]=A[o][3+i];d=o?v3(.42f,.85f,.36f):v3(-.55f,.60f,.55f);}
  else{const Lamp*L=PLACE[place_].l;float k[3]={0};V3 e=add(p,v3(0,.8f*s,0));d=v3(0,.08f,0);for(int i=0;i<PLACE[place_].n;i++){V3 v=sub(v3(L[i].x,L[i].y,L[i].z),e);float q=dot(v,v),f=1/(1+q/(L[i].reach*L[i].reach));f*=f;if(f<.02f)continue;float w=f*(L[i].c[0]+L[i].c[1]+L[i].c[2])/(3*sqrtf(q+.01f));d=add(d,mul(v,w));for(int j=0;j<3;j++)k[j]+=f*L[i].c[j];}
    for(int j=0;j<3;j++){float b=.5f*(PLACE[place_].up[j]+PLACE[place_].dn[j]),K=k[j]>1.5f?1.5f:k[j];gfx_la[j]=.20f+b*1.05f+.30f*K;gfx_lk[j]=.10f+.62f*K;}
    float m=0;for(int j=0;j<3;j++)m=fmaxf(m,gfx_la[j]+gfx_lk[j]);if(m>1.20f)for(int j=0;j<3;j++)gfx_la[j]*=1.20f/m,gfx_lk[j]*=1.20f/m;} // pale skin keeps its color right under a lamp
  d=norm(d);ld_[0]=d.x*1.5f/s;ld_[1]=d.y*.50f/s;ld_[2]=d.z*1.5f/s;if(s>1.3f){ld_[0]=ld_[1]=ld_[2]=0;ld_[3]=.62f;}else ld_[3]=.42f-(ld_[0]*p.x+ld_[1]*(p.y+.75f*s)+ld_[2]*p.z);}
void part(int id,const M4*m,const uint8_t*c,float k,int tx,float du,float dv,int fl){if(rec_on)rec_part(id,m,c,k,tx,du,dv,fl);float t[4]={c[0]/255.f*k,c[1]/255.f*k,c[2]/255.f*k,1};if(lit_on)for(int j=0;j<4;j++){gfx_lg[j]=j==3?ld_[3]:0;for(int i=0;i<3;i++)gfx_lg[j]+=ld_[i]*m->m[i][j];}gfx_draw(vbMod,mod[id*2],mod[id*2+1],tx,m,t,du,dv,fl);}
void gfx_glass(int id,const M4*m){float t[4]={.80f,.93f,1,.22f};gfx_draw(vbMod,mod[id*2],mod[id*2+1],tex[TX_WHITE],m,t,0,0,F_BLEND|F_NOWRITE|F_CULL);}
void ballm(V3 p,float r,const uint8_t*c,bool low){M4 m=mm(mt(p.x,p.y,p.z),ms(r,r,r));part(low?M_BALLLOW:M_BALL,&m,c,1.05f,tex[TX_WHITE],0,0,F_CULL);}
float crowd_x;int gfx_place=-1;
// is a box anywhere in the picture? h: half its size. A little room is left for the two eyes of the 3D picture and for the crowd that jumps
static bool box_seen(const float*c,const float*h){V3 v=xf(&view,v3(c[0],c[1]+.2f,c[2]));float e[3];for(int i=0;i<3;i++)e[i]=fabsf(view.m[i][0])*(h[0]+.1f)+fabsf(view.m[i][1])*(h[1]+.3f)+fabsf(view.m[i][2])*(h[2]+.1f);float ty=tanf(fov/2)*1.02f,tx=ty*400/240+.018f,d=-v.z+e[2];return d>0&&-v.z-e[2]<gfx_far&&fabsf(v.x)-e[0]<tx*d+.25f&&fabsf(v.y)-e[1]<ty*d+.05f;}
void scene(int id){M4 I=ident();place_=gfx_place=id;for(int i=0;i<sc[id].n;i++){Chunk*c=&sc[id].c[i];if(!box_seen(c->c,c->h))continue;int g=c->flags>>5;M4 m=I;if(g){float w=crowd_x;m.m[1][3]=g==3?fabsf(sinf(T*(3.4f+w*3.6f)))*(.07f+.24f*w):(.5f+.5f*sinf(T*(1.6f+g*.5f+w*5)+g*2))*(.03f+.16f*w);} // three groups of the crowd bob in their own time
  gfx_draw(vbSc,c->first,c->n,tex[c->tex],&m,0,0,0,c->flags&31);}}
const uint8_t SKYDAY[4][3]={{214,238,250},{160,212,246},{92,170,238},{52,118,214}},SKYEVE[4][3]={{255,206,150},{240,170,160},{140,130,200},{70,80,160}};
static void clouds(bool day){static Vtx v[9*5*6];int n=0;uint32_t h=77;for(int i=0;i<9;i++){h=h*1103515245u+12345;float a=i*2*PI/9+(h>>16&255)/400.f+T*.0025f,el=.17f+(h>>8&127)/420.f,big=.055f+(h>>20&63)/900.f;for(int k=0;k<5;k++){float da=(k-2)*big*.95f,r=big*(k==2?1.15f:k==1||k==3?.92f:.60f),rr=gfx_far*.78f,ce=cosf(el);static const float o[6][2]={{-1,-1},{1,-1},{1,1},{-1,-1},{1,1},{-1,1}};
  for(int j=0;j<6;j++){float A=a+da+o[j][0]*r*1.25f,E=el+r*.35f+o[j][1]*r*.80f;uint8_t w=o[j][1]<0?day?226:236:255;v[n++]=(Vtx){eye.x+cosf(A)*ce*rr,eye.y+sinf(E)*rr,eye.z+sinf(A)*ce*rr,o[j][0]*.5f+.5f,o[j][1]*.5f+.5f,w,day?w+4>255?255:w+4:210,day?255:210,day?235:120};}}}gfx_dyn(v,n,tex[TX_BLOB],0,F_BLEND|F_NOWRITE|F_NOTEST);}
void skybox(const uint8_t c[4][3]){place_=gfx_place=-1;static const float el[4]={-.55f,.10f,.42f,1.35f};static Vtx v[12*3*6];int n=0;for(int i=0;i<12;i++)for(int j=0;j<3;j++){static const int o[6][2]={{0,0},{1,0},{1,1},{0,0},{1,1},{0,1}};for(int k=0;k<6;k++){float a=(i+o[k][0])*PI/6;int e=j+o[k][1];float r=gfx_far*.8f;v[n++]=(Vtx){eye.x+cosf(a)*cosf(el[e])*r,eye.y+sinf(el[e])*r,eye.z+sinf(a)*cosf(el[e])*r,0,0,c[e][0],c[e][1],c[e][2],255};}}gfx_dyn(v,n,tex[TX_WHITE],0,F_NOWRITE|F_NOTEST);clouds(c==SKYDAY);}
static Vtx bv[2400],sv[600],pv3[1800];static int nb,ns,np3;
void blob(V3 p,float r,int a){if(ns+6>600||!visible(p,r))return;static const float o[6][2]={{-1,-1},{1,1},{1,-1},{-1,-1},{-1,1},{1,1}};for(int k=0;k<6;k++)sv[ns++]=(Vtx){p.x+o[k][0]*r,p.y,p.z+o[k][1]*r,o[k][0]*.5f+.5f,o[k][1]*.5f+.5f,10,14,30,(uint8_t)a};}
void blobs_draw(void){if(ns)gfx_dyn(sv,ns,tex[TX_BLOB],0,F_BLEND|F_NOWRITE);ns=0;}
void billboard(V3 p,float s,const uint8_t*c,int a){if(nb+6>2400)return;V3 r=v3(view.m[0][0],view.m[0][1],view.m[0][2]),u=v3(view.m[1][0],view.m[1][1],view.m[1][2]);static const float o[6][2]={{-1,-1},{1,-1},{1,1},{-1,-1},{1,1},{-1,1}};for(int k=0;k<6;k++){V3 q=add(p,add(mul(r,o[k][0]*s),mul(u,o[k][1]*s)));bv[nb++]=(Vtx){q.x,q.y,q.z,o[k][0]*.5f+.5f,o[k][1]*.5f+.5f,c[0],c[1],c[2],(uint8_t)clampf(a,0,255)};}}
void ribbon(V3 a,V3 b,float w,const uint8_t*c,int al){V3 s=mul(norm(cross(sub(b,a),sub(eye,a))),w);V3 v[4]={sub(a,s),sub(b,s),add(b,s),add(a,s)};poly3(v,4,c,al);}
void bills_draw(bool glow){if(nb)gfx_dyn(bv,nb,tex[TX_BLOB],0,F_BLEND|F_NOWRITE|(glow?F_ADD:0));nb=0;}
void poly3(const V3*p,int n,const uint8_t*c,int a){for(int i=1;i+1<n;i++){if(np3+3>1800)return;const V3*q[3]={p,p+i,p+i+1};for(int k=0;k<3;k++)pv3[np3++]=(Vtx){q[k]->x,q[k]->y,q[k]->z,0,0,c[0],c[1],c[2],(uint8_t)clampf(a,0,255)};}}
void polys_draw(int fl){if(np3)gfx_dyn(pv3,np3,tex[TX_WHITE],0,fl);np3=0;}
typedef struct{V3 p,v;float t,life,size;uint8_t c[3];int kind;}Part;static Part pt[180];static int pn;
void spawn(V3 p,V3 v,float life,float size,const uint8_t*c,int kind){pt[pn++%180]=(Part){p,v,0,life,size,{c[0],c[1],c[2]},kind};}
static struct{V3 p;float t,s;uint8_t c[3];bool flat,on;}wave[8];static int wn_;
void shock(V3 p,float s,const uint8_t*c,bool flat){int i=wn_++&7;wave[i].p=p;wave[i].t=T;wave[i].s=s;memcpy(wave[i].c,c,3);wave[i].flat=flat;wave[i].on=true;}
static void waves_draw(void){bool any=false;for(int i=0;i<8;i++)if(wave[i].on){float k=(T-wave[i].t)/.34f;if(k<0||k>=1){wave[i].on=false;continue;}any=true;float e=1-(1-k)*(1-k),r1=wave[i].s*(.25f+.75f*e),r0=r1-wave[i].s*.26f*(1-k);if(r0<0)r0=0;V3 u=wave[i].flat?v3(1,0,0):v3(view.m[0][0],view.m[0][1],view.m[0][2]),v=wave[i].flat?v3(0,0,-1):v3(view.m[1][0],view.m[1][1],view.m[1][2]);
    for(int j=0;j<18;j++){float a=j*2*PI/18,b=a+2*PI/18;
#define WP_(a_,r_) add(wave[i].p,add(mul(u,cosf(a_)*(r_)),mul(v,sinf(a_)*(r_))))
      V3 q[4]={WP_(a,r0),WP_(a,r1),WP_(b,r1),WP_(b,r0)};poly3(q,4,wave[i].c,235*(1-k));}}if(any)polys_draw(F_BLEND|F_NOWRITE);}
void parts_clear(void){memset(wave,0,sizeof wave);jolt_=0;memset(pt,0,sizeof pt);}
void parts_step(float dt){crowd_x=approach(crowd_x,0,dt*.30f);for(int i=0;i<180;i++){Part*q=&pt[i];if(q->life<=0)continue;q->t+=dt;if(q->t>=q->life){q->life=0;continue;}if(!q->kind)q->v.y-=9*dt;if(q->kind==2){q->v=mul(q->v,1-2.0f*dt);q->v.y-=2.2f*dt;}q->p=add(q->p,mul(q->v,dt));}}
void parts_draw(void){waves_draw();for(int i=0;i<180;i++)if(pt[i].life>0){float k=pt[i].t/pt[i].life;billboard(pt[i].p,pt[i].size*(pt[i].kind==1?1+k*1.6f:pt[i].kind==2?.75f+.25f*sinf(T*14+i):1-k*.5f),pt[i].c,255*(pt[i].kind==2?clampf((1-k)*4,0,1):1-k)*(pt[i].kind==1?.7f:1));}bills_draw(false);}
static const uint8_t PARTY[6][3]={{255,84,84},{255,206,58},{74,196,255},{104,220,120},{224,120,255},{255,255,255}};
void confetti(V3 p,int n){for(int i=0;i<n;i++)spawn(add(p,v3(rnd2()*.8f,rnd()*.4f,rnd2()*.8f)),v3(rnd2()*2.6f,2.4f+rnd()*3.2f,rnd2()*2.6f),2.4f+rnd(),.07f,PARTY[irnd(6)],2);}
void fireworks(V3 p,float w){static float t;if(T<t)t=0;if(T-t<.34f)return;t=T;V3 c=add(p,v3((crnd(200)*.01f-1)*w,(crnd(200)*.01f-1)*w*.28f,0));const uint8_t*k=PARTY[crnd(6)];for(int i=0;i<20;i++){float a=i*2*PI/20,e=(i&1?1:.6f)*w*.42f;spawn(c,v3(cosf(a)*e,sinf(a)*e,(crnd(100)*.01f-.5f)*e),.9f,w*.055f,i&1?k:WHT,2);}snd(S_HOOK,.35f,.5f);snd(S_STAR,.25f,1.3f);}
void burst(V3 p,int n,float v,const uint8_t*c){for(int i=0;i<n;i++)spawn(p,v3(rnd2()*v,rnd()*v,rnd2()*v),.45f+rnd()*.2f,.06f,c,0);}
void snd(int s,float v,float p){if(s==S_CHEER||s==S_CLAP)crowd_x=fmaxf(crowd_x,s==S_CHEER?1:.6f);if(!S.sfx&&!media_hush())plat_play(s,clampf(v,0,1),0,p);}
void snd3(int s,V3 p,float v,float pitch){if(S.sfx||media_hush())return;V3 d=xf(&view,p);float l=len(d),k=v/(1+l*l*.0025f);if(k>.02f)plat_play(s,clampf(k,0,1),clampf(d.x/(l+1),-1,1)*.7f,pitch);}
void tone(void){snd(S_MENU,.4f,1);}
void core_init(void){static const char*N[TX_N]={"white","grass","dirt","court","canvas","concrete","lane","parquet","crowd","ads","camo","bball","faces","font","blob","iris","beard","jersey","net","logo","line","blades","suits","ach","letters","grape"};for(int i=0;i<TX_N;i++)tex[i]=gfx_tex(N[i],i<TX_MIPS?1:i>=TX_NET?2:0);
  int n;void*m;vbMod=gfx_vfile("models.bin",&m);mod=(int*)m+2;met=plat_load("font.met",&n);
  vbSc=gfx_vfile("scenes.bin",&m);int*q=m;for(int i=0;i<SC_N;i++){sc[i].n=*q++;sc[i].c=(Chunk*)q;q+=sc[i].n*10;}}
#ifndef __3DS__
int gfx_vfile(const char*name,void**head){int n;uint8_t*d=plat_load(name,&n);int*q=(int*)d,nh=q[1],ni=q[2],nv=q[3],nb=q[4],*b=q+5;(void)nv;uint8_t*h=(uint8_t*)(b+nb*2);uint16_t*ix=(uint16_t*)(h+nh);Vtx*v=(Vtx*)((uint8_t*)ix+((ni*2+15)&~15)),*o=malloc(ni*sizeof(Vtx));*head=h;
  for(int i=0,k=0;i<ni;i++){while(k+1<nb&&i>=b[k*2+2])k++;o[i]=v[b[k*2+1]+ix[i]];}return gfx_vbuf(o,ni);}
#endif
