// Beer pong in the club house. Aim a ring at a cup, hold A while a second ring closes in, let go when they meet.
// A sunk cup is drunk by whoever stood behind it. A bounce shot takes two cups, but the other side may swat it away.
#include "core.h"
#define BX_ -5.2f
#define BZ_ 3.9f
#define TBL .66f
#define CS 1.40f                    // cups are a size up from real ones, to read well on a small screen
#define CR (.0445f*CS)              // rim
#define TOP (TBL+.116f*CS)
#define BR .026f
#define PZ 1.80f                    // where the PALs stand
#define FULL 10
void tv_screen(void);void club_crowd(int busy);bool crowd_at(int i,V3*p,int*n);
static void wipe(void);
enum{AIM,HOLD,FLY,RIM,DONE};
typedef struct{float x,z;bool on;float wob;}Cup;
static Cam cam;static Cup cup[2][10];static int ph,who,ncup,balls_,run_[2],hitc,hit2,first_,sunk[2],perf_;static float pt,ax,az,off_,rima,rimw,rimt,sw_t,swc;static V3 bp,bv;static bool bnc,bounced,in_,fire,redeem,over_,rimmed,rimin,swat,swatai,aiset,gulp;static float tx_,tz_,aiwait;static int shot;
static struct{int x[6],y[6],n;bool on;}fl[2];
static float gauss(void){return rnd()+rnd()+rnd()-1.5f;}
static float sg(int w){return w?-1:1;}
static int left_(int s){int n=0;for(int i=0;i<ncup;i++)n+=cup[s][i].on;return n;}
static void rack(int s,int n){int r=n==10?4:n==6?3:n==3?2:1,k=0;for(int i=0;i<10;i++)cup[s][i].on=false;for(int a=0;a<r;a++)for(int c=0;c<=a;c++,k++)cup[s][k]=(Cup){(c-a*.5f)*.0995f*CS,sg(s)*(.70f+(4-r)*.05f+a*.087f*CS),true,0};} // row 0 is the point, nearest to the thrower
static int near_(int t,float x,float z,float*d){int b=-1;*d=9;for(int i=0;i<ncup;i++)if(cup[t][i].on){float e=hypotf(cup[t][i].x-x,cup[t][i].z-z);if(e<*d)*d=e,b=i;}return b;}
static void ready(void){ph=AIM;pt=0;in_=bounced=bnc=rimmed=swat=swatai=aiset=false;hitc=hit2=-1;perf_=0;sw_t=9;gulp=false;ax=0;az=-sg(who)*.86f;int c=near_(1-who,ax,az,&swc);if(c>=0&&left_(1-who)<=3)ax=0;}
static void turn(void){balls_=2;shot=0;fire=false;run_[who]=0;ready();}
static void b_start(void){wipe();memset(&cam,0,sizeof cam);ncup=M.len;rack(0,ncup);rack(1,ncup);first_=who=0;turn();balls_=1;shot=9;say("Sink their cups!",1.4f);}
static float closing(void){static const float C[3]={1.05f,.85f,.68f};return C[M.skill];}   // seconds until the ring meets the cup
static float window_(void){static const float W[3]={.060f,.042f,.030f};return W[M.skill];}
// from the hand to x,z at the height of the rims, straight or over one bounce
static V3 hand0(int w){float s=sg(w);return v3(.13f*s,1.22f,s*1.40f);}
static V3 throw_(V3 a,float x,float z,bool b){if(!b){float t=.84f;return v3((x-a.x)/t,(TOP-a.y+4.9f*t*t)/t,(z-a.z)/t);}float t1=.50f,v0=(TBL+BR-a.y)/t1+4.9f*t1,v1=.80f*(9.8f*t1-v0),t2=(v1+sqrtf(fmaxf(0,v1*v1-19.6f*(TOP-TBL-BR))))/9.8f,t=t1+.95f*t2;return v3((x-a.x)/t,v0,(z-a.z)/t);}
static void launch(float x,float z,bool b){bp=hand0(who);bv=throw_(bp,x,z,b);bnc=b;ph=FLY;pt=0;bounced=false;shot++;snd(S_WHOOSH,.4f,1.5f);if(perf_==1)snd(S_STAR,.5f,1.2f);if(fire)snd(S_FIRE,.5f,1);
  if(b){static const float R[3]={.12f,.24f,.38f};swatai=!human(1-who)&&rnd()<R[M.skill];}}
static void sink(int i){in_=true;hitc=i;ph=DONE;pt=0;int t=1-who;Cup*c=&cup[t][i];V3 z=v3(BX_+c->x,TOP+.02f,BZ_+c->z);static const uint8_t f_[2][3]={{236,160,52},{255,248,226}};snd(S_PLOP,1,1);snd(S_SPLASH,.35f,1.6f);shock(z,.17f,f_[1],false);if(perf_==1||fire)shock(z,.27f,YELC,false);for(int k=0;k<20;k++)spawn(z,v3(rnd2()*.55f,1.0f+rnd()*1.1f,rnd2()*.55f),.6f,.032f,f_[k&1],0);jolt(.016f);hold_on(.05f);
  c->on=false;if(bnc&&left_(t)){float d;hit2=near_(t,c->x,c->z,&d);cup[t][hit2].on=false;}
  int k=hit2>=0?2:1;sunk[who]+=k;run_[who]++;if(!who)token(1);snd(who==lp()?S_CHEER:S_OOH,.65f,1);const char*n=who?rname(0):ME->name;
  if(k==2)sayc("Bounce shot! Two cups!",1.3f,255,226,110);else if(perf_==1)sayc("Perfect!",1.1f,255,226,110);else if(rimmed)say("Off the rim and in!",1.1f);else sayf(1.0f,"%s sinks one!",n);
  if(!left_(t)&&!fire)confetti(z,30);}
static void miss(void){ph=DONE;pt=0;in_=false;run_[who]=0;if(swat){sayc("Swatted!",1.0f,255,150,130);return;}if(rimmed){say("So close!",.9f);snd(S_OOH,.7f,1);}else if(human(who)&&perf_)say(perf_<0?"A little early":"A little late",.9f);}
static void step(float h){V3 o=bp;bv.y-=9.8f*h;bp=add(bp,mul(bv,h));int t=1-who;
  if(!swat&&bounced&&bv.y>-.8f&&sg(t)*bp.z>.30f){bool hit_=swatai;if(human(t)&&sw_t<.16f)hit_=true;if(hit_){swat=true;bv=v3(rnd2()*1.6f,1.6f,-sg(t)*2.6f);snd(S_BLOCK,.8f,1.3f);V3 z=v3(BX_+bp.x,bp.y,BZ_+bp.z);shock(z,.30f,WHT,false);jolt(.02f);return;}}
  if(!swat)for(int i=0;i<ncup;i++){Cup*c=&cup[t][i];if(!c->on)continue;float dx=bp.x-c->x,dz=bp.z-c->z,d=hypotf(dx,dz);
      if(o.y>=TOP&&bp.y<TOP){if(d<CR*.74f){sink(i);return;}
        if(d<CR*1.02f&&!rimmed){rimmed=true;rimin=d<CR*.94f;ph=RIM;pt=0;hitc=i;rima=atan2f(dx,dz);rimw=(bv.x*cosf(rima)-bv.z*sinf(rima))>0?1:-1;rimt=.55f+.25f*rnd();c->wob=.5f;snd(S_PONG2,.6f,.7f);return;}}
      if(bp.y<TOP+.008f&&bp.y>TBL&&d<CR+BR){float l=d+1e-4f;dx/=l;dz/=l;if(o.y>=TOP-.02f){rimmed=true;bv.y=fabsf(bv.y)*.42f;bv.x=bv.x*.55f+dx*.5f;bv.z=bv.z*.55f+dz*.5f;bp.y=TOP+.010f;}else{float n=bv.x*dx+bv.z*dz;if(n<0){bv.x-=1.5f*n*dx;bv.z-=1.5f*n*dz;}bp.x=c->x+dx*(CR+BR);bp.z=c->z+dz*(CR+BR);}c->wob=.4f;snd(S_PONG2,.6f,.8f);}}
  if(bp.y<TBL+BR&&o.y>=TBL+BR&&fabsf(bp.x)<.44f&&fabsf(bp.z)<1.24f){bp.y=TBL+BR;bv.y=fabsf(bv.y)*.80f;bv.x*=.95f;bv.z*=.95f;snd(S_PONG,.8f,1);if(!bounced)shock(v3(BX_+bp.x,TBL+.006f,BZ_+bp.z),.12f,WHT,true);bounced=true;}
  if(bp.y<BR){bp.y=BR;bv.y=fabsf(bv.y)*.6f;bv.x*=.8f;bv.z*=.8f;if(bv.y>.6f)snd(S_PONG,.4f,.9f);}}
static void win_(int w){char b[90];snprintf(b,90,"%s cleared the table. %d cup%s left on the other side",w?rname(0):ME->name,left_(w),left_(w)==1?"":"s");confetti(v3(BX_,2.0f,BZ_),40);finish(w==0,b);}
static void next(void){int t=1-who,l=left_(t);const char*n=who?rname(0):ME->name;
  if(in_){if(irnd(3)==0)chat(0,v3(BX_,1.95f,BZ_-PZ),who?"beerpong.good":"beerpong.bad",1.8f);
    if(!l){if(redeem){redeem=false;over_=true;ncup=3;rack(0,3);rack(1,3);who^=1;turn();sayc("Overtime! 3 cups each",1.7f,255,226,110);snd(S_WHISTLE,.6f,1);return;}
      redeem=true;who^=1;turn();sayf(1.8f,"Last chance, %s! Don't miss!",who?rname(0):ME->name);snd(S_OOH,.7f,.9f);return;}
    if(l==6&&ncup==10)rack(t,6);else if(l==3||l==1)rack(t,l);
    if(redeem){ready();return;}
    if(run_[who]>=3){if(!fire){fire=true;sayf(1.4f,"%s is on fire!",n);snd(S_FIRE,.8f,1);}balls_=1;ready();return;}
    if(--balls_<=0){if(shot==2&&run_[who]>=2){balls_=2;shot=0;sayc("Balls back! Two more",1.2f,140,236,170);ready();return;}who^=1;turn();return;}ready();return;}
  if(redeem){win_(t);return;}fire=false;if(--balls_<=0){who^=1;turn();}else ready();}
static void ai_aim(void){int t=1-who,c[10],n=0;for(int i=0;i<ncup;i++)if(cup[t][i].on)c[n++]=i;Cup*q=&cup[t][c[irnd(n)]];static const float E[3]={.145f,.095f,.060f};float e=who&&(!demo||S.skill>2)?E[M.skill]*M.edge:.10f;if(fire)e*=1.15f;bnc=n>2&&rnd()<.08f+.07f*M.skill;if(bnc)e*=1.15f;ax=0;tx_=q->x;tz_=q->z;off_=gauss()*e;rima=gauss()*e;aiwait=1.0f+rnd()*.5f;aiset=true;}
static void b_update(const Pad*p0,float dt){pt+=dt;bubbles_step(dt);sw_t+=dt;swc-=dt;bool me=human(who);const Pad*p=pad_of(who,p0);int t=1-who;for(int s=0;s<2;s++)for(int i=0;i<ncup;i++)if(cup[s][i].wob>0)cup[s][i].wob-=dt;
  if(human(t)&&ph==FLY&&bnc&&swc<=0&&(pad_of(t,p0)->down&K_A)){sw_t=0;swc=.5f;snd(S_WHOOSH,.3f,1.8f);}
  if(ph==AIM||ph==HOLD){if(me){float g=ph==HOLD?.35f:1;ax=clampf(ax+p->cx*sg(who)*dt*.52f*g,-.40f,.40f);az=clampf(az-p->cy*sg(who)*dt*.60f*g,who?.45f:-1.20f,who?1.20f:-.45f);
        static const float G[3]={5,2.5f,1};float d;int c=near_(t,ax,az,&d);if(c>=0&&d<.062f&&hypotf(p->cx,p->cy)<.2f){float k=1-expf(-G[M.skill]*dt);ax=mixf(ax,cup[t][c].x,k);az=mixf(az,cup[t][c].z,k);}
        if(ph==AIM){if((p->down&(K_A|K_B))&&pt>.15f){bnc=p->down&K_B;ph=HOLD;pt=0;tone();}}
        else{float e=pt-closing();if(!(p->held&(K_A|K_B))||e>.32f){if(pt<.12f){ph=AIM;pt=.15f;}else{perf_=fabsf(e)<=window_()?1:e<0?-1:2;float z=az;if(perf_!=1)z+=-sg(who)*clampf(e-(e>0?window_():-window_()),-.4f,.3f)*.95f;if(perf_==2)z+=0;launch(ax,z,bnc);}}}}
      else{if(!aiset)ai_aim();ax=mixf(ax,tx_,1-expf(-5*dt));az=mixf(az,tz_,1-expf(-5*dt));if(ph==AIM&&pt>aiwait){ph=HOLD;pt=0;}else if(ph==HOLD&&pt>.55f){perf_=0;launch(tx_+rima,tz_+off_,bnc);}}}
  else if(ph==FLY){for(int i=0;i<4&&ph==FLY;i++)step(dt/4);if(ph==FLY&&(pt>2.2f||(bp.y<.05f&&pt>.9f)||(rimmed&&bp.y<TBL+.04f&&bounced)||(swat&&pt>1.5f)))miss();}
  else if(ph==RIM){Cup*c=&cup[t][hitc];float k=pt/rimt;rima+=rimw*dt*(11-5*k);float r=CR*.90f;bp=v3(c->x+sinf(rima)*r,TOP+.012f+.004f*sinf(pt*40),c->z+cosf(rima)*r);if(k>=1){if(rimin)sink(hitc);else{ph=FLY;pt=.6f;bv=v3(sinf(rima)*.75f,1.1f,cosf(rima)*.75f);bp=add(bp,v3(sinf(rima)*.05f,.01f,cosf(rima)*.05f));snd(S_PONG2,.5f,1);}}}
  else{if(!in_)for(int i=0;i<4;i++)if(pt<.8f){V3 o=bp;bv.y-=9.8f*dt/4;bp=add(bp,mul(bv,dt/4));if(bp.y<BR&&o.y>=BR-1e-3f){bp.y=BR;bv.y=fabsf(bv.y)*.55f;bv.x*=.8f;bv.z*=.8f;}else if(bp.y<TBL+BR&&o.y>=TBL+BR&&fabsf(bp.x)<.44f&&fabsf(bp.z)<1.24f){bp.y=TBL+BR;bv.y=fabsf(bv.y)*.7f;}}
    if(in_&&!gulp&&pt>.95f){gulp=true;snd(S_PLOP,.5f,.55f);}
    if(pt>(in_?1.75f:.75f)){next();}}
  // ---- the camera: behind your own cups to throw, beside the cups when the ball comes down
  int L=demo?who:lp();float s=sg(L);bool my=who==L;
  if(my){if(ph>=FLY&&pt+(ph==FLY?0:1)>.22f)cam_to(&cam,v3(BX_+s*.50f,1.36f,BZ_+s*.06f),v3(BX_,ph==DONE&&in_?1.06f:.96f,BZ_-s*1.05f),46*PI/180,ph==FLY?3.4f:4,dt);else cam_to(&cam,v3(BX_+ax*.30f,1.62f,BZ_+s*1.42f),v3(BX_+ax*.45f,.90f,BZ_-s*.80f),33*PI/180,5,dt);}
  else if(ph>=FLY&&pt+(ph==FLY?0:1)>.30f)cam_to(&cam,v3(BX_+s*.50f,1.36f,BZ_-s*.06f),v3(BX_,ph==DONE&&in_?1.06f:.96f,BZ_+s*1.05f),46*PI/180,ph==FLY?7:4,dt);
  else cam_to(&cam,v3(BX_+s*.34f,1.52f,BZ_+s*1.05f),v3(BX_-s*.06f,1.02f,BZ_-s*1.5f),42*PI/180,5,dt);}
static void cup_at(int s,V3 z,float w,float roll,const uint8_t*tint,float k){static const uint8_t red[3]={222,44,50},blu[3]={44,96,226};M4 m=mm(mt(z.x,z.y,z.z),mm(rz(w),mm(rx(roll),ms(CS*k,CS*k,CS*k))));if(!gear(s,9,&m))part(M_CUP,&m,tint?tint:eqp(s,9,s?red:blu),tint?1.25f:1,tex[TX_WHITE],0,0,F_CULL);}
static void watcher(int n,float x,float z,int i){Pose q=pose0(v3(x,0,z),-PI/2,O_CLUB);q.hyaw=clampf((bp.z-(z-BZ_))*-.4f,-.5f,.5f);if(ph==DONE&&in_&&pt<1.4f)pose_cheer(&q,pt+i*.13f);else if(ph==DONE&&rimmed)pose_sad(&q,pt);else{q.lean=.03f+.03f*sinf(T*1.3f+i*2);q.talk=!mute(n)&&fmodf(T+i*2.3f,7)<1;}blob(v3(x,.013f,z),.4f,110);pal(&npc[n].l,&q);}
static void b_top(void){app_focus=2.2f;cam_use(&cam);scene(SC_CLUB);tv_screen();club_crowd(3);int t=1-who,L=demo?who:lp();float d;int aimc=(ph<=HOLD&&who==lp()&&!demo)?near_(t,ax,az,&d):-1;if(aimc>=0&&d>CR*.8f)aimc=-1;
  for(int s=0;s<2;s++)for(int i=0;i<ncup;i++)if(cup[s][i].on){Cup*c=&cup[s][i];float w=c->wob>0?sinf(c->wob*40)*.2f*c->wob:0;static const uint8_t hl[3]={255,196,70};cup_at(s,v3(BX_+c->x,TBL,BZ_+c->z),w,0,s==t&&i==aimc?hl:0,1);}
  for(int s=0;s<2;s++){int n=sunk[1-s];if(n>FULL)n=FULL;for(int i=0;i<n;i++)cup_at(s,v3(BX_-.36f,TBL+i*.022f,BZ_+sg(s)*.40f),0,0,0,.92f);} // the empties, stacked at the side
  V3 wp;int wn;if(crowd_at(4,&wp,&wn)){int n2=(wn+11)%30;while(n2==M.rival[0]||n2==wn)n2=(n2+1)%30;if(wn!=M.rival[0])watcher(wn,BX_-1.55f,BZ_-.42f,0);watcher(n2,BX_-1.55f,BZ_+.42f,1);}
  for(int i=0;i<2;i++)blob(v3(BX_,.013f,BZ_+sg(i)*PZ),.4f,120);blobs_draw();
  bool ball=ph==FLY||ph==RIM||(ph==DONE&&!in_);if(ball&&ph!=RIM){float y=fabsf(bp.x)<.43f&&fabsf(bp.z)<1.23f&&bp.y>TBL?TBL+.006f:.02f;ball_shadow(BX_+bp.x,y,BZ_+bp.z,bp.y-y,.045f,0);}
  for(int i=0;i<2;i++){float s=sg(i);bool th=i==who;const Look*l=i?rlook(0):ME;Pose q=pose0(v3(BX_-(th?.16f*s:0),0,BZ_+s*PZ),i?PI:0,O_CLUB);V3 cupat=v3(0,0,0);bool drink=false;
    if(th){if(ph<=HOLD){q.item=IT_PBALL;float k=ph==HOLD?clampf(pt/closing(),0,1.2f):0;q.hr=v3(.25f,1.10f+.02f*sinf(T*3),-.30f+.14f*k);q.crouch=.12f*k;q.lean=.06f;}else if(ph==FLY)q.hr=v3(.22f,1.38f-fminf(.35f,pt*.6f),-.52f),q.lean=.10f;else if(ph==DONE){if(in_)pose_cheer(&q,pt);else pose_sad(&q,pt);}}
    else{q.hyaw=.08f*sinf(T);if(ph==FLY&&bnc)q.hr=v3(.28f,1.0f,-.45f),q.lean=.12f;if(sw_t<.3f&&human(i))q.hr=v3(.05f,1.05f,-.60f),q.lean=.18f;if(swat)q.hr=v3(.0f,1.12f,-.62f),q.lean=.16f;if(ph==RIM)q.face=1,q.lean=.16f;
      if(ph==DONE&&in_&&hitc>=0){drink=pt>.30f;float k=smooth(clampf((pt-.30f)*3.2f,0,1)),u=smooth(clampf((pt-.75f)*4,0,1))*(1-smooth(clampf((pt-1.45f)*5,0,1)));q.hr=v3(mixf(.26f,.10f,k),mixf(.90f,.98f+.05f*u,k),mixf(-.42f,-.34f,k));q.hpitch=.34f*u;q.lean=-.05f*u;if(pt>1.45f)q.face=1;}}
    if(i==L&&th&&ph>HOLD)continue;if(i==L&&th&&ph<=HOLD){q.ghost=1;q.hl=v3(0,-9,0);float k=ph==HOLD?clampf(pt/closing(),0,1.2f):0;V3 h=v3(cam.e.x+s*.255f,cam.e.y-.225f-.02f*k,cam.e.z-s*(.84f-.09f*k));q.scale=.62f;q.pos=v3(h.x,0,h.z);q.lean=q.crouch=0;q.hr=v3(0,h.y/.62f-height_off(l)*.8f,0);}
    pal(l,&q);if(!th&&ph==DONE&&in_){Cup*c=&cup[i][hitc];V3 a=v3(BX_+c->x,TBL,BZ_+c->z);if(!drink)cup_at(i,a,0,0,0,1);else{V3 h=pal_hand(&q,l,true,v3(0,0,0));float k=smooth(clampf((pt-.30f)*3.2f,0,1)),u=smooth(clampf((pt-.75f)*4,0,1));V3 z=mix3(a,v3(h.x,h.y-.07f,h.z),k);z.y+=sinf(k*PI)*.10f;z.z+=s*.02f*u;if(pt<1.60f)cup_at(i,z,0,(i?-1:1)*1.0f*u,0,mixf(1,.86f,k));}
      if(hit2>=0&&pt<1.0f){Cup*e=&cup[i][hit2];float k=clampf((pt-.45f)*2.2f,0,1);cup_at(i,mix3(v3(BX_+e->x,TBL,BZ_+e->z),v3(BX_-.36f,TBL+.2f,BZ_+s*.40f),smooth(k)),0,0,0,1);}}(void)cupat;}
  if(ball){V3 z=v3(BX_+bp.x,bp.y,BZ_+bp.z);ballm(z,BR,fire?YELC:WHT,true);if(ph==FLY){static const uint8_t g[3]={255,214,90},o[3]={255,120,30},w[3]={235,240,255};if(fire||perf_==1||(int)(T*60)%2==0)spawn(z,v3(rnd2()*.05f,fire?.3f:0,rnd2()*.05f),fire?.35f:.22f,fire?.05f:.022f,fire?o:perf_==1?g:w,0);}}
  if(ph==FLY)ball_mark(v3(BX_+bp.x,bp.y,BZ_+bp.z),.03f);parts_draw();gfx_2d();
  if(ph<=HOLD&&who==lp()&&!demo){V3 a=hand0(who),v=throw_(a,ax,az,ph==HOLD&&bnc);float y=a.y,tt=0,x2,y2;for(int i=0;i<44;i++){tt+=.026f;V3 q=add(a,mul(v,.026f));v.y-=9.8f*.026f;if(q.y<TBL+BR&&v.y<0){q.y=TBL+BR;v.y=-v.y*.8f;v.x*=.95f;v.z*=.95f;}a=q;if(v.y<0&&sg(who)*q.z<0&&q.y<TOP&&(sg(who)*(q.z-az))<.06f)break;if(i>5&&i%2==0&&project(v3(BX_+q.x,q.y,BZ_+q.z),&x2,&y2)){color(255,255,255,70+i*4);disc(x2,y2,1.7f);}}(void)y;
    if(project(v3(BX_+ax,TOP,BZ_+az),&x2,&y2)){float e=pt-closing();bool ok=ph==HOLD&&fabsf(e)<=window_();color(20,24,40,190);ring2(x2,y2,12.5f,4);if(ok)color(110,255,140,255);else color(255,226,90,255);ring2(x2,y2,12,2.4f);if(ph==HOLD){float r=12+38*(-e/closing());if(r<3)r=3;if(ok)color(110,255,140,255);else color(255,255,255,235);ring2(x2,y2,r,ok?3.4f:2.2f);}}}
  char a[8],b[8];snprintf(a,8,"%d",left_(0));snprintf(b,8,"%d",left_(1));names2(ME->name,rname(0),a,b,who);if(redeem||fire){box2(168,6,64,20,redeem?170:220,redeem?40:96,redeem?40:16,235);color(255,255,255,255);text(200,8,redeem?"no miss!":"on fire!",0,.86f,1);}else for(int i=0;i<balls_;i++)pdot(191+i*18,16,5,WHT,0);
  bubbles_draw();if(who==lp()&&!demo){if(ph==AIM)hint("Aim: Circle Pad   hold A: throw   hold B: bounce");else if(ph==HOLD)hint("Let go when the rings meet!");}else if(!demo&&ph==FLY&&bnc&&!swat)hint("Bounce shot! Press A to swat it");}
static void b_score(void){char b[48];snprintf(b,48,redeem?"%s: one miss and it's over":"%s throws, %d to go",who?rname(0):ME->name,balls_);bigscore(ME->name,rname(0),left_(0),left_(1),over_?"Overtime, cups still standing":"Cups still standing");color(255,255,255,255);ntext(who?rlook(0):ME,who,160,PY+132,b,1.0f,1,0);color(190,206,240,255);text(160,PY+156,"Both in: balls back.  Three in a row: on fire",0,.92f,1);text(160,PY+174,"Clear their cups, then they get a last chance",0,.92f,1);}
static void b_map(void){int L=lp();float s=sg(L),k=78,kx=112,cx=160,cy=PY+98;static const uint8_t wd[3]={112,66,38},e0[3]={34,70,170},e1[3]={170,36,42};color(20,14,12,255);rect(cx-.46f*kx-3,cy-1.24f*k-3,.92f*kx+6,2.48f*k+6);col3(wd,255);rect(cx-.46f*kx,cy-1.24f*k,.92f*kx,2.48f*k);col3(L?e0:e1,255);rect(cx-.46f*kx,cy-1.24f*k,.92f*kx,.72f*k);col3(L?e1:e0,255);rect(cx-.46f*kx,cy+.52f*k,.92f*kx,.72f*k);color(255,255,255,120);line2(cx-.46f*kx,cy,cx+.46f*kx,cy,1);
  for(int q=0;q<2;q++)for(int i=0;i<ncup;i++)if(cup[q][i].on)pdot(cx+s*cup[q][i].x*kx,cy+s*cup[q][i].z*k,5.6f,q?REDC:BLUC,0);if(ph==FLY||ph==RIM)pdot(clampf(cx+s*bp.x*kx,20,300),clampf(cy+s*bp.z*k,PY+4,236),3.4f,WHT,0);
  if(who==L&&ph<=HOLD){color(255,226,90,255);ring2(cx+s*ax*kx,cy+s*az*k,7,2);float bx=160,by=PY+176;if(fl[L].on&&fl[L].n)bx=fl[L].x[0],by=fl[L].y[0];color(0,0,0,110);disc(bx+1,by+2,9);color(255,255,255,255);disc(bx,by,8.5f);color(255,255,255,210);wrap(52,PY+60,"Flick the ball up with the stylus to throw",84,.84f,1);wrap(268,PY+60,"or use the Circle Pad and A",84,.84f,1);}}
// a flick of the stylus: where it points is the direction, how fast it goes is the length
static void b_touch(const Pad*p){int i=TSIDE;if(who!=i||ph>HOLD||!human(i)){fl[i].on=false;fl[i].n=0;return;}
  if(p->touch&&p->ty>PY){if(!fl[i].on){fl[i].on=true;fl[i].n=0;}for(int k=5;k>0;k--)fl[i].x[k]=fl[i].x[k-1],fl[i].y[k]=fl[i].y[k-1];fl[i].x[0]=p->tx;fl[i].y[0]=p->ty;if(fl[i].n<6)fl[i].n++;return;}
  if(fl[i].on){fl[i].on=false;int n=fl[i].n-1;fl[i].n=0;if(n<2)return;float dx=fl[i].x[0]-fl[i].x[n],dy=fl[i].y[n]-fl[i].y[0];float v=dy/n;if(v<2.5f)return;float x=clampf(dx/dy*1.9f,-.5f,.5f),z=.45f+clampf((v-3)/15.f,0,1)*.85f;x*=sg(i);z*=-sg(i);float d;int c=near_(1-i,x,z,&d);static const float A[3]={.70f,.55f,.40f};if(c>=0&&d<.28f){x=mixf(x,cup[1-i][c].x,A[M.skill]);z=mixf(z,cup[1-i][c].z,A[M.skill]);}ax=clampf(x,-.4f,.4f);az=z;perf_=0;launch(x,z,false);}}
void beer_aim(void){for(int i=0;i<ncup;i++)if(cup[1-who][i].on){ax=cup[1-who][i].x;az=cup[1-who][i].z;return;}}void beer_state(int*p,int*w,float*t){*p=ph;*w=who;*t=pt-closing();}static void nobot(Pad*p){(void)p;}
const Sport BEERPONG={"Beer pong","Rings, rims and root beer",O_CLUB,"6 cups|10 cups",{6,10,6},{"Circle Pad: put the yellow ring on a cup. Hold A: a second ring closes in. Let go when they meet.","Too early falls short, too late flies long.","Hold B instead for a bounce shot: two cups, but they may swat it. You can swat theirs with A.","Or flick the ball with the stylus on the Map tab.","Both balls in: balls back. Three in a row: on fire until you miss.","Clear all cups and the other side gets one last chance.",0},0,b_start,b_update,b_top,b_score,b_map,nobot,b_touch};
static void wipe(void){memset(cup,0,sizeof cup);memset(fl,0,sizeof fl);memset(run_,0,sizeof run_);memset(sunk,0,sizeof sunk);ph=who=balls_=first_=perf_=shot=0;hitc=hit2=-1;pt=ax=az=off_=rima=rimw=rimt=swc=tx_=tz_=aiwait=0;sw_t=9;bp=bv=v3(0,0,0);bnc=bounced=in_=fire=redeem=over_=rimmed=rimin=swat=swatai=aiset=gulp=false;}
