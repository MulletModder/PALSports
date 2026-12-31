// The promo video: pictures of the game and little scenes, in 16:9 and as large as wanted. PW PH from the environment.
// promo game SPORT SEED SKILL RIVALKIND FROM DUR FILE | promo skit NAME FROM DUR FILE   -> raw rgb0 frames, and FILE.snd with every sound
extern bool film_on,film_hud;extern V3 film_e,film_a,film_ball,film_star;extern float film_f;
static int PW=960,PH=540,PFPS=60;static FILE*pout;
static void pbegin(const char*f){if(getenv("PW"))PW=atoi(getenv("PW"));if(getenv("PH"))PH=atoi(getenv("PH"));if(getenv("PFPS"))PFPS=atoi(getenv("PFPS"));fb=malloc(PW*PH*4);zb=malloc(PW*PH*4);ASP=PW/(float)PH;FMUL=ASP/(400/240.f);nohud=true;film_hud=false;S2=PW/400.f;S2Y=(PH-240*S2)/2;
  if(!strcmp(f,"-"))pout=stdout;else{pout=fopen(f,"wb");}char b[300];snprintf(b,300,"%s.snd",f);if(strcmp(f,"-"))sndlog=fopen(b,"w");}
static void pclr(void){W=PW;Hh=PH;for(int i=0;i<PW*PH;i++)zb[i]=0;memset(fb,0,PW*PH*4);}
static void pput(void){fwrite(fb,4,PW*PH,pout);}
// the hero of the video
// FILM="ex,ey,ez, ax,ay,az, fov, kes,keb, kas,kab, rate[, dx,dy,dz per second of e]": where the camera is and looks; k..: how much of the star's and the ball's place (x and z, for the look also y) is added
static void film_step(float t){static float v[16];static int n=-1;static V3 b,s;static bool f=true;if(n<0){const char*q=getenv("FILM");n=0;if(q)for(char*c=strdup(q);*c;){v[n++]=strtof(c,&c);while(*c==','||*c==' ')c++;}}if(n<12){film_on=false;return;}
  float k=f||v[11]<=0?1:1-expf(-v[11]/PFPS);b=mix3(b,film_ball,k);s=mix3(s,film_star,k);f=false;film_e=v3(v[0]+v[7]*s.x+v[8]*b.x+v[12]*t,v[1]+v[13]*t,v[2]+v[7]*s.z+v[8]*b.z+v[14]*t);film_a=v3(v[3]+v[9]*s.x+v[10]*b.x,v[4]+v[10]*b.y,v[5]+v[9]*s.z+v[10]*b.z);film_f=v[6]*PI/180;film_on=true;}
static Look hero(void){Look l=S.pals[0];l.skin=1;l.eyes=2;l.iris=1;l.hair=12;l.haircol=4;l.top=0;l.nose=1;l.mouth=0;l.beard=0;l.glass=0;for(int i=0;i<O_N;i++){l.out[i].style=i==O_BASKET||i==O_BOXING?1:0;l.out[i].c1=1;l.out[i].c2=7;l.out[i].shoes=12;l.out[i].hat=0;}snprintf(l.name,11,"Rusty");l.name[NM_FLAGS]=0;return l;}
static int who_kind(int k){for(int i=0;i<nnpc;i++)if(npc[i].kind==k)return i;return 0;}

// ---- little scenes. t: seconds since the scene began. Eyes 0 own 1 closed 2 happy 3 wink 4 squeezed 5 wide 7 sleepy
static Look HERO;static const Look*L(int k){return k<0?&HERO:&npc[who_kind(k)].l;}
static void put(int k,Pose q){if(q.hr.y>0)blob(v3(q.pos.x,q.pos.y+.02f,q.pos.z),.42f,120-60*clampf(q.air,0,1));pal(L(k),&q);}
static bool ev(float t,float at){return t>=at&&t-1.f/PFPS<at;}
static void bg2(void){nohud=false;sky2();nohud=true;flush2();}
static float bump(float t){return t<0?0:expf(-t*7)*cosf(t*26);}
static const int CREW[7]={K_GRAPE,K_DROOL,K_VIKING,K_KERNEL,K_NERD,K_ASTRO,K_COWBOY},CIT[7]={IT_RACKET,IT_RACKET,IT_BAT,IT_BOWL,IT_PADDLE,IT_BBALL,IT_CLUB};
static void club_(int busy){skybox(SKYDAY);scene(SC_CLUB);tv_screen();singer_draw();club_crowd(busy);}
static void skit(const char*n,float t){float dt=1.f/PFPS;app_focus=3.5f;app_depth=0;gfx_near=.15f;gfx_far=60;
  if(!strcmp(n,"sleep")){ // the hero sleeps on his feet; a ball comes flying
    float hit=4.10f,a=t-hit;V3 e=t<2.8f?v3(1.9f-.25f*t,1.75f-.10f*t,11.6f-.45f*t):v3(-.95f,1.32f,9.0f-.05f*(t-2.8f));look(e,t<2.8f?v3(0,1.0f,7):v3(.10f,1.18f,7),(t<2.8f?44:36)*PI/180);club_(-1);
    Pose q=pose0(v3(0,0,7),PI-.12f,O_CLUB);float br=sinf(t*1.7f);if(a<0){q.eyes=1;q.asleep=true;q.hpitch=-.42f+.07f*br;q.lean=.10f+.02f*br;q.side=.05f*sinf(t*.8f);q.hr=v3(.27f,.50f,-.10f);q.hl=v3(-.27f,.50f,-.10f);q.mouth=13;}
    else{q.eyes=5;q.talk=true;q.squash=1-.20f*bump(a);q.side=-.38f*expf(-a*4)*cosf(a*9);q.hpitch=.12f;q.air=.20f*fmaxf(0,sinf(fminf(a*7,PI)));float s=clampf(a*8,0,1);q.hr=v3(.40f,mixf(.6f,1.22f,s),-.12f);q.hl=v3(-.40f,mixf(.6f,1.22f,s),-.12f);if(a>.75f){q.talk=false;q.mouth=7;q.hyaw=.55f*smooth((a-.75f)*4);q.hl=v3(-.2f,1.18f,-.2f);q.hr=v3(.31f,.62f,-.08f);}}
    put(-1,q);if(t>3.5f){float u=(t-3.5f)/.6f;V3 b=u<1?v3(mixf(-4.2f,-.33f,u),mixf(1.3f,1.52f,u)+.55f*sinf(u*PI),mixf(9.6f,7.1f,u)):v3(-.33f-1.3f*a,1.52f+2.5f*a-4.9f*a*a,7.1f+.5f*a);if(b.y>.08f){static const uint8_t yb[3]={220,246,70};ballm(b,.085f,yb,false);if(u<1)ribbon(b,add(b,v3(-.45f,-.05f*(1-u),.28f)),.05f,yb,120);}}
    if(ev(t,hit)){burst(v3(-.25f,1.55f,7.2f),16,2.2f,WHT);snd(S_RACKET,.5f,.8f);snd(S_PONG,1,.7f);snd(S_HEAD,.6f,.7f);}if(ev(t,3.12f))snd(S_RACKET,.7f,1);if(ev(t,hit+.12f))snd(S_HURT,.7f,1.2f);
  }else if(!strcmp(n,"guilty")){ // who was that? Everybody points at Blaze
    look(v3(-.2f+.1f*t,1.42f,16.3f-.1f*t),v3(0,1.0f,11.9f),44*PI/180);club_(-1);static const float X[7]={-.62f,.05f,1.5f,-1.45f,.82f,2.25f,-2.2f},Z[7]={12.0f,12.25f,11.5f,11.5f,11.7f,11.1f,11.2f};float p=smooth((t-.45f)*6);
    for(int i=0;i<7;i++){float s=X[i]<.05f?1:-1;Pose q=pose0(v3(X[i],0,Z[i]),PI,O_CLUB);q.item=CIT[i];q.hr=v3(.33f,.66f,-.12f);q.lean=.02f*sinf(T*2+i);if(i==1){q.item=t<.5f?IT_RACKET:IT_RACKET;q.hr=mix3(v3(.36f,1.25f,-.15f),v3(.20f,.62f,.26f),smooth((t-.35f)*5));q.eyes=t>.9f?0:5;q.hyaw=t>.7f?.45f*sinf((t-.7f)*5):0;q.mouth=t>.9f?1:12;q.hl=t>1.2f?v3(-.40f,1.05f+.03f*sinf(t*15),-.20f):v3(-.31f,.62f,-.08f);}
      else{if(X[i]>.05f)q.hl=mix3(q.hl,v3(-.52f,.98f,-.10f),p);else{q.hr=mix3(q.hr,v3(.52f,.98f,-.10f),p);q.item=0;}q.hyaw=s*-.55f*p;q.eyes=(i&1)?5:0;q.mouth=6;q.side=-.06f*s*p;}put(CREW[i],q);}
    if(ev(t,.55f)){snd(S_WHOOSH,.8f,1.1f);}if(ev(t,1.25f))snd(S_SQUEAK,.6f,.9f);
  }else if(!strcmp(n,"grin")){ // it's on
    float k=smooth(t/1.4f);look(v3(.55f-.35f*k,1.28f,8.75f-.55f*k),v3(0,1.20f,7),30*PI/180);club_(-1);Pose q=pose0(v3(0,0,7),PI,O_TENNIS);q.item=IT_RACKET;q.hpitch=-.10f;q.brow=2;q.eyes=0;q.mouth=t<.55f?6:5;float u=smooth((t-.5f)*5);q.hr=mix3(v3(.31f,.6f,-.08f),v3(.40f,1.08f,-.25f),u);q.iz=-.3f;q.squash=1+.05f*bump(t-.62f);put(-1,q);if(ev(t,.55f))snd(S_WHOOSH,.9f,1);
    if(ev(t,.62f))snd(S_REVEAL,.35f,1.5f);
  }else if(!strcmp(n,"charge")){ // everybody runs for the doors
    look(v3(0,.62f+.1f*t,15.6f+.6f*t),v3(0,1.0f,8.7f),54*PI/180);club_(-1);for(int i=0;i<8;i++){int k=i==7?-1:CREW[i];float x=i==7?0:((i&1)?1:-1)*(.75f+.55f*(i/2)),z=(i==7?10.9f:10.6f-.45f*(i/2))+(3.0f+.25f*(i%3))*t;Pose q=pose0(v3(x*(1+.12f*t),0,z),PI,i==7?O_TENNIS:CIT[i]==IT_BAT?O_BASEBALL:O_CLUB);q.item=i==7?IT_RACKET:CIT[i];float s=sinf(t*17+i*1.3f);q.walk=t*17+i*1.3f;q.speed=5;q.lean=.20f;q.air=.07f*fabsf(s);q.hr=v3(.36f,1.02f+.3f*s,-.2f);q.hl=v3(-.36f,1.02f-.3f*s,-.2f);q.talk=true;q.brow=2;put(k,q);}
    for(int i=0;i<10;i++)if(fabsf(fmodf(t+i*.031f,.31f))<dt)snd(S_STEP,.6f,.8f+.04f*i);if(ev(t,.02f)){snd(S_CHEER,1,1.1f);}
  }else if(!strcmp(n,"logo")){ // the whole gang in front of the green wall
    bg2();setcam(v3(0,1.25f,7.9f-.35f*smooth(t/1.6f)),0,.075f,34*PI/180);lamp_light(false,v3(0,0,0),1);static const int IT[7]={IT_BOWL,IT_BAT,IT_RACKET,IT_BBALL,IT_CLUB,IT_GLOVES,IT_PADDLE},O[7]={O_BOWLING,O_BASEBALL,O_TENNIS,O_BASKET,O_GOLF,O_BOXING,O_CLUB},K[7]={K_KERNEL,K_VIKING,K_GRAPE,-1,K_DROOL,K_CONQ,K_NERD};
    for(int i=0;i<7;i++){float x=(i-3)*.86f,z=-fabsf(i-3.f)*.22f,j=fabsf(sinf((t-.02f*abs(i-3))*2*PI/.9375f));Pose q=pose0(v3(x,0,z),PI-(i-3)*.10f,O[i]);q.item=IT[i];q.air=.42f*j*(i==5?.6f:1)+(i==5?.12f:0);q.hr=v3(.36f,.95f+.45f*j,-.16f);q.hl=v3(-.36f,.95f+.45f*j,-.12f);if(i==5){q.hr.z=q.hl.z=-.25f;}q.face=1;q.squash=1-.10f*(1-j)*(1-j);put(K[i],q);}
    if(ev(t,.05f)){confetti(v3(-1.6f,2.2f,0),30);confetti(v3(1.6f,2.2f,0),30);}
  }else if(!strcmp(n,"maker")){ // another PAL on every half beat
    bg2();float h=.234375f;int k=t/h;float u=t-k*h;setcam(v3(0,1.22f,3.6f-.35f*t/3.75f),0,-.035f,34*PI/180);lamp_light(false,v3(0,0,0),1);static const uint8_t R[16][9]={{1,12,4,0,2,0,0,0,1},{0,16,2,2,4,1,3,8,2},{3,2,1,5,7,2,0,0,3},{2,11,8,0,9,3,6,2,4},{0,20,5,9,1,4,0,0,5},{4,3,1,0,6,5,2,1,6},{1,14,9,12,3,6,0,0,7},{3,22,10,0,8,0,4,1,8},{0,9,3,15,5,7,0,0,9},{2,18,11,0,10,1,8,3,10},{5,1,2,18,2,2,0,0,11},{1,24,8,0,11,3,5,8,12},{3,15,1,21,0,5,0,0,13},{0,6,9,0,6,6,7,9,14},{2,13,6,26,1,7,0,0,15},{1,12,4,0,2,0,0,0,1}};
    for(int s=-1;s<=1;s++){int m=((k+s*5)%16+16)%16;const uint8_t*r=R[m];Look l=HERO;l.skin=r[0];l.hair=r[1];l.haircol=r[2];l.top=r[3]?HATID[r[3]]:0;l.topcol=(r[4]+3)&15;l.eyes=r[5]%8;l.beard=r[6];l.beardcol=r[7];l.nose=r[8]%6;l.mouth=(r[8]*5)%16;l.glass=m%5==2?1+m%3:0;l.out[O_CLUB].style=s==0&&m%2?NPLAIN+(m*7)%NSUIT:s==0&&m%4==2?FROBE+m%4:3+m%4;l.out[O_CLUB].c1=r[4];l.out[O_CLUB].c2=(r[4]+7)&15;if(m==15)l=HERO;Pose q=pose0(v3(s*1.15f,0,s?-.9f:0),PI-s*.25f,O_CLUB);q.squash=1-.16f*expf(-u*14)*cosf(u*30);int g=m%4;if(!s){q.hr=g==0?v3(.36f,1.35f,-.1f):g==1?v3(.27f,.55f,.04f):g==2?v3(.2f,.82f,-.3f):v3(.40f,.95f,-.1f);q.hl=g==2?v3(-.36f,1.35f,-.1f):g==1?v3(-.27f,.55f,.04f):v3(-.36f,.75f,-.12f);}blob(v3(q.pos.x,.01f,q.pos.z),.42f,110);pal(&l,&q);}
    if(u<dt)snd(k%2?S_CLICK:S_SWAP,.55f,.9f+.05f*(k%5));
  }else if(!strncmp(n,"ent",3)){ // ways to arrive: ent<number>.<kind>
    int e=atoi(n+3),k=atoi(strchr(n,'.')+1);bg2();Look l=*L(k);film_on=true;film_a=v3(0,1.12f+(e==15||e==8?1.3f*(1-smooth(t/1.5f)):0),0);film_e=v3(.7f,1.35f,4.9f);film_f=(e==8||e==5?42:35)*PI/180;enter_demo(e,&l,t+(e==4?.35f:e==11?.35f:e==12?.35f:e==10?.6f:e==5?.45f:e==6?.6f:e==15?.4f:.6f));film_on=false;
  }else if(!strcmp(n,"tv")){ // the club house TV and a party in front of it
    look(v3(-3.3f+.25f*t,1.35f,-1.0f+.3f*t),v3(-9,1.65f,-1),52*PI/180);club_(7);for(int i=0;i<4;i++){static const int K[4]={K_DISCO,K_NERD,K_COWBOY,K_GRAPE};float b=t*2*PI/.9375f+i*.2f;Pose q=pose0(v3(-6.7f-.25f*(i%2),0,-2.7f+i*1.1f),PI*.5f+(i%2?.5f:-.4f)+.3f*sinf(b),O_CLUB);if(i==0||i==2)q.yaw=-PI/2+PI+.35f*sinf(b)+PI;bool r=sinf(b)>0;q.air=.13f*fabsf(sinf(b));q.side=.14f*sinf(b);q.twist=.3f*sinf(b);q.hr=r?v3(.40f,1.45f,-.1f):v3(.32f,.8f,-.24f);q.hl=r?v3(-.32f,.8f,-.24f):v3(-.40f,1.45f,-.1f);q.face=1;put(K[i],q);}
  }else if(!strcmp(n,"five")){ // a high five between two friends
    bg2();setcam(v3(0,1.25f,4.6f-.3f*t),0,-.04f,34*PI/180);lamp_light(false,v3(0,0,0),1);float hit=.70f,a=t-hit,k=smooth(clampf(t/hit,0,1));for(int s=-1;s<=1;s+=2){Pose q=pose0(v3(s*mixf(2.6f,.42f,k),0,0),s<0?-PI/2-.35f:PI/2+.35f,O_CLUB);q.yaw=s<0?PI*1.5f-.45f:PI*.5f+.45f;q.walk=t*12;q.speed=a<0?4:0;q.air=.35f*fmaxf(0,sinf(clampf((t-.42f)/.56f,0,1)*PI));float up=smooth((t-.3f)*4)*(1-smooth((a-.25f)*5));V3 hi=v3(.08f,1.55f,-.40f),lo=v3(.31f,.7f,-.1f);V3 h2=v3(-.08f,1.55f,-.40f),l2=v3(-.31f,.7f,-.1f);if(s<0){q.hl=mix3(l2,h2,up);q.hr=lo;}else{q.hr=mix3(lo,hi,up);q.hl=l2;}q.face=1;q.squash=1-.08f*bump(a-.25f);if(a>.45f){float j=fabsf(sinf((a-.45f)*8));q.air=.2f*j;q.hr=v3(.36f,1.4f,-.1f);q.hl=v3(-.36f,1.4f,-.1f);q.yaw=mixf(q.yaw,PI,smooth((a-.45f)*5));}put(s<0?-1:K_VIKING,q);}
    if(a>0&&a<.3f){billboard(v3(0,1.62f,.2f),.9f*(1-a/.3f)+.2f,WHT,200*(1-a/.3f));bills_draw(true);}if(ev(t,hit)){burst(v3(0,1.65f,.2f),22,2.8f,WHT);snd(S_MITT,1,1.2f);snd(S_CLAP,.7f,1);}
  }else if(!strncmp(n,"lonely",6)){ // the Conqueror wants to play too. One scene, shot from four places: lonely1 .. lonely4 start at 0, 3.0, 4.9, 5.9
    int sh=n[6]-'0';static const float S0[5]={0,0,3.0f,4.9f,5.9f};float g=t+S0[sh];
    if(sh==1)look(v3(-3.4f+.12f*t,1.25f,15.8f-.10f*t),v3(-.35f,.95f,11.4f),46*PI/180);if(sh==2)look(v3(-1.95f,1.45f,14.95f-.10f*t),v3(-2.2f,1.38f,13.2f),32*PI/180);if(sh==3)look(v3(-1.3f,1.35f,14.5f-.08f*t),v3(1.15f,1.0f,11.3f),42*PI/180);if(sh==4)look(v3(-.6f+.2f*t,1.25f,16.5f-.25f*t),v3(-.55f,1.12f,12.0f),46*PI/180);club_(-1);bool joy=sh==4,turn=g>4.9f;
    static const float X[8]={.35f,1.1f,1.95f,2.5f,2.05f,1.2f,.55f,1.5f},Z[8]={11.8f,12.2f,12.0f,11.2f,10.4f,10.1f,10.9f,10.9f};
    for(int i=0;i<8;i++){int k=i==7?-1:CREW[i];float cx=1.4f-X[i],cz=11.15f-Z[i],yw=yaw_to(cx,cz);if(i==7)yw=PI;V3 p=v3(X[i],0,Z[i]);Pose q=pose0(p,yw,O_CLUB);float b=g*2*PI/.9375f+i;if(!turn){pose_cheer(&q,g*.8f+i*.37f);if(i==7)q.item=IT_BBALL;q.air*=.7f;}else if(!joy){q.yaw=yw+angdiff(yaw_to(-2.2f-p.x,13.2f-p.z),yw)*smooth((t-.05f*i*.6f)*5);q.eyes=i%3==1?5:0;q.mouth=12;q.hr=v3(.33f,.75f,-.1f);}
      else{float u=smooth(t/.7f);static const float A[8]={.6f,1.2f,-.55f,1.95f,-1.2f,-1.75f,2.5f,0};float tx=-.55f+1.02f*(i==7?1.0f:A[i]<0?A[i]-.55f:A[i]+.55f),tz=12.5f-.42f*fabsf(A[i])+(i==7?.1f:0);q.pos=v3(mixf(p.x,tx,u),0,mixf(p.z,tz,u));if(i==7)q.pos.x=mixf(p.x,.42f,u);q.yaw=PI;if(u<1){q.walk=t*15;q.speed=4;}if(t>.55f)pose_cheer(&q,g+i*.21f);q.item=i==7?IT_RACKET:0;}
      put(k,q);}
    {Pose q=pose0(v3(-2.2f,0,13.2f),PI-.25f,O_CLUB);float s=sinf(g*1.9f);if(!joy){q.air=.16f+.03f*s;q.hr=v3(.12f,.62f,-.24f);q.hl=v3(-.12f,.60f,-.24f);q.hpitch=-.40f;q.eyes=0;q.lean=.05f;q.fist=true;if(sh==1)q.hyaw=-.5f;if(sh==2){float u=smooth((t-.35f)*4);q.hpitch=mixf(-.42f,.02f,u);q.hyaw=mixf(-.35f,0,u);if(t>.6f&&t<1.65f)q.talk=true;else q.mouth=9;}if(sh==3)q.hpitch=0;}
      else{float u=smooth(t/.6f);q.pos=v3(mixf(-2.2f,-.55f,u),0,mixf(13.2f,12.55f,u));q.yaw=PI;q.air=.2f;if(t>.5f){float j=fabsf(sinf(t*7));q.air=.18f+.30f*j;q.hr=v3(.38f,1.40f+.1f*j,-.1f);q.hl=v3(-.38f,1.40f+.1f*j,-.1f);q.item=IT_RACKET;q.mouth=5;q.eyes=2;}}
      put(K_CONQ,q);}
    if(joy){if(ev(t,.55f)||ev(t,1.45f)){confetti(v3(-1.6f,2.6f,13),40);confetti(v3(.9f,2.6f,13),40);}if(ev(t,.5f))snd(S_CHEER,1,1);if(ev(t,.05f))snd(S_WHOOSH,.8f,1);}
    if(sh==2&&ev(t,.6f))snd(S_WAH5,1.5f,.76f);if(sh==3&&ev(t,.05f))snd(S_SQUEAK,.35f,.8f);
  }
  blobs_draw();parts_draw();}
static int promo(int c,char**v){
  if(!strcmp(v[0],"game")){int g=atoi(v[1]);run(5,0);S.pals[0]=hero();S.replays=2;S.ball=0;S.lines=2;rnd_seed(atoi(v[2]));S.skill=atoi(v[3]);demo=true;if(atoi(v[4])>0)force_rival=who_kind(atoi(v[4]));app_start(g);float from=atof(v[5]),dur=atof(v[6]);int f0=from*60;pbegin(v[7]);FILE*sl=sndlog;sndlog=0;for(int f=0;f<f0;f++)run(1,0);sndlog=sl;
    float acc=0;for(int f=0;f<dur*60;f++){stime_=f/60.;run(1,0);acc+=PFPS/60.f;if(acc<.999f)continue;acc-=1;if(!f)app_top(0);film_step(f/60.f);pclr();app_top(0);pput();if(getenv("WHERE")&&f%30==29)fprintf(stderr,"%.1f ball %.1f %.1f %.1f star %.1f %.1f %.1f\n",from+f/60.f,film_ball.x,film_ball.y,film_ball.z,film_star.x,film_star.y,film_star.z);}fclose(pout);if(sndlog)fclose(sndlog);return 0;}
  if(!strcmp(v[0],"bar")){ // promo bar MODE FROM DUR FILE : Mr X deals three things
    extern int mrx_force;extern void mrx_open(void);run(5,0);S.pals[0]=hero();S.tokens=300;S.lines=0;srand(5);film_hud=false;app_goto(25,0);mrx_open();run(30,0);mrx_force=atoi(v[1]);tap(K_A);float from=atof(v[2]),dur=atof(v[3]);for(int i=0;i<4;i++)bubble_off(i);pbegin(v[4]);FILE*sl=sndlog;sndlog=0;run((int)(from*60),0);sndlog=sl;
    float acc=0;for(int f=0;f<dur*60;f++){stime_=f/60.;run(1,0);acc+=PFPS/60.f;if(acc<.999f)continue;acc-=1;pclr();app_top(0);pput();}fclose(pout);if(sndlog)fclose(sndlog);return 0;}
  if(!strcmp(v[0],"skit")){run(5,0);HERO=hero();S.pals[0]=HERO;ME=&S.pals[0];S.replays=2;S.lines=2;demo=false;if(getenv("PLAYVID")){media_tv(true,false);}app_goto(14,0);run(30,0);parts_clear();rnd_seed(7);float from=atof(v[2]),dur=atof(v[3]);pbegin(v[4]);T=3;FILE*sl=sndlog;sndlog=0;int n0=from*PFPS+.5f,n=dur*PFPS+.5f;for(int f=0;f<n0+n;f++){float t=f/(float)PFPS;T=3+t;if(f==n0)sndlog=sl;stime_=t-from;hstep(1.f/PFPS);media_tick(1.f/PFPS);if(f<n0){nodraw=true;clr(400);skit(v[1],t);nodraw=false;}else{pclr();skit(v[1],t);pput();}parts_step(1.f/PFPS);}fclose(pout);if(sndlog)fclose(sndlog);return 0;}
  return 1;}
