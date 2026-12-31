// The officials, the film crew, and the replays that the crew's cameras show. A replay keeps the last seconds of
// everything that a match draws with pal() and part(), and draws it again, slower and from other places.
#include "core.h"
typedef struct{V3 p;float ty;int kind;}Spot;                                          // kind: 0 camera on a tripod, 1 camera on the shoulder, 2 microphone on a pole
static const Spot SP[3][3]={{{{6.80f,0,-5.0f},.9f,0},{{-7.55f,0,-10.3f},.9f,0},{{7.85f,0,-4.0f},.9f,2}},{{{2.55f,0,-3.52f},1,1},{{-1.75f,0,-3.52f},1,1},{{-2.75f,0,-3.50f},1,2}},{{{4.7f,0,1.5f},.9f,0},{{-4.4f,0,2.3f},.9f,0},{{5.7f,0,2.2f},.9f,2}}};
static int si(int sc){return sc==SC_TENNIS?0:sc==SC_BOXING?1:sc==SC_BASEBALL?2:-1;}
static V3 watch;                                                  // what the crew looks at
static const Look*crewlook(int i){static Look l[3];static bool ok;if(!ok){ok=true;static const Look b[3]={{.skin=1,.brow=1,.nose=3,.nsize=2,.ny=3,.nx=2,.mouth=2,.msize=2,.my=3,.mx=2,.top=8,.topcol=2,.beard=6,.beardcol=2,.height=4,.build=1},{.skin=4,.eyes=1,.brow=0,.nose=1,.nsize=2,.ny=3,.nx=2,.mouth=4,.msize=2,.my=3,.mx=2,.top=8,.topcol=1,.glass=2,.glasscol=0,.height=3,.build=0},{.skin=3,.eyes=2,.brow=2,.nose=5,.nsize=2,.ny=3,.nx=2,.mouth=6,.msize=2,.my=3,.mx=2,.top=9,.topcol=0,.height=5,.build=2}};
    for(int k=0;k<3;k++){l[k]=b[k];strcpy(l[k].name,"Crew");default_outfits(&l[k]);l[k].out[O_CLUB]=(Outfit){2,15,12,k==2?10:14,k==1?0:12,0};}}return &l[i];}
void crew_draw(int sc,int skip){int s=si(sc);if(s<0)return;bool r=rec_on;rec_on=false;int W=tex[TX_WHITE];
  for(int i=0;i<3;i++){if(i==skip)continue;const Spot*c=&SP[s][i];const Look*l=crewlook(i);float dx=watch.x-c->p.x,dz=watch.z-c->p.z,y=yaw_to(dx,dz),d=hypotf(dx,dz),up=clampf(atan2f(watch.y-1.1f,d),-.25f,.6f),sn=sinf(y),cs=cosf(y);
    if(c->kind==0){V3 q0=v3(c->p.x+sn*.50f,0,c->p.z+cs*.50f);blob(v3(c->p.x,.03f,c->p.z),.40f,90);blob(v3(q0.x,.03f,q0.z),.42f,120);M4 t=mt(c->p.x,0,c->p.z),b=mm(mt(c->p.x,1.19f,c->p.z),mm(ry(y),rx(up)));part(M_TRIPOD,&t,WHT,1.1f,W,0,0,0);part(M_CAMBODY,&b,WHT,1.15f,W,0,0,0);Pose q=pose0(q0,y,O_CLUB);q.wear=3;q.lean=.10f;q.hr=v3(.17f,.98f,-.16f);q.hl=v3(-.17f,.98f+.02f*sinf(T*2),-.16f);q.hpitch=up*.6f;pal(l,&q);}
    else if(c->kind==1){blob(v3(c->p.x,.02f,c->p.z),.40f,120);Pose q=pose0(c->p,y,O_CLUB);q.wear=3;q.lean=.05f+.02f*sinf(T*1.4f+i);q.side=-.05f;q.hr=v3(.30f,1.12f,-.36f);q.hl=v3(.02f,1.02f,-.34f);q.hyaw=.10f;q.hpitch=up*.5f;pal(l,&q);M4 b=mm(mt(c->p.x+cs*.36f-sn*.02f,1.36f+height_off(l),c->p.z-sn*.36f-cs*.02f),mm(ry(y),mm(rx(up),ms(.92f,.92f,.92f))));part(M_CAMBODY,&b,WHT,1.15f,W,0,0,0);}
    else{blob(v3(c->p.x,.03f,c->p.z),.42f,120);Pose q=pose0(c->p,y,O_CLUB);q.wear=3;q.hr=v3(.24f,1.36f,-.24f);q.hl=v3(-.16f,1.44f,.02f);q.lean=-.03f;q.hpitch=.12f;pal(l,&q);V3 a=pal_hand(&q,l,false,v3(0,.02f,0));M4 b=mm(mt(a.x,a.y,a.z),mm(ry(y+.12f*sinf(T*.6f)),rx(.10f)));part(M_BOOM,&b,WHT,1.1f,W,0,0,0);}}
  blobs_draw();rec_on=r;}
void umpire_draw(V3 at,bool talk){static Look l;static bool ok;if(!ok){ok=true;l=(Look){.skin=1,.brow=2,.nose=2,.nsize=3,.ny=3,.nx=2,.mouth=6,.msize=2,.my=3,.mx=2,.top=9,.topcol=6,.beard=2,.beardcol=6,.glass=1,.glasscol=2,.height=3,.build=1};strcpy(l.name,"Umpire");default_outfits(&l);l.out[O_CLUB]=(Outfit){2,7,12,11,12,0};}
  static float hy;float y=-PI/2;hy=mixf(hy,clampf(angdiff(yaw_to(at.x+5.83f,at.z),y),-1.25f,1.25f),.12f);Pose q=pose0(v3(-5.81f,1.40f,0),y,O_CLUB);q.crouch=.42f;q.wear=2;q.hyaw=hy;q.hpitch=-.18f;q.hr=v3(.27f,.62f,-.30f);q.hl=v3(-.27f,.62f,-.30f);if(talk){q.talk=true;q.hr=v3(.62f,1.18f,-.10f);}pal(&l,&q);}
void crew_things(int sc){if(sc!=SC_TENNIS)return;int W=tex[TX_WHITE];static const float B_[4][4]={{-5.70f,.0f,-3.35f,.45f},{-5.70f,.0f,3.9f,-.35f},{-6.31f,.40f,-3.75f,0},{-6.31f,.40f,3.0f,1}};for(int i=0;i<4;i++){M4 m=mm(mt(B_[i][0],B_[i][1],B_[i][2]),ry(B_[i][3]));if(i<2){blob(v3(B_[i][0],.03f,B_[i][2]),.42f,120);part(M_DUFFEL,&m,WHT,1.1f,W,0,0,0);}else part(M_WBOTTLE,&m,WHT,1.1f,W,0,0,F_CULL);}blobs_draw();}
// ------------------------------------------------------------------ recording
#define NF 150
#define NI 34
typedef struct{uint8_t pal,c[3];union{struct{const Look*l;Pose p;}a;struct{M4 m;float k,du,dv;int id,tx,fl;}b;};}Item;typedef struct{V3 ball,star;int n;Item i[NI];}Frame;
static Frame*fr;static int head_,cnt;static float lastT,askt=-1,rt,t0,t1;static int rsc,cut_,shots[2];static Cam rcam;static V3 aim_;bool rec_on;
void rec_frame(V3 b,V3 s,int sc){
#ifdef HOSTCAM
  extern V3 film_ball,film_star;film_ball=b;film_star=s;
#endif
  watch=b;watch.y=fmaxf(.6f,b.y);rsc=sc;rec_on=false;if(S.replays%3==2||demo&&0)return;if(!fr)fr=malloc(sizeof(Frame)*NF);if(!fr||(cnt&&T-lastT<1/31.f&&T>=lastT))return;lastT=T;head_=(head_+1)%NF;if(cnt<NF)cnt++;fr[head_].n=0;fr[head_].ball=b;fr[head_].star=s;rec_on=true;}
void rec_stop(void){rec_on=false;}
static Item*slot(void){Frame*f=&fr[head_];return f->n<NI?&f->i[f->n++]:0;}
void rec_pal(const Look*l,const Pose*p){Item*i=slot();if(!i)return;i->pal=1;i->a.l=l;i->a.p=*p;}
void rec_part(int id,const M4*m,const uint8_t*c,float k,int tx,float du,float dv,int fl){Item*i=slot();if(!i)return;i->pal=0;memcpy(i->c,c,3);i->b.m=*m;i->b.k=k;i->b.du=du;i->b.dv=dv;i->b.id=id;i->b.tx=tx;i->b.fl=fl;}
void replay_reset(void){cnt=0;askt=-1;rec_on=false;}
void replay_ask(bool big){if(NET)return;int m=S.replays%3;if(m==2||askt>=0||(m==0&&irnd(big?2:7)))return;askt=.95f;}  // sometimes, always or off
bool replay_due(float dt){if(askt<0)return false;askt-=dt;if(askt>0)return false;askt=-1;if(cnt<60)return false;t1=cnt-2;t0=fmaxf(0,cnt-1-31*(rsc==SC_BASEBALL?3.4f:3.1f));rt=t0;cut_=-1;shots[0]=irnd(2);shots[1]=2+irnd(2);if(irnd(2)){int k=shots[0];shots[0]=shots[1];shots[1]=k;}rcam.set=false;snd(S_WHOOSH,.7f,.6f);return true;}
static const Frame*at_(int i){return &fr[((head_-(cnt-1)+i)%NF+NF)%NF];}
static float ease_(float a,float b,float k){return a+(b-a)*k;}
bool replay_step(const Pad*p,float dt){float k=(rt-t0)/(t1-t0+.01f);rt+=dt*31*(k>.45f&&k<.75f?.34f:.62f);if((p->down&(K_A|K_B|K_START))||p->touchDown||rt>=t1){cnt=0;snd(S_WHOOSH,.5f,1.3f);return false;}
  const Frame*f=at_((int)rt);int c=k<.5f?0:1,sh=shots[c],s=si(rsc);if(c!=cut_){cut_=c;rcam.set=false;aim_=sh<2?f->ball:f->star;}V3 tg=sh<2?rsc==SC_TENNIS?mix3(f->star,f->ball,.45f):f->ball:mix3(f->star,f->ball,rsc==SC_BASEBALL?.04f:.07f);aim_=mix3(aim_,tg,1-expf(-7*dt));V3 e;float fv;
  if(sh<2){const Spot*q=&SP[s][sh];e=q->p;e.y=rsc==SC_BOXING?1.42f:1.30f;V3 d=norm(sub(aim_,e));e=add(e,mul(d,.62f));float l=len(sub(aim_,e));fv=clampf(3.4f/fmaxf(l,1),rsc==SC_TENNIS?.50f:.16f,.75f);if(rsc==SC_BASEBALL)fv=fmaxf(fv,.30f);}
  else{float a=(sh==2?.6f:-2.2f)+k*1.5f,r=rsc==SC_BOXING?2.45f:3.7f;if(rsc==SC_BOXING)a=(sh==2?.2f:PI+.5f)+k*1.1f;e=v3(f->star.x+sinf(a)*r,rsc==SC_BOXING?.75f:.55f+k*.8f,f->star.z+cosf(a)*r);aim_.y=fmaxf(aim_.y,.8f);fv=44*PI/180;}
  cam_to(&rcam,e,aim_,fv,sh<2?9:0,dt);return true;}
void replay_top(void){app_focus=4;cam_use(&rcam);if(rsc!=SC_BOXING)skybox(SKYDAY);scene(rsc);crew_things(rsc);int sh=shots[cut_>0];watch=aim_;crew_draw(rsc,sh<2?sh:-1);if(rsc==SC_TENNIS)umpire_draw(aim_,false);int i=(int)rt;float k=rt-i;const Frame*a=at_(i),*b=at_(i+1);bool same=a->n==b->n;
  for(int j=0;j<a->n;j++)if(a->i[j].pal){V3 p=a->i[j].a.p.pos;blob(v3(p.x,p.y+.025f,p.z),.42f,120);}blobs_draw();
  for(int j=0;j<a->n;j++){const Item*x=&a->i[j],*y=same&&b->i[j].pal==x->pal?&b->i[j]:x;if(x->pal){if(y->a.l!=x->a.l)y=x;Pose q=x->a.p;const Pose*n=&y->a.p;q.pos=mix3(q.pos,n->pos,k);q.hr=mix3(q.hr,n->hr,k);q.hl=mix3(q.hl,n->hl,k);q.yaw+=angdiff(n->yaw,q.yaw)*k;
#define E_(f) q.f=ease_(q.f,n->f,k);
      E_(crouch)E_(lean)E_(side)E_(twist)E_(hyaw)E_(hpitch)E_(air)E_(ix)E_(iy)E_(iz)if(fabsf(n->walk-q.walk)<3)E_(walk)pal(x->a.l,&q);}
    else{M4 m=x->b.m;if(y->b.id==x->b.id)for(int r=0;r<3;r++)for(int c=0;c<4;c++)m.m[r][c]=ease_(m.m[r][c],y->b.m.m[r][c],k);part(x->b.id,&m,x->c,x->b.k,x->b.tx,x->b.du,x->b.dv,x->b.fl);}}
  gfx_2d();static const uint8_t bl[3]={0,0,0},rd[3]={226,44,52};para(-4,0,408,22,0,bl,255);para(-4,218,408,22,0,bl,255);para(14,28,86,20,6,bl,170);if(fmodf(T,1)<.6f){col3(rd,255);disc(28,38,5);}color(255,255,255,255);text(38,29,"REPLAY",0,1.05f,0);color(200,212,240,255);text(388,220,"A: skip",0,.95f,2);
  if(sh<2){color(255,255,255,170);for(int s=0;s<4;s++){float X=s&1?386:14,Y=s&2?210:(s?30:54),dx=s&1?-16:16,dy=s&2?-12:12;line2(X,Y,X+dx,Y,2);line2(X,Y,X,Y+dy,2);}textf(362,32,0,.95f,2,"CAM %d",sh+1);}flush2();}
