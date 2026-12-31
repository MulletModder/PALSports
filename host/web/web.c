// The online PAL maker: the game's own PAL code drawn with WebGL. The page (page.html) does the menus.
#include "../../src/core.h"
bool rec_on;void rec_pal(const Look*l,const Pose*p){}void rec_part(int id,const M4*m,const uint8_t*c,float k,int tx,float du,float dv,int fl){} // no replays in the browser
#include <emscripten/emscripten.h>
#include <emscripten/html5.h>
#include <GLES2/gl2.h>
#define X_ EMSCRIPTEN_KEEPALIVE
Save S;Match M;Look*ME;bool demo;
void plat_play(int s,float v,float p,float k){}void plat_amb(int s,float v){}void plat_save(const void*d,int n){}int plat_list(const char*d,char(*o)[96],int m){return 0;}char*plat_text(const char*p){return 0;}
static uint8_t*pack;static int packn;static GLuint tx[40],vb[4],dyn,prog,fbo,rt,rd;static int ntx,nvb,uM,uT,uO,U2,uA,uK,uG;static M4 V;static float FY=1,asp=1;static int is2d;
void*plat_load(const char*n,int*s){for(int p=0;p<packn;){char*nm=(char*)pack+p;int l;memcpy(&l,pack+p+24,4);if(!strcmp(nm,n)){void*r=malloc(l);memcpy(r,pack+p+28,l);*s=l;return r;}p+=28+l;}*s=4096;uint8_t*z=calloc(1,4096);if(strstr(n,".tex")){z[0]=z[2]=1;memset(z+4,255,4);}return z;}
int gfx_tex(const char*n,int mip){char b[64];snprintf(b,64,"%s.tex",n);int s;uint8_t*d=plat_load(b,&s);glGenTextures(1,&tx[ntx]);glBindTexture(GL_TEXTURE_2D,tx[ntx]);glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA,d[0]|d[1]<<8,d[2]|d[3]<<8,0,GL_RGBA,GL_UNSIGNED_BYTE,d+4);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_LINEAR);free(d);return ntx++;}
int gfx_vbuf(const Vtx*v,int n){glGenBuffers(1,&vb[nvb]);glBindBuffer(GL_ARRAY_BUFFER,vb[nvb]);glBufferData(GL_ARRAY_BUFFER,n*sizeof(Vtx),v,GL_STATIC_DRAW);return nvb++;}
void gfx_camera(const M4*v,float f){V=*v;FY=f;is2d=0;}void gfx_2d(void){is2d=1;}
static void go_(int first,int n,int t,const M4*m,const float*c,float du,float dv,int fl){float o[16];if(is2d)return;M4 a=m?mm(V,*m):V;float f=1/tanf(FY/2),N=gfx_near,F=60;for(int j=0;j<4;j++){float x=a.m[0][j],y=a.m[1][j],z=a.m[2][j],w=j==3;o[j*4]=x*f/asp;o[j*4+1]=y*f;o[j*4+2]=(-(F+N)*z-2*F*N*w)/(F-N);o[j*4+3]=-z;}
  glUniformMatrix4fv(uM,1,0,o);if(c)glUniform4fv(uT,1,c);else glUniform4f(uT,1,1,1,1);glUniform3f(uO,du,dv,0);glUniform3fv(uA,1,gfx_la);glUniform3fv(uK,1,gfx_lk);glUniform4fv(uG,1,gfx_lg);glUniform1f(U2,fl&F_BLEND?1:0);glBindTexture(GL_TEXTURE_2D,tx[t]);
  if(fl&F_BLEND){glEnable(GL_BLEND);glBlendFuncSeparate(GL_SRC_ALPHA,fl&F_ADD?GL_ONE:GL_ONE_MINUS_SRC_ALPHA,GL_ONE,GL_ONE_MINUS_SRC_ALPHA);}else glDisable(GL_BLEND);if(fl&F_CULL)glEnable(GL_CULL_FACE);else glDisable(GL_CULL_FACE);glDepthMask(!(fl&F_NOWRITE));glDepthFunc(fl&F_NOTEST?GL_ALWAYS:GL_LEQUAL);
  glVertexAttribPointer(0,3,GL_FLOAT,0,24,0);glVertexAttribPointer(1,2,GL_FLOAT,0,24,(void*)12);glVertexAttribPointer(2,4,GL_UNSIGNED_BYTE,1,24,(void*)20);glDrawArrays(GL_TRIANGLES,first,n);}
void gfx_draw(int b,int f,int n,int t,const M4*m,const float*c,float du,float dv,int fl){glBindBuffer(GL_ARRAY_BUFFER,vb[b]);go_(f,n,t,m,c,du,dv,fl);}
void gfx_dyn(const Vtx*v,int n,int t,const float*c,int fl){glBindBuffer(GL_ARRAY_BUFFER,dyn);glBufferData(GL_ARRAY_BUFFER,n*sizeof(Vtx),v,GL_DYNAMIC_DRAW);go_(0,n,t,0,c,0,0,fl);}
static GLuint sh(int k,const char*s){GLuint x=glCreateShader(k);glShaderSource(x,1,&s,0);glCompileShader(x);return x;}
void core_init(void);void rnd_seed(uint32_t);
// L: the PAL on show. P: its pose. LT, PT: a scratch copy for the small pictures. buf: text and pixels.
#define TS 176
static Look L,LT;static int8_t P[NPOSE],PT[NPOSE];static char buf[TS*TS*4];
X_ uint8_t*w_mem(int n){return malloc(n);}X_ void*w_look(int t){return t?&LT:&L;}X_ void*w_pose(int t){return t?PT:P;}X_ char*w_buf(void){return buf;}
X_ int w_init(uint8_t*d,int n,uint32_t seed){pack=d;packn=n;EmscriptenWebGLContextAttributes a;emscripten_webgl_init_context_attributes(&a);a.alpha=1;a.antialias=1;a.preserveDrawingBuffer=1;a.majorVersion=1;EMSCRIPTEN_WEBGL_CONTEXT_HANDLE c=emscripten_webgl_create_context("#stage",&a);if(c<=0)return 0;emscripten_webgl_make_context_current(c);
  prog=glCreateProgram();glAttachShader(prog,sh(GL_VERTEX_SHADER,"attribute vec3 p;attribute vec2 u;attribute vec4 c;uniform mat4 M;uniform vec4 T;uniform vec3 O,A,K;uniform vec4 G;varying vec2 v;varying vec4 k;void main(){gl_Position=M*vec4(p,1.);k=min(c*T*vec4(A+K*clamp(dot(G,vec4(p,1.)),0.,1.),1.),1.);v=u+O.xy;}"));
  glAttachShader(prog,sh(GL_FRAGMENT_SHADER,"precision mediump float;varying vec2 v;varying vec4 k;uniform sampler2D s;uniform float B;void main(){vec4 c=texture2D(s,v)*k;if(B>.5){if(c.a<.01)discard;}else c.a=1.;gl_FragColor=c;}"));
  glBindAttribLocation(prog,0,"p");glBindAttribLocation(prog,1,"u");glBindAttribLocation(prog,2,"c");glLinkProgram(prog);glUseProgram(prog);uM=glGetUniformLocation(prog,"M");uT=glGetUniformLocation(prog,"T");uO=glGetUniformLocation(prog,"O");uA=glGetUniformLocation(prog,"A");uK=glGetUniformLocation(prog,"K");uG=glGetUniformLocation(prog,"G");U2=glGetUniformLocation(prog,"B");for(int i=0;i<3;i++)glEnableVertexAttribArray(i);glEnable(GL_DEPTH_TEST);glGenBuffers(1,&dyn);
  glPixelStorei(GL_UNPACK_ALIGNMENT,1);core_init();cast_init();rnd_seed(seed);
  glGenFramebuffers(1,&fbo);glBindFramebuffer(GL_FRAMEBUFFER,fbo);glGenTextures(1,&rt);glBindTexture(GL_TEXTURE_2D,rt);glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA,TS,TS,0,GL_RGBA,GL_UNSIGNED_BYTE,0);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_S,GL_CLAMP_TO_EDGE);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,GL_CLAMP_TO_EDGE);glFramebufferTexture2D(GL_FRAMEBUFFER,GL_COLOR_ATTACHMENT0,GL_TEXTURE_2D,rt,0);glGenRenderbuffers(1,&rd);glBindRenderbuffer(GL_RENDERBUFFER,rd);glRenderbufferStorage(GL_RENDERBUFFER,GL_DEPTH_COMPONENT16,TS,TS);glFramebufferRenderbuffer(GL_FRAMEBUFFER,GL_DEPTH_ATTACHMENT,GL_RENDERBUFFER,rd);glBindFramebuffer(GL_FRAMEBUFFER,0);return 1;}
static void begin(int w,int h){glViewport(0,0,w,h);asp=(float)w/h;glDepthMask(1);glClearColor(0,0,0,0);glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);}
X_ void w_random(int what){Look k=L;if(what!=1){random_look(&L);memcpy(L.name,k.name,12);memcpy(L.out,k.out,sizeof k.out);}if(what!=0)random_outfits(&L);}
X_ int w_ncast(void){return nnpc;}X_ void w_castname(int i){sprintf(buf,"%s|%s",npc[i%nnpc].l.name,npc[i%nnpc].kind?KINDN[npc[i%nnpc].kind]:"");}X_ void w_cast(int i){L=npc[i%nnpc].l;}X_ int w_castskill(int i){return npc[i%nnpc].skill;}
X_ void w_encode(void){pal_encode(&L,buf,200);}X_ int w_decode(void){return pal_decode(buf,&L);}
static Pose Q;static int W_,H_;
// the stage: orbit angle, height of the camera's aim, distance; talk: the mouth moves
X_ void w_draw(int w,int h,float t,float yaw,float tilt,float zoom,float aim,int outfit,int talk,int shadow){T=t;W_=w;H_=h;begin(w,h);float d=zoom*(w<h*.8f?h*.8f/w:1);V3 a=v3(0,aim,0);look(v3(sinf(yaw)*cosf(tilt)*d,aim+sinf(tilt)*d,cosf(yaw)*cosf(tilt)*d),a,30*PI/180);if(shadow){blob(v3(0,.005f,0),.55f*(1-P[12]*.004f),120);blobs_draw();}
  Q=pose0(v3(0,0,0),PI,outfit);pose_apply(&Q,P);Q.air+=0;if(talk)Q.talk=true;pal(&L,&Q);}
X_ int w_grip(int k){V3 p;if(k==2){p=pal_hand(&Q,&L,0,v3(-Q.hr.x,1.32f+height_off(&L)*.2f-Q.hr.y,-Q.hr.z));}else p=pal_hand(&Q,&L,k,v3(0,0,0));V3 v=xf(&view,p);if(v.z>-.1f)return -1;float f=H_/2/tanf(fov/2)/-v.z;int x=clampf(W_/2.f+v.x*f,0,8000),y=clampf(H_/2.f-v.y*f,0,8000);return x<<14|y;}
// moves a hand by pixels, in the plane of the screen
X_ void w_drag(int left,float dx,float dy){V3 h=pal_hand(&Q,&L,left,v3(0,0,0)),v=xf(&view,h);float f=-v.z*tanf(fov/2)*2/H_;V3 r=v3(view.m[0][0],view.m[0][1],view.m[0][2]),u=v3(view.m[1][0],view.m[1][1],view.m[1][2]),m=add(mul(r,dx*f),mul(u,-dy*f));V3 o=pal_hand(&Q,&L,left,v3(0,0,0)),ax[3]={sub(pal_hand(&Q,&L,left,v3(1,0,0)),o),sub(pal_hand(&Q,&L,left,v3(0,1,0)),o),sub(pal_hand(&Q,&L,left,v3(0,0,1)),o)};
  static float rest[2][3];float k[3]={100,50,100};for(int i=0;i<3;i++){float q=dot(m,ax[i])*k[i]+rest[left][i];int n=(int)q;rest[left][i]=q-n;P[left*3+i]=clampf(P[left*3+i]+n,-100,100);}}
// small picture of LT in the pose PT. kind 0 face, 1 whole head, 2 whole PAL, 3 bust. Pixels land in buf.
X_ void w_thumb(int kind,int outfit,float turn,int hands){int sd=LT.name[0]*7+LT.name[1]*13+LT.nose*5+LT.skin;float per=2.6f+(sd%5)*.45f;T=1.2f+per*2000-fmodf(sd*.37f,per);glBindFramebuffer(GL_FRAMEBUFFER,fbo);begin(TS,TS);float y=1.31f+height_off(&LT);bool tall=kind==1&&LT.top>18;
  float d=kind==0?1.62f:kind==1?(tall?2.75f:2.15f):kind==2?3.75f:2.7f;look(v3(sinf(turn)*d,kind==2?.95f:kind==3?1.1f:y+.06f,cosf(turn)*d),v3(0,kind==2?.84f:kind==3?1.02f:kind==1?y+(tall?.20f:.05f):y,0),30*PI/180);Pose q=pose0(v3(0,0,0),PI,outfit);pose_apply(&q,PT);if(kind<2)q.nohands=true;(void)hands;pal(&LT,&q);
  static uint8_t row[TS*4];glReadPixels(0,0,TS,TS,GL_RGBA,GL_UNSIGNED_BYTE,buf);for(int i=0;i<TS/2;i++){char*a=buf+i*TS*4,*b=buf+(TS-1-i)*TS*4;memcpy(row,a,TS*4);memcpy(a,b,TS*4);memcpy(b,row,TS*4);}glBindFramebuffer(GL_FRAMEBUFFER,0);}

void give(int i){(void)i;}int irnd(int);bool fisted(int w){(void)w;return false;}bool gear(int w,int g,const M4*m){(void)w;(void)g;(void)m;return false;}
const uint8_t*eqp(int w,int game,const uint8_t*def){(void)w;(void)game;return def;}
