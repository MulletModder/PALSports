// Tennis and ping pong: one engine, two sets of numbers.
#include "core.h"
static void wipe(void);
static int was;
typedef struct{float hw,hl,sv,net,g,base,run,reach,top,tmin,tmax,br,hy;bool pp;}R;      // half width and length, service line, net, gravity, where players stand
static const R TN={4.05f,11.25f,6.05f,.92f,9.5f,11.85f,7.1f,1.60f,2.5f,.78f,1.25f,.075f,.85f,false},PP={.76f,1.37f,1.37f,.155f,6.4f,2.0f,3.2f,.95f,1.15f,.42f,.66f,.026f,.26f,true};static const R*r;
#define TY (r->pp?.66f:0.f)
#define CX (r->pp?5.2f:0.f)
#define CZ (r->pp?-1.2f:0.f)
typedef struct{V3 p;float vx,vz,walk,speed,sw,pend,whiff;int kind,side;float err,think;}Pl;static Pl P[2];     // 0 near side (z+), 1 far side
static struct{V3 p,v;float g,spin;int last,bounce;bool live;}B;static V3 trail[10];static int phase,server,fault_,pts[2],games[2],rally,point_to,npt;static float pt;static bool bot0;static float aimv[2],toss;static Cam cam;static float slow;static bool letserve;
enum{READY,TOSS,LIVE,OVER};
static float sgn(int i){return i?-1:1;}
static float baseof(int i){return sgn(i)*r->base;}
static void setup_point(void){phase=READY;pt=0;fault_=letserve?fault_:0;B.live=false;B.spin=0;for(int i=0;i<2;i++){P[i].sw=P[i].whiff=0;P[i].pend=0;P[i].think=.3f;}
  int side=r->pp?1:((pts[0]+pts[1])&1?-1:1);for(int i=0;i<2;i++){float s=side*(i?-1:1);P[i].p=v3(i==server?s*r->hw*.35f:s*r->hw*(r->pp?.0f:.62f),0,baseof(i));P[i].side=s>0?1:-1;}rally=0;aimv[0]=aimv[1]=0;}
#ifdef STAT
int rsum,rn;
#endif
static void award(int w,const char*why){if(phase==OVER)return;if(!w&&!demo){if(why[0]=='A')S.cnt[C_ACE]++;if(r->pp&&(pts[0]&1))token(1);}
#ifdef STAT
rsum+=rally;rn++;if(rn%10==0)printf("rally avg %.1f %s\n",rsum/10.f,why),rsum=0;
#endif
phase=OVER;pt=0;point_to=w;B.live=false;if(!r->pp)replay_ask(rally>=5||rally==1);{bool mi=w!=lp();sayc(why,1.5f,mi?255:140,mi?150:240,mi?130:150);}snd(w?S_AWW:S_CLAP,.55f,1);}
static bool gamewin(int w){if(r->pp){int t=M.len;return pts[w]>=t&&pts[w]-pts[1-w]>=2;}return pts[w]>=4&&pts[w]-pts[1-w]>=2;}
static void next_point(void){letserve=false;pts[point_to]++;npt++;
  if(gamewin(point_to)){if(r->pp){char b[80];snprintf(b,80,"%d to %d against %s",pts[0],pts[1],rname(0));finish(point_to==0,b);return;}
    games[point_to]++;if(!point_to)token(1);pts[0]=pts[1]=0;server^=1;snd(S_BELL,.5f,1.2f);if(games[point_to]>=M.len){char b[80];confetti(v3(P[point_to].p.x,2.4f,P[point_to].p.z),36);snprintf(b,80,"%d to %d in games against %s",games[0],games[1],rname(0));finish(point_to==0,b);return;}sayf(1.6f,"Game to %s",point_to?rname(0):ME->name);}
  else if(r->pp&&npt%2==0)server^=1;
  setup_point();if(irnd(3)==0)chat(0,v3(CX+P[1].p.x,1.9f,CZ+P[1].p.z),r->pp?point_to?"pingpong.good":"pingpong.bad":point_to?"tennis.good":"tennis.bad",2.2f);}
// a shot: from where the ball is, to a spot on the other side, clear of the net
static void hitball(int i,float tx,float tz,float t,int kind,float over){float g=r->g*(kind==1?1.35f:kind==2?.72f:1);V3 d=sub(v3(tx,TY+r->br,tz),B.p);for(int k=0;k<14;k++){float vy=(d.y+.5f*g*t*t)/t,tn=t*fabsf(B.p.z)/(fabsf(B.p.z)+fabsf(tz)+1e-3f),y=B.p.y+vy*tn-.5f*g*tn*tn;B.v=v3(d.x/t,vy,d.z/t);if(y>TY+r->net*over+r->br*2)break;t*=1.09f;}B.g=g;B.spin=kind;B.last=i;B.bounce=0;B.live=true;rally++;}
static void swing(int i,float q,int kind,float aim){ // q: timing, -1 early to 1 late
  float s=sgn(i),good=1-fabsf(q),deep=mixf(.62f,.90f,good),t=mixf(r->tmax,r->tmin,good)/(i?M.fast:1),tx=clampf(aim*r->hw*.88f+q*r->hw*.35f*s,-r->hw*1.12f,r->hw*1.12f);int k=0;
  if(kind==1){k=1;t*=.96f;}if(kind==2){t=r->pp?1.0f:2.0f;deep=.86f;k=0;}if(kind==3){k=2;t*=1.12f;deep*=.94f;}if(kind==4){t=r->pp?.62f:1.15f;deep=r->pp?.42f:.26f;}
  hitball(i,tx,-s*r->hl*deep,t,k,kind==4?1.25f:1.12f);P[i].sw=.34f;P[i].pend=0;P[i].kind=kind;snd3(r->pp?S_PONG2:S_RACKET,v3(CX+P[i].p.x,1,CZ+P[i].p.z),.9f,1+.1f*good);
  if(good>.82f&&kind<2){static const uint8_t c[3]={255,240,150};burst(v3(CX+B.p.x,B.p.y,CZ+B.p.z),6,1.6f,c);shock(v3(CX+B.p.x,B.p.y,CZ+B.p.z),r->pp?.22f:.8f,c,false);if(i==lp())jolt(r->pp?.010f:.06f);if(i==lp()&&!demo){call_("tennis.perfect",.5f,255,226,110);}}}
// where can this player meet the ball? walks the path ahead
static bool meet(int i,float*x,float*z,float*when){V3 p=B.p,v=B.v;int b=B.bounce;float s=sgn(i),bt=0;for(float t=0;t<3;t+=1/60.f){v.y-=B.g/60;p=add(p,mul(v,1/60.f));if(p.y<TY+r->br&&v.y<0&&(!r->pp||(fabsf(p.z)<=r->hl&&fabsf(p.x)<=r->hw+.02f))){p.y=TY+r->br;v.y=-v.y*(B.spin==2?.58f:.76f);b++;if(b>1)return false;bt=t;}if(p.y<0)return false;
    if(b==1&&p.z*s>0&&((!r->pp&&v.y<.6f&&t>bt+.15f&&p.y<1.5f)||(r->pp&&p.z*s>r->hl+.28f))){*x=p.x;*z=p.z;*when=t;return true;}}return false;}
static void move(int i,float mx,float mz,float dt){Pl*p=&P[i];float k=1-expf(-12*dt);p->vx=mixf(p->vx,mx*r->run,k);p->vz=mixf(p->vz,mz*r->run,k);p->p.x+=p->vx*dt;p->p.z+=p->vz*dt;float s=sgn(i);p->p.x=clampf(p->p.x,-r->hw*(r->pp?1.75f:1.6f),r->hw*(r->pp?1.75f:1.6f));float z=p->p.z*s;z=r->pp?clampf(z,r->hl+.42f,r->hl+1.2f):clampf(z,1.2f,14.4f);p->p.z=z*s;p->speed=hypotf(p->vx,p->vz);p->walk+=dt*p->speed*(r->pp?4:2.4f);if(p->sw>0)p->sw-=dt;if(p->whiff>0)p->whiff-=dt;}
static void try_hit(int i,float dt,float aim){Pl*p=&P[i];if(p->pend<=0)return;p->pend-=dt;float s=sgn(i);if(!B.live||B.last==i||(r->pp&&B.bounce==0&&B.p.z*s<r->hl+.1f)){return;}
  float dx=B.p.x-p->p.x,ahead=(p->p.z-B.p.z)*s; // how far the ball still is in front
  if(ahead<(r->pp?.62f:.95f)&&ahead>-.7f){if(fabsf(dx)<r->reach&&B.p.y<r->top){float early=clampf((p->pend-.17f)/.20f,-1,1);p->side=dx>=0?1:-1;swing(i,early*.9f,p->kind,aim);if(i==0&&!NET&&fabsf(early)<.25f)slow=.04f;return;}p->pend=0;p->whiff=.4f;snd(S_WHOOSH,.5f,1);}
  if(p->pend<=0){p->whiff=.4f;snd(S_WHOOSH,.5f,1);}}
static void serve(int i,float q,float aim){float s=sgn(i);P[i].sw=.4f;P[i].side=1;fault_=fault_;float bad=1-q;snd3(r->pp?S_PONG2:S_RACKET,P[i].p,1,1);
  if(r->pp){B.p=v3(P[i].p.x*.9f,TY+.30f,s*(r->hl+.12f));hitball(i,clampf(aim,-1,1)*r->hw*.7f,-s*r->hl*.66f,.62f+bad*.16f,0,1.2f);B.bounce=0;return;}
  int side=P[i].side;(void)side;float cross_=(P[i].p.x>0?-1:1);B.p=v3(P[i].p.x+.2f*s,2.35f,P[i].p.z-s*.4f);float tx=cross_*r->hw*clampf(.5f+aim*cross_*.40f,.08f,.93f),tz=-s*r->sv*(.86f-bad*.1f);if(bad>.78f){if(irnd(2))tz=-s*r->sv*1.22f;else tx=cross_*r->hw*1.2f;}hitball(i,tx,tz,mixf(1.15f,.66f,q),0,1.04f);}
static void ai(int i,float dt,float*mx,float*mz,float lvl){Pl*p=&P[i];float s=sgn(i);*mx=*mz=0;float x=0,z=s*r->base,w=9;bool go=phase==LIVE&&B.live&&B.last!=i&&meet(i,&x,&z,&w);if(!go){x=phase==LIVE?-B.p.x*.12f:p->p.x;z=s*(r->pp?r->base:r->base-.5f);}
  if(go){x+=p->err-(x>p->p.x?.55f:-.55f)*(r->pp?.35f:.8f);z+=s*(r->pp?.18f:.45f);}float dx=x-p->p.x,dz=z-p->p.z,l=hypotf(dx,dz);if(l>.06f){float k=fminf(1,l*(r->pp?6:2.5f))*lvl;*mx=dx/l*k;*mz=dz/l*k;}
  if(go&&p->pend<=0&&B.last!=i&&(B.p.z-p->p.z)*s<0){float tt=(p->p.z-B.p.z)/(B.v.z+1e-3f)-(r->pp?.62f:.95f)/(fabsf(B.v.z)+1e-3f);if(tt<.17f+p->think*.16f&&tt>-.2f&&fabsf(B.p.x+B.v.x*tt-p->p.x)<r->reach*1.1f){p->pend=.17f+p->think*.16f+.02f;int k=irnd(10);p->kind=k<4?0:k<7?1:k<9?3:M.skill>0&&fabsf(P[1-i].p.z)>r->hl*.95f?4:2;if(!r->pp&&fabsf(P[1-i].p.z)<5)p->kind=2;}}}
static float aiaim(int i){float miss=(M.skill==0?.55f:M.skill==1?.30f:.14f);if(i==0)miss=.25f;else miss*=M.edge;float a=P[1-i].p.x>0?-1:1;a*=M.skill==0&&i?rnd()*.6f:.45f+rnd()*.5f;if(r->pp&&rnd()<(i==0?.09f:M.skill==0?.16f:M.skill==1?.09f:.05f))a*=1.7f;return clampf(a+rnd2()*miss,-1.27f,1.27f);}
static float ai_a[2];
static void step(float dt){B.v.y-=B.g*dt;V3 o=B.p;B.p=add(B.p,mul(B.v,dt));int near=B.p.z>0?0:1;
  if((o.z>0)!=(B.p.z>0)&&fabsf(B.p.x)<r->hw*1.2f&&B.p.y<TY+r->net&&B.p.y>TY-.05f){B.v.z*=-.12f;B.v.x*=.3f;B.p.z=o.z;snd(S_BLOCK,.4f,1.3f);}
  bool on=fabsf(B.p.x)<=r->hw+r->br&&fabsf(B.p.z)<=r->hl+r->br;
  if(B.p.y<TY+r->br&&B.v.y<0&&(!r->pp||(on&&o.y>TY-.03f))){B.p.y=TY+r->br;snd3(r->pp?S_PONG:S_BOUNCE,v3(CX+B.p.x,TY,CZ+B.p.z),.6f,1);bool first=B.bounce==0;B.bounce++;B.v.y*=-(B.spin==2?.58f:.76f);if(B.spin==1){B.v.z*=1.06f;}if(B.spin==2)B.v.z*=.86f;static const uint8_t c[3]={255,255,255};spawn(v3(CX+B.p.x,TY+.02f,CZ+B.p.z),v3(0,.1f,0),.25f,r->br*3,c,1);
    int L=B.last;if(first){bool in=on&&near!=L;if(rally==1&&!r->pp){float sx=P[L].side;(void)sx;in=in&&fabsf(B.p.z)<=r->sv+r->br&&(B.p.x>0)!=(toss>0);}
        if(!in){if(rally==1&&!fault_&&!r->pp){fault_=1;letserve=true;phase=OVER;pt=.7f;point_to=-1;B.live=false;call_("tennis.fault",1.1f,255,255,255);return;}award(1-L,near==L?"Into the net!":rally==1?"Double fault!":"Out!");}}
    else award(L,rally==1?"Ace!":near!=L?(rally>9?"What a rally!":"Point!"):"Point!");}
  else if(r->pp&&B.p.y<.05f){if(B.bounce==0)award(1-B.last,"Out!");else award(B.last,rally==1?"Ace!":rally>9?"What a rally!":"Point!");}
  if(fabsf(B.p.z)>r->hl+(r->pp?3:7)||fabsf(B.p.x)>r->hw+(r->pp?3:5)){if(B.bounce==0)award(1-B.last,"Out!");else award(B.last,"Point!");}}
static void begin(const R*q){wipe();was=-1;r=q;memset(P,0,sizeof P);memset(&cam,0,sizeof cam);pts[0]=pts[1]=games[0]=games[1]=0;npt=0;server=irnd(2);letserve=false;setup_point();sayf(1.6f,"%s to serve",server?rname(0):ME->name);}
static void start_t(void){begin(&TN);}static void start_p(void){begin(&PP);}
static int press(const Pad*p){return p->down&K_A?1:p->down&K_B?2:p->down&K_Y?3:p->down&K_X?4:0;}
// a person's PAL: the pad, plus some help in getting to the ball. The far player sees the court from the other end
static void person(int i,const Pad*p,float dt){Pl*q=&P[i];float s=sgn(i),x,z,w,mx=s*p->cx,mz=-s*p->cy;int k=press(p);if(r->pp)mz=0;if(B.live&&B.last==1-i&&meet(i,&x,&z,&w)){float help=hypotf(mx,mz)>.25f?.35f:M.skill==0?1:M.skill==1?.85f:.62f;float ox=x>q->p.x?.5f:-.5f,dx=x-ox*(r->pp?.4f:.8f)-q->p.x,dz=z+s*(r->pp?.18f:.45f)-q->p.z,l=hypotf(dx,dz);if(l>.08f){mx=mx*(1-help*.6f)+dx/l*help*fminf(1,l*2.5f);mz=mz*(1-help*.6f)+dz/l*help*fminf(1,l*2.5f);}}
      else if(hypotf(mx,mz)<.2f){float dz=s*r->base-q->p.z;mz=clampf(dz,-.6f,.6f);mx=clampf(-q->p.x*.4f,-.4f,.4f);}
      if(k&&q->pend<=0&&B.last==1-i){q->pend=.37f;q->kind=k;}try_hit(i,dt,clampf(aimv[i]*1.05f,-1.1f,1.1f));float l=hypotf(mx,mz);if(l>1)mx/=l,mz/=l;move(i,mx,mz,dt);}
static bool gamepoint(int w){return pts[w]+1>=M.len&&pts[w]+1-pts[1-w]>=2;}static bool faced;
static void update(const Pad*p,float dt){bubbles_step(dt);if(slow>0){slow-=dt;dt*=.25f;}pt+=dt;bot0=demo;float mx,mz;
  for(int i=0;i<2;i++)aimv[i]=mixf(aimv[i],human(i)?sgn(i)*pad_of(i,p)->cx:0,1-expf(-14*dt));const Pad*sp=pad_of(server,p);int k=press(sp);
  if(phase==READY||phase==TOSS){float s=sgn(server);toss=P[server].p.x;if(phase==READY){if(human(server)){if(k||(sp->touchDown))phase=TOSS,pt=0;}else if(pt>1.0f)phase=TOSS,pt=0,P[server].think=clampf(.5f+rnd2()*(M.skill==0?.24f:M.skill==1?.16f:.10f),.2f,.8f);}
    else{float full=r->pp?.9f:1.05f;bool hitit=false;float q=0;if(human(server)){if(k&&pt>.12f){hitit=true;q=1-fabsf(pt/full-.5f)*2.4f;}}else if(pt/full>P[server].think){hitit=true;q=1-fabsf(P[server].think-.5f)*2.4f;}
      if(!hitit&&pt>full){phase=READY;pt=.6f;}if(hitit){phase=LIVE;serve(server,clampf(q,0,1),human(server)?sgn(server)*sp->cx:rnd2()*.9f);P[1].err=rnd2()*(M.skill==0?.55f:.25f)*(r->pp?.35f:1);}}
    if(phase!=LIVE)B.p=v3(P[server].p.x+.22f*s,phase==TOSS?(r->pp?.95f+1.5f*pt*(0.9f-pt)*1.6f:1.15f+4.9f*pt*(1.05f-pt)*.98f):.8f,P[server].p.z-s*.35f);for(int i=0;i<10;i++)trail[i]=B.p;}
  if(phase==LIVE){if(bot0){ai(0,dt,&mx,&mz,.9f);try_hit(0,dt,ai_a[0]);{float l=hypotf(mx,mz);if(l>1)mx/=l,mz/=l;}move(0,mx,mz,dt);}else person(0,p,dt);
    static const float LV[3]={.62f,.82f,1.0f};if(NET)person(1,&PADS[1],dt);else{ai(1,dt,&mx,&mz,LV[M.skill]*M.fast);try_hit(1,dt,ai_a[1]);move(1,mx,mz,dt);}
    if(was!=B.last){was=B.last;int o=1-B.last;ai_a[o]=aiaim(o);P[o].err=(o?M.edge:1)*rnd2()*(M.skill==0?.7f:M.skill==1?.35f:.15f)*(r->pp?.3f:1)*(rnd()<(M.skill==0?.30f:M.skill==1?.15f:.07f)?2.6f:1);P[o].think=rnd2()*(M.skill==0?.9f:.5f);}
    if(B.live)for(int i=0;i<3;i++){step(dt/3);if(!B.live)break;}for(int i=9;i>0;i--)trail[i]=trail[i-1];trail[0]=B.p;}
  else for(int i=0;i<2;i++)move(i,0,0,dt);
  if(phase==OVER&&pt>1.9f){if(point_to<0){int f=fault_;setup_point();fault_=f;}else next_point();}
  float e=clampf(P[lp()].p.x,-r->hw,r->hw),cs=sgn(lp());V3 ce,ca;if(r->pp){ce=v3(CX+e*.40f,2.20f,CZ+P[lp()].p.z+.88f*cs);ca=v3(CX+e*.15f,.60f,CZ-.05f*cs);}else{ce=v3(e*.55f,5.3f,cs*fmaxf(20.2f,cs*P[lp()].p.z+8.7f));ca=v3(e*.30f,.55f,2.0f*cs);}cam_to(&cam,ce,ca,(r->pp?50:35)*PI/180,5,dt);if(r->pp&&phase==OVER&&pt>.75f&&point_to>=0&&(rally>7||gamepoint(point_to))){int w=point_to;cam_face(&cam,v3(CX+P[w].p.x,0,CZ+P[w].p.z),w?PI:0,.55f,2.0f,dt);faced=true;}else if(faced){faced=false;cam.set=false;}}
static Pose posep(int i){Pl*p=&P[i];float s=sgn(i),yaw=i?PI:0;Pose q=pose0(v3(CX+p->p.x,0,CZ+p->p.z),yaw,r->pp?O_CLUB:O_TENNIS);if(!r->pp)q.scale=i!=lp()?1.75f:1.35f;q.item=r->pp?IT_PADDLE:IT_RACKET;q.walk=p->walk;q.speed=p->speed;V3 d=sub(B.p,p->p);q.hyaw=clampf(angdiff(yaw_to(d.x,d.z),yaw),-.9f,.9f);if(phase==READY&&i!=server)q.crouch=.22f+.08f*sinf(T*5);if(phase==LIVE)q.crouch=.15f;if(!r->pp){float f=-p->vz*s,l=p->vx*s;q.lean=.10f+clampf(f*.028f,-.12f,.16f);q.side=clampf(l*.030f,-.17f,.17f);if(phase==LIVE&&p->speed<1.2f&&B.last!=i){q.air=fabsf(sinf(T*9))*.05f;q.crouch=.24f;}}
  q.hr=v3(.40f,.72f,-.12f);q.ix=-.35f;q.iz=-.5f;if(!r->pp){q.hr=v3(.20f,.80f,-.32f);q.hl=v3(-.10f,.86f,-.36f);q.ix=-.25f;q.iz=.55f;}
  float sd=p->side*s; // side of the ball as the player sees it: 1 right hand side
  sd=p->side*(i?-1:1);
  if(phase==TOSS&&i==server){float k=clampf(pt*2.2f,0,1);if(r->pp){q.hl=v3(-.16f,.80f,-.34f);q.hr=v3(.42f,.86f,-.05f);}else{q.hl=v3(-.22f,.75f+.9f*k,-.25f);q.hr=v3(.40f,1.1f+.35f*k,.22f);q.ix=.9f*k;q.hpitch=.45f*k;q.lean=-.12f*k;}}
  else if(p->pend>0||p->sw>0||p->whiff>0){float k=p->sw>0?1-p->sw/.34f:p->whiff>0?1-p->whiff/.4f:0,a=p->pend>0&&p->sw<=0?-1:mixf(-1,1.1f,smooth(k*1.5f));q.twist=(sd>0?-1:1)*a*-.55f*-1;q.twist=sd>0?-a*-.5f:a*-.5f;float an=a*1.35f;q.hr=v3(sd*(cosf(an)*.52f+.06f),.78f+.22f*fabsf(a),-.10f-sinf(an)*.46f);q.iy=0;q.ix=0;q.iz=-sd*1.25f;q.iy=-sd*an*.6f;if(p->kind==2){q.hr.y+=.25f*k;}}
  if(phase==OVER&&point_to>=0&&pt>.35f){if(point_to==i)pose_cheer(&q,pt);else pose_sad(&q,pt);}return q;}
static void top(void){app_focus=r->pp?3:14;cam_use(&cam);if(r->pp){scene(SC_CLUB);extern void tv_screen(void),club_crowd(int);tv_screen();club_crowd(4);}else{V3 b=B.p;if(TSIDE){Cam c=cam;c.e.x=-c.e.x;c.e.z=-c.e.z;c.a.x=-c.a.x;c.a.z=-c.a.z;b.x=-b.x;b.z=-b.z;cam_use(&c);} /* the stands have one good end: turn the hall around for whoever plays from the far side */
    skybox(SKYDAY);scene(SC_TENNIS);crew_things(SC_TENNIS);crew_draw(SC_TENNIS,-1);umpire_draw(b,phase==OVER&&pt<1.2f);if(TSIDE)cam_use(&cam);V3 z=P[point_to==1].p;z.y=1;rec_frame(b,z,SC_TENNIS);}
  for(int i=0;i<2;i++)blob(v3(CX+P[i].p.x,.02f,CZ+P[i].p.z),.42f,120);bool sb=phase!=OVER||B.p.y>.1f;blobs_draw();if(sb){bool on=!r->pp||(fabsf(B.p.x)<r->hw&&fabsf(B.p.z)<r->hl);float y=on?TY+.012f:.02f;ball_shadow(CX+B.p.x,y,CZ+B.p.z,B.p.y-y,r->br*(r->pp?2.4f:4.4f),0);}
  float x,z,w;if(phase==LIVE&&B.live&&B.last==1-lp()&&!r->pp&&M.skill<2&&meet(lp(),&x,&z,&w)){float R1=.30f+.05f*sinf(T*9);for(int i=0;i<18;i++){float a=-i*PI/9,b=a-PI/9;V3 v[4]={v3(x+cosf(a)*(R1-.055f),.03f,z+sinf(a)*(R1-.055f)),v3(x+cosf(a)*R1,.03f,z+sinf(a)*R1),v3(x+cosf(b)*R1,.03f,z+sinf(b)*R1),v3(x+cosf(b)*(R1-.055f),.03f,z+sinf(b)*(R1-.055f))};poly3(v,4,YELC,210);}polys_draw(F_BLEND|F_NOWRITE);}
  Pose q=posep(1);if(!r->pp&&lp()==0)q.scale*=1.36f;if(r->pp&&lp()==1&&!faced)q.ghost=1;pal(rlook(0),&q);q=posep(0);if(!r->pp&&lp()==1)q.scale*=1.36f;if(r->pp&&lp()==0&&!faced)q.ghost=1;pal(ME,&q);static const uint8_t yb[3]={220,246,70};const uint8_t*bc=r->pp?WHT:yb;ballm(v3(CX+B.p.x,B.p.y,CZ+B.p.z),r->br*(r->pp?1:1.35f),bc,true);rec_stop();
  if(phase==LIVE){for(int i=1;i<9;i++)ribbon(v3(CX+trail[i-1].x,trail[i-1].y,CZ+trail[i-1].z),v3(CX+trail[i].x,trail[i].y,CZ+trail[i].z),r->br*(1-i/10.f),bc,120-i*12);polys_draw(F_BLEND|F_NOWRITE);}if(phase==LIVE||phase==TOSS)ball_mark(v3(CX+B.p.x,B.p.y,CZ+B.p.z),r->br*1.3f);parts_draw();
  gfx_2d();static const char*PT[4]={"0","15","30","40"};char a[2][16];for(int i=0;i<2;i++){int me=pts[i],ot=pts[1-i];if(r->pp)snprintf(a[i],16,"%d",me);else if(me>=3&&ot>=3)snprintf(a[i],16,"%d  %s",games[i],me>ot?"ADV":"40");else snprintf(a[i],16,"%d  %s",games[i],PT[me>3?3:me]);}names2(ME->name,rname(0),a[0],a[1],server);if(!r->pp&&phase!=LIVE){int hi=pts[0]>pts[1]?0:1,mx_=pts[hi],df=mx_-pts[1-hi];const char*t=0;if(mx_>=3&&df>=1)t=games[hi]+1>=M.len?"Match point":hi!=server?"Break point":"Game point";else if(pts[0]>=3&&pts[0]==pts[1])t="Deuce";else if(fault_)t="Second serve";if(t)tag(200,36,t,1,YELC);}else if(rally>=4&&phase==LIVE){char k_[24];snprintf(k_,24,"Rally %d",rally);tag(348,200,k_,1,rally>9?YELC:WHT);}
  if(phase==TOSS&&server==lp()){float f=r->pp?.9f:1.05f;meter2(140,196,120,9,pt/f,.38f,.62f);}bubbles_draw();
  if(phase==READY&&server==lp())hint("A: toss the ball, then A again in the green");else if(rally<3&&npt<3)hint(r->pp?"A: topspin  B: high  Y: backspin  X: short":"A: topspin  B: lob  Y: slice  X: drop shot");}
static void score(void){char b[64];if(r->pp){snprintf(b,64,"First to %d, two ahead",M.len);bigscore(ME->name,rname(0),pts[0],pts[1],b);}else{snprintf(b,64,"First to %d game%s",M.len,M.len>1?"s":"");bigscore(ME->name,rname(0),games[0],games[1],b);static const char*PT[4]={"0","15","30","40"};int a=pts[0],c=pts[1];if(a>=3&&c>=3)snprintf(b,64,a==c?"Deuce":"Advantage %s",a>c?ME->name:rname(0));else snprintf(b,64,"%s : %s",PT[a>3?3:a],PT[c>3?3:c]);color(255,255,255,255);text(160,PY+126,b,1,1.1f,1);}
  snprintf(b,64,"%s serves",server?rname(0):ME->name);color(190,206,240,255);ntext(server?rlook(0):ME,server,160,PY+168,b,1,1,0);snprintf(b,64,"Rally: %d",rally);text(160,PY+188,b,0,1,1);}
static void map(void){float k=r->pp?68:8.6f,cx=160,cy=PY+104;static const uint8_t o1[3]={30,110,80};col3(o1,255);rect(cx-90,PY+2,180,206);color(40,96,190,255);rect(cx-r->hw*k,cy-r->hl*k,2*r->hw*k,2*r->hl*k);color(255,255,255,255);line2(cx-r->hw*k,cy-r->hl*k,cx+r->hw*k,cy-r->hl*k,2);line2(cx-r->hw*k,cy+r->hl*k,cx+r->hw*k,cy+r->hl*k,2);line2(cx-r->hw*k,cy-r->hl*k,cx-r->hw*k,cy+r->hl*k,2);line2(cx+r->hw*k,cy-r->hl*k,cx+r->hw*k,cy+r->hl*k,2);if(!r->pp){line2(cx-r->hw*k,cy-r->sv*k,cx+r->hw*k,cy-r->sv*k,1.5f);line2(cx-r->hw*k,cy+r->sv*k,cx+r->hw*k,cy+r->sv*k,1.5f);line2(cx,cy-r->sv*k,cx,cy+r->sv*k,1.5f);}else line2(cx,cy-r->hl*k,cx,cy+r->hl*k,1);
  color(230,236,250,255);rect(cx-r->hw*k-6,cy-1.5f,2*r->hw*k+12,3);for(int i=0;i<2;i++)pdot(clampf(cx+P[i].p.x*k,76,244),clampf(cy+P[i].p.z*k,PY+8,232),7,i?REDC:BLUC,0);pdot(cx+B.p.x*k,clampf(cy+B.p.z*k,PY+4,236),3.4f,YELC,0);}
static void bot(Pad*p){(void)p;}
const Sport TENNIS={"Tennis","Rallies, spins and lobs on the blue court",O_TENNIS,"1 game|2 games|4 games",{1,2,4},{"Circle Pad: run. Your PAL also helps itself get to the ball.","Swing with A: topspin, B: lob, Y: slice, X: drop shot.","Hold the Circle Pad left or right while you swing to aim.","Swing just before the ball reaches you. Early or late sends it wide.","Serve: A tosses the ball, A again when the bar is in the green.","SELECT or touch: change between Scores, Map and Media.",0},0,start_t,update,top,score,map,bot,0};
const Sport PINGPONG={"Ping pong","Quick hands, small table",O_CLUB,"5 points|7 points|11 points",{5,7,11},{"Circle Pad left and right: move. Your PAL helps itself too.","Swing with A: topspin, B: high ball, Y: backspin, X: short.","Hold left or right while you swing to aim.","Serve: A tosses the ball, A again in the green.","Win by two points. The serve changes every two points.",0},0,start_p,update,top,score,map,bot,0};
// nothing may be left over from the match before: two consoles have to start alike
static void wipe(void){memset(&B,0,sizeof B);memset(&P,0,sizeof P);memset(&ai_a,0,sizeof ai_a);memset(&aimv,0,sizeof aimv);memset(&bot0,0,sizeof bot0);memset(&cam,0,sizeof cam);memset(&fault_,0,sizeof fault_);memset(&games,0,sizeof games);memset(&letserve,0,sizeof letserve);memset(&npt,0,sizeof npt);memset(&phase,0,sizeof phase);memset(&point_to,0,sizeof point_to);memset(&pt,0,sizeof pt);memset(&pts,0,sizeof pts);memset(&rally,0,sizeof rally);memset(&server,0,sizeof server);memset(&slow,0,sizeof slow);memset(&toss,0,sizeof toss);memset(&trail,0,sizeof trail);memset(&was,0,sizeof was);}
