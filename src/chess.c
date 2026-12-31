// Chess at the small table in the club house. The board can be on the top screen, on the touch screen with the rival across
// from you on top, or on the touch screen while the media player keeps the top screen.
#include "core.h"
static void wipe(void);
static float rt;static int rx_,ry_;
enum{EMP,PA,KN,BI,RO,QU,KI}; // white pieces are 1..6, black ones 9..14
typedef struct{uint8_t from,to,promo,cap,flag;}Mv; // flag: 1 en passant, 2 castling, 4 pawn two squares
typedef struct{uint8_t b[64];int8_t ep;uint8_t cas,half,stm;}Pos;
#define COL(p) ((p)>>3)
#define TY(p) ((p)&7)
static const int8_t ND[8][2]={{1,2},{2,1},{2,-1},{1,-2},{-1,-2},{-2,-1},{-2,1},{-1,2}},DD[8][2]={{1,0},{-1,0},{0,1},{0,-1},{1,1},{1,-1},{-1,1},{-1,-1}};
static bool attacked(const Pos*p,int s,int by){int x=s&7,y=s>>3,c=by<<3;for(int i=0;i<8;i++){int u=x+ND[i][0],v=y+ND[i][1];if(u>=0&&u<8&&v>=0&&v<8&&p->b[v*8+u]==(c|KN))return true;}
  for(int i=0;i<8;i++){int u=x,v=y;for(int k=1;;k++){u+=DD[i][0];v+=DD[i][1];if(u<0||u>7||v<0||v>7)break;int q=p->b[v*8+u];if(!q)continue;if(COL(q)==by){int t=TY(q);if(t==QU||(i<4?t==RO:t==BI)||(k==1&&t==KI))return true;}break;}}
  int d=by?1:-1;for(int k=-1;k<2;k+=2){int u=x+k,v=y+d;if(u>=0&&u<8&&v>=0&&v<8&&p->b[v*8+u]==(c|PA))return true;}return false;} // white starts on rows 0 and 1 and moves up
static int king(const Pos*p,int c){for(int i=0;i<64;i++)if(p->b[i]==(c<<3|KI))return i;return 0;}
static bool check(const Pos*p,int c){return attacked(p,king(p,c),1-c);}
static void apply(Pos*p,Mv m){int c=p->stm,pc=p->b[m.from];p->half=(TY(pc)==PA||m.cap)?0:p->half+1;p->b[m.to]=m.promo?(c<<3|m.promo):pc;p->b[m.from]=0;if(m.flag==1)p->b[m.to+(c?8:-8)]=0;if(m.flag==2){int r=m.from&56;if((m.to&7)==6)p->b[r+5]=p->b[r+7],p->b[r+7]=0;else p->b[r+3]=p->b[r],p->b[r]=0;}
  p->ep=m.flag==4?(m.from+m.to)/2:-1;static const uint8_t CR_[4][2]={{7,1},{0,2},{63,4},{56,8}};if(m.from==4)p->cas&=~3;if(m.from==60)p->cas&=~12;for(int i=0;i<4;i++)if(m.from==CR_[i][0]||m.to==CR_[i][0])p->cas&=~CR_[i][1];p->stm^=1;}
static int gen(const Pos*p,Mv*o,bool caps){int n=0,c=p->stm;for(int s=0;s<64;s++){int pc=p->b[s];if(!pc||COL(pc)!=c)continue;int x=s&7,y=s>>3,t=TY(pc);
    #define ADD_(to_,pr,cp,fl) o[n++]=(Mv){(uint8_t)s,(uint8_t)(to_),pr,cp,fl}
    if(t==PA){int d=c?-1:1,f=s+8*d,last=c?0:7;if(!p->b[f]){if((f>>3)==last){for(int q=QU;q>=KN;q--){if(caps&&q!=QU)break;ADD_(f,q,0,0);}}else if(!caps){ADD_(f,0,0,0);if(y==(c?6:1)&&!p->b[f+8*d])ADD_(f+8*d,0,0,4);}}for(int k=-1;k<2;k+=2){int u=x+k;if(u<0||u>7)continue;int g=f+k,q=p->b[g];if(q&&COL(q)!=c){if((g>>3)==last){for(int r=QU;r>=KN;r--){if(caps&&r!=QU)break;ADD_(g,r,q,0);}}else ADD_(g,0,q,0);}else if(g==p->ep&&p->ep>=0&&(y==(c?3:4)))ADD_(g,0,(1-c)<<3|PA,1);}continue;}
    if(t==KN){for(int i=0;i<8;i++){int u=x+ND[i][0],v=y+ND[i][1];if(u<0||u>7||v<0||v>7)continue;int q=p->b[v*8+u];if(q?COL(q)!=c:!caps)ADD_(v*8+u,0,q,0);}continue;}
    for(int i=t==BI?4:0;i<(t==RO?4:8);i++){int u=x,v=y;for(;;){u+=DD[i][0];v+=DD[i][1];if(u<0||u>7||v<0||v>7)break;int q=p->b[v*8+u];if(q){if(COL(q)!=c)ADD_(v*8+u,0,q,0);break;}if(!caps)ADD_(v*8+u,0,0,0);if(t==KI)break;}}
    if(t==KI&&!caps&&s==(c?60:4)&&!attacked(p,s,1-c)){int k=c?4:1,q=c?8:2;if((p->cas&k)&&!p->b[s+1]&&!p->b[s+2]&&p->b[s+3]==(c<<3|RO)&&!attacked(p,s+1,1-c))ADD_(s+2,0,0,2);if((p->cas&q)&&!p->b[s-1]&&!p->b[s-2]&&!p->b[s-3]&&p->b[s-4]==(c<<3|RO)&&!attacked(p,s-1,1-c))ADD_(s-2,0,0,2);}}
  return n;}
static int legal(const Pos*p,Mv*o){Mv t[240];int n=gen(p,t,false),k=0;for(int i=0;i<n;i++){Pos q=*p;apply(&q,t[i]);if(!check(&q,p->stm))o[k++]=t[i];}return k;}
static const int VAL[7]={0,100,320,330,500,900,0};
static int eval(const Pos*p){int s=0,mat=0;for(int i=0;i<64;i++)if(p->b[i]&&TY(p->b[i])!=PA)mat+=VAL[TY(p->b[i])];bool end=mat<2600;
  for(int i=0;i<64;i++){int pc=p->b[i];if(!pc)continue;int c=COL(pc),t=TY(pc),x=i&7,y=c?7-(i>>3):i>>3,v=VAL[t],cx=x<4?x:7-x,cy=y<4?y:7-y,ce=cx+cy;
    if(t==PA)v+=y*y*(end?3:1)+(x==3||x==4?(y>=3?18:0):0)-(y==1&&(x==3||x==4)?14:0);else if(t==KN)v+=ce*9-(y==0?12:0);else if(t==BI)v+=ce*5-(y==0?10:0);else if(t==RO)v+=y==6?24:0;else if(t==QU)v+=ce*2;else v+=end?ce*10:(y==0?(x==6||x==2||x==1?34:0):-y*22);s+=c?-v:v;}
  return p->stm?-s:s;}
static int nodes;
static int mvs(const Mv*m,const Pos*p){return (m->cap?VAL[TY(m->cap)]*8-VAL[TY(p->b[m->from])]+2000:0)+(m->promo?m->promo*300:0);}
static void order(Mv*m,int n,const Pos*p){int k[240];for(int i=0;i<n;i++)k[i]=mvs(&m[i],p);for(int i=1;i<n;i++){Mv a=m[i];int v=k[i],j=i-1;while(j>=0&&k[j]<v){m[j+1]=m[j];k[j+1]=k[j];j--;}m[j+1]=a;k[j+1]=v;}}
static int quiet(const Pos*p,int a,int b,int d){nodes++;int e=eval(p);if(e>=b||!d)return e;if(e>a)a=e;Mv m[240];int n=gen(p,m,true);order(m,n,p);for(int i=0;i<n;i++){if(e+VAL[TY(m[i].cap)]+(m[i].promo?800:0)+150<a)continue;Pos q=*p;apply(&q,m[i]);if(check(&q,p->stm))continue;int v=-quiet(&q,-b,-a,d-1);if(v>a){a=v;if(a>=b)break;}}return a;}
static int search(const Pos*p,int d,int a,int b,int ply){if(p->half>=100)return 0;if(d<=0)return quiet(p,a,b,5);nodes++;Mv m[240];int n=gen(p,m,false),k=0;order(m,n,p);for(int i=0;i<n;i++){Pos q=*p;apply(&q,m[i]);if(check(&q,p->stm))continue;k++;int v=-search(&q,d-1,-b,-a,ply+1);if(v>a){a=v;if(a>=b)return a;}}if(!k)return check(p,p->stm)?-20000+ply:0;return a;}
#ifndef __3DS__
long chess_perft(int d,const Pos*p0){Pos s;extern void chess_setup(void*);if(!p0){chess_setup(&s);p0=&s;}Mv m[240];int n=legal(p0,m);if(d<=1)return n;long t=0;for(int i=0;i<n;i++){Pos q=*p0;apply(&q,m[i]);t+=chess_perft(d-1,&q);}return t;}
void chess_fen(void*v,const char*f){Pos*p=v;memset(p,0,sizeof*p);p->ep=-1;int x=0,y=7;for(;*f&&*f!=' ';f++){if(*f=='/')x=0,y--;else if(*f>='1'&&*f<='8')x+=*f-'0';else{const char*L=" pnbrqk";int c=*f>='a';char l=*f|32;p->b[y*8+x++]=c<<3|(strchr(L,l)-L);}}if(*f)f++;p->stm=*f=='b';while(*f&&*f!=' ')f++;if(*f)f++;for(;*f&&*f!=' ';f++)p->cas|=*f=='K'?1:*f=='Q'?2:*f=='k'?4:*f=='q'?8:0;if(*f)f++;if(*f>='a'&&*f<='h')p->ep=(f[1]-'1')*8+*f-'a';}
#endif
void chess_setup(void*v){Pos*p=v;static const uint8_t R[8]={RO,KN,BI,QU,KI,BI,KN,RO};memset(p,0,sizeof*p);for(int i=0;i<8;i++){p->b[i]=R[i];p->b[8+i]=PA;p->b[48+i]=8|PA;p->b[56+i]=8|R[i];}p->ep=-1;p->cas=15;}
// ------------------------------------------------------------------ the match
#define CX 0.f
#define CZ 9.9f
#define TOPY .6605f
static Pos P;static Mv mv[240],last;static int nmv,cur,held_,phase,nh,ri,nrm,bestv;static Mv rm[240],bestm;static uint32_t hist[300];static float ph_t,anim,clk[2],think;static uint8_t capd[2][16];static int ncap[2];static bool haslast,wascheck;static Cam cam;static int view_;static float touch_t;
static bool capt;enum{C_YOU,C_MOVE,C_THINK,C_PROMO,C_END};
static uint32_t hash(void){uint32_t h=2166136261u;const uint8_t*b=(const uint8_t*)&P;for(int i=0;i<64;i++)h=(h^b[i])*16777619u;return (h^(P.stm+P.cas*2+(P.ep+1)*32))*16777619u;}
static int L_(void){return lp();}
static V3 sq(int s){return v3(CX+((s&7)-3.5f)*.12f,TOPY,CZ-((s>>3)-3.5f)*.12f);}
static void refresh(void){nmv=legal(&P,mv);held_=-1;}
static void begin_turn(void){refresh();int c=P.stm;bool ch=check(&P,c);wascheck=ch;hist[nh<300?nh++:299]=hash();int rep=0;for(int i=0;i<nh;i++)rep+=hist[i]==hist[nh-1];int big=0,minor=0;for(int i=0;i<64;i++){int t=TY(P.b[i]);if(t==PA||t==RO||t==QU)big++;else if(t==KN||t==BI)minor++;}
  char b[96];if(!nmv){phase=C_END;if(ch){snprintf(b,96,c?"Checkmate in %d moves against %s":"%2$s has you in checkmate after %1$d moves",(nh+1)/2,rname(0));sayc("Checkmate!",2,255,226,110);snd(c!=lp()?S_CHEER:S_AWW,1,1);if(c)token(1);finish(c?1:0,b);}else finish(2,"Stalemate: no move left, and no check");return;}
  if(rep>=3||P.half>=100||(!big&&minor<2)){phase=C_END;finish(2,rep>=3?"The same position three times":P.half>=100?"Fifty moves without a capture":"Not enough pieces left to win");return;}
  if(ch){call_("chess.call.check",1.2f,255,170,120);snd(S_BELL,.5f,1.4f);if(irnd(2))chat(0,v3(0,1.8f,8.6f),c?"chess.trouble":"chess.check",2);}ph_t=0;if(human(c))phase=C_YOU;else{phase=C_THINK;nrm=nmv;memcpy(rm,mv,sizeof(Mv)*nmv);order(rm,nrm,&P);ri=0;bestv=-99999;think=.7f+rnd()*(M.skill==0?1.f:1.8f);}}
static void domove(Mv m){last=m;haslast=true;if(m.cap){int c=P.stm;if(ncap[c]<16)capd[c][ncap[c]++]=TY(m.cap);snd(S_BLOCK,.7f,1.3f);capt=true;if(irnd(3)==0)chat(0,v3(0,1.8f,8.6f),c?"chess.take":"chess.lost",2);}else snd(S_CLICK,.9f,.7f);phase=C_MOVE;anim=0;ph_t=0;if(m.promo){call_("chess.call.queen",1.2f,255,226,110);snd(S_STAR,1,1);}}
static void start(void){wipe();chess_setup(&P);nh=ncap[0]=ncap[1]=0;haslast=false;cur=12;memset(&cam,0,sizeof cam);clk[0]=clk[1]=M.len*60;view_=M.mode;if(!demo&&view_)S.bot3=1;begin_turn();if(!demo)chat(0,v3(0,1.8f,8.6f),"chess.start",2.6f);}
static void choose(int s){cur=s;if(phase!=C_YOU)return;if(held_>=0){for(int i=0;i<nmv;i++)if(mv[i].from==held_&&mv[i].to==s){Mv m=mv[i];held_=-1;domove(m);return;}}int p=P.b[s];if(p&&COL(p)==P.stm){if(held_==s)held_=-1;else{held_=s;bool any=false;for(int i=0;i<nmv;i++)any|=mv[i].from==s;if(!any){snd(S_EMPTY,.5f,1);held_=-1;}else snd(S_CLICK,.5f,1.2f);}}else held_=-1;}
static void update(const Pad*p,float dt){bubbles_step(dt);ph_t+=dt;if(pad_of(lp(),p)->down&K_Y){view_=wrapi(view_+1,3);if(view_)S.bot3=1;tone();}
  p=pad_of(P.stm,p);uint32_t d=p->down;int fl=P.stm?-1:1;
  if(M.len&&(phase==C_YOU||phase==C_THINK)){int c=P.stm;clk[c]-=dt;if(clk[c]<=0){clk[c]=0;phase=C_END;char b[80];snprintf(b,80,c?"%s ran out of time":"You ran out of time",rname(0));finish(c?1:0,b);return;}}
  if(phase==C_YOU){int x=cur&7,y=cur>>3,o=cur;int ax=(p->held&K_RIGHT)||p->cx>.5f?1:(p->held&K_LEFT)||p->cx<-.5f?-1:0,ay=(p->held&K_UP)||p->cy>.5f?1:(p->held&K_DOWN)||p->cy<-.5f?-1:0;ax*=fl;ay*=fl;if(ax!=rx_||ay!=ry_)rt=0;rx_=ax;ry_=ay;if(ax||ay){rt-=dt;if(rt<=0){x=clampf(x+ax,0,7);y=clampf(y+ay,0,7);rt=rt<-.001f&&rt>-.5f?.16f:.16f;}}cur=y*8+x;if(cur!=o)snd(S_TICK,.4f,1.4f);if(d&K_A)choose(cur);if(d&K_B)held_=-1;}
  else if(phase==C_MOVE){anim+=dt*2.6f;if(anim>=1){if(capt){capt=false;V3 z=sq(last.to);z.y+=.03f;static const uint8_t w_[3]={255,240,200};shock(z,.17f,w_,true);burst(z,10,.8f,w_);jolt(.012f);}apply(&P,last);begin_turn();}}
  else if(phase==C_THINK){int depth=M.skill;uint32_t bud=0;while(ri<nrm&&bud<2600){Pos q=P;apply(&q,rm[ri]);nodes=0;int a=M.skill<2?-99999:bestv-1,v=-search(&q,depth,-99999,-a,1);bud+=nodes;v+=irnd(M.skill==0?130:M.skill==1?26:M.edge<.9f?2:7);if(M.skill==0&&irnd(5)==0)v-=irnd(260);int rep=0;{Pos k=P;P=q;uint32_t h=hash();P=k;for(int i=0;i<nh;i++)rep+=hist[i]==h;}if(rep>1&&v>0)v=v/4;if(v>bestv){bestv=v;bestm=rm[ri];}ri++;}
    if(ri>=nrm&&(ph_t>think||demo))domove(bestm);if(ph_t>2.5f&&ph_t-dt<=2.5f&&irnd(3)==0)chat(0,v3(0,1.8f,8.6f),"chess.think",2);}}
static void bot(Pad*p){(void)p;}
static const int PM[7]={0,M_CH_P,M_CH_N,M_CH_B,M_CH_R,M_CH_Q,M_CH_K};static const uint8_t WC[3]={244,232,204},KC[3]={58,46,60};
static void piece(int pc,V3 at,float s){const uint8_t*c=COL(pc)?KC:eqc(12,WC);M4 m=mm(mt(at.x,at.y,at.z),mm(ry(COL(pc)?PI:0),ms(s,s,s)));part(PM[TY(pc)],&m,c,1.08f,tex[TX_WHITE],0,0,F_CULL);}
void chess_table(void){static Pos z;static bool ok;if(!ok){chess_setup(&z);ok=true;}for(int i=0;i<64;i++)if(z.b[i])piece(z.b[i],sq(i),1);}
static void plate(int s,const uint8_t*c,int a,float k){V3 p=sq(s);float h=.06f*k;p.y+=.002f;V3 q[4]={v3(p.x-h,p.y,p.z+h),v3(p.x+h,p.y,p.z+h),v3(p.x+h,p.y,p.z-h),v3(p.x-h,p.y,p.z-h)};poly3(q,4,c,a);}
static void clocks(float x,float y,int c){if(!M.len)return;char b[8];int s=ceilf(clk[c]);snprintf(b,8,"%d:%02d",s/60,s%60);led(x,y,20,b,clk[c]<30?REDC:YELC,1);}
static void top(void){gfx_near=.1f;gfx_far=60;int id;float u,v,a;
  if(view_==2&&media_picture(&id,&u,&v,&a)){gfx_2d();float w=400,h=w/a;if(h>240){h=240;w=h*a;}color(0,0,0,255);rect(-4,0,408,240);color(255,255,255,255);picture(id,200-w/2,120-h/2,w,h,0,0,u,v,0);flush2();}
  else{V3 e=v3(.10f*sinf(T*.2f),1.95f,CZ+1.17f),at=v3(0,.82f,CZ-.33f);static int ov=-1;if(ov!=view_)ov=view_,memset(&cam,0,sizeof cam);if(view_==1){e=v3(.10f*sinf(T*.23f),1.42f,CZ+.95f);at=v3(0,1.06f,CZ-1.1f);}if(view_==2){e=v3(.9f*sinf(T*.1f),1.9f,-2.2f);at=v3(0,1.75f,-7);}if(L_()&&view_<2){e.x=-e.x;e.z=2*CZ-e.z;at.z=2*CZ-at.z;}cam_to(&cam,e,at,view_==1?50*PI/180:54*PI/180,4,1/60.f);cam_use(&cam);app_focus=view_==2?3.5f:1.2f;scene(SC_CLUB);tv_screen();singer_draw();club_crowd(0);
    if(view_<2){if(haslast&&phase!=C_MOVE){plate(last.from,YELC,110,.96f);plate(last.to,YELC,150,.96f);}if(wascheck&&phase!=C_MOVE)plate(king(&P,P.stm),REDC,190,.96f);if(phase==C_YOU&&P.stm==L_()){if(held_>=0){plate(held_,GRNC,200,.96f);for(int i=0;i<nmv;i++)if(mv[i].from==held_)plate(mv[i].to,mv[i].cap?REDC:GRNC,190,mv[i].cap?.9f:.38f);}if(S.bot3!=1){static const uint8_t cc[3]={90,190,255};plate(cur,cc,170+60*sinf(T*6),1.0f);}}polys_draw(F_BLEND|F_NOWRITE);
      for(int i=0;i<64;i++){int pc=P.b[i];if(!pc)continue;if(phase==C_MOVE&&i==last.to&&anim>.75f)continue;V3 q=sq(i);if(phase==C_MOVE&&i==last.from){V3 g=sq(last.to);float k=smooth(anim);q=mix3(q,g,k);q.y+=.12f*sinf(k*PI);}else if(i==held_&&P.stm==L_())q.y+=.035f+.01f*sinf(T*6);if(phase==C_MOVE&&last.flag==2){int r=last.from&56;bool kg=(last.to&7)==6;if(i==(kg?r+7:r))q=mix3(q,sq(kg?r+5:r+3),smooth(anim));}piece(pc,q,1);}
      for(int c=0;c<2;c++)for(int i=0;i<ncap[c];i++)piece((1-c)<<3|capd[c][i],v3(CX+(c?-1:1)*(.55f),.655f,CZ+(c?-1:1)*(.45f-.075f*(i%12))),.72f);}
    int L=L_();float zs=L?2*CZ-8.8f:8.8f;Pose q=pose0(v3(0,-.06f,zs),L?0:PI,O_CLUB);bool th=phase==C_THINK||(NET&&phase==C_YOU&&P.stm!=L);q.hyaw=th?.08f*sinf(T*.8f):.12f*sinf(T*.6f);q.hpitch=th?-.04f:.16f;q.lean=th?.12f:.04f;q.hr=th?v3(.10f,.93f,-.32f):v3(.28f,.70f,-.28f);q.hl=v3(-.25f,.68f,-.3f);q.talk=false;if(phase==C_MOVE&&P.stm!=L){V3 t=sq(last.to);if(L)t.x=-t.x,t.z=2*CZ-t.z;q.hr=v3(-t.x,.78f,-clampf(8.8f-t.z,-.7f,-.3f)*-1);q.hr.z=-clampf(t.z-8.8f,.3f,.62f);}if(phase==C_THINK&&wascheck)q.face=2;blob(v3(0,.02f,zs),.4f,120);blobs_draw();pal(L?ME:rlook(0),&q);parts_draw();}
  gfx_2d();if(view_<2)bubbles_draw();static const char*PH[5]={"Your move","","Thinking...","",""};names2(ME->name,rname(0),"White","Black",P.stm);if(M.len){clocks(60,46,0);clocks(340,46,1);}bool my=phase==C_YOU&&P.stm==L_();if(view_<2&&PH[phase][0]&&say_t<=0)tag(200,200,phase==C_YOU&&!my?PH[2]:PH[phase],1,my?GRNC:YELC);if(my)hint(S.bot3==1?"Touch a piece, then a square    Y: other view":held_>=0?"A: put it there    B: put it back":"A: pick up a piece    Y: other view");}
// ---- the touch screen as the board: the outlines of the pieces are drawn from circles, bars and triangles
#define SZ 25.5f
#define BX_ 58
#define BY_ (PY+4)
static void flat(int pc,float x,float y,float s){int t=TY(pc);for(int k=0;k<2;k++){float g=k?0:1.6f;const uint8_t*c=COL(pc)?DARK:eqc(12,WC);if(k)col3(c,255);else if(COL(pc))color(236,240,250,255);else color(30,28,40,255);
    #define R_(a,b,w,h) rect(x+(a)*s-g,y+(b)*s-g,(w)*s+2*g,(h)*s+2*g)
    #define T_(a,b,cc,dd,e,f) tri2(x+(a)*s-g,y+(b)*s+g,x+(cc)*s+g,y+(dd)*s+g,x+(e)*s,y+(f)*s-g*1.3f)
    R_(-.32f,.30f,.64f,.12f);if(t==PA){T_(-.22f,.30f,.22f,.30f,0,-.18f);disc(x,y-.12f*s,.15f*s+g);}else if(t==RO){R_(-.20f,-.18f,.40f,.48f);R_(-.27f,-.36f,.14f,.18f);R_(-.07f,-.36f,.14f,.18f);R_(.13f,-.36f,.14f,.18f);R_(-.27f,-.22f,.54f,.08f);}
    else if(t==BI){T_(-.24f,.30f,.24f,.30f,0,-.30f);disc(x,y-.10f*s,.18f*s+g);disc(x,y-.36f*s,.06f*s+g);if(k){if(COL(pc))color(236,240,250,255);else color(30,28,40,255);line2(x-.02f*s,y-.04f*s,x+.10f*s,y-.20f*s,1.6f);}}
    else if(t==KN){T_(-.24f,.30f,.24f,.30f,.06f,-.30f);T_(-.30f,-.02f,.14f,.06f,.08f,-.36f);disc(x+.04f*s,y-.14f*s,.17f*s+g);disc(x-.20f*s,y-.02f*s,.09f*s+g);T_(.02f,-.24f,.16f,-.20f,.14f,-.44f);if(k){if(COL(pc))color(236,240,250,255);else color(30,28,40,255);disc(x-.02f*s,y-.18f*s,1.4f);}}
    else if(t==QU){tri2(x-.34f*s-g,y-.26f*s-g,x+.20f*s+g,y+.30f*s+g,x-.20f*s-g,y+.30f*s+g);tri2(x+.34f*s+g,y-.26f*s-g,x+.20f*s+g,y+.30f*s+g,x-.20f*s-g,y+.30f*s+g);T_(-.20f,.30f,.20f,.30f,0,-.36f);disc(x-.34f*s,y-.28f*s,.065f*s+g);disc(x+.34f*s,y-.28f*s,.065f*s+g);disc(x,y-.38f*s,.075f*s+g);}
    else{T_(-.20f,.30f,.20f,.30f,0,-.20f);disc(x-.15f*s,y+.02f*s,.17f*s+g);disc(x+.15f*s,y+.02f*s,.17f*s+g);R_(-.045f,-.44f,.09f,.36f);R_(-.13f,-.36f,.26f,.08f);}}}
#define DX_(s) (L?7-((s)&7):((s)&7))
#define DY_(s) (L?(s)>>3:7-((s)>>3))
static void map(void){int L=L_();box2(BX_-4,BY_-3,SZ*8+8,SZ*8+7,60,36,24,255);for(int s=0;s<64;s++){float x=BX_+DX_(s)*SZ,y=BY_+DY_(s)*SZ;if(((s&7)+(s>>3))&1)color(240,228,200,255);else color(106,150,112,255);rect(x,y,SZ,SZ);if(haslast&&(s==last.from||s==last.to)){color(255,220,70,130);rect(x,y,SZ,SZ);}if(wascheck&&s==king(&P,P.stm)){color(236,60,60,170);rect(x,y,SZ,SZ);}if(s==held_&&P.stm==L){color(90,220,120,190);rect(x,y,SZ,SZ);}}
  for(int s=0;s<64;s++)if(P.b[s]&&!(phase==C_MOVE&&s==last.from))flat(P.b[s],BX_+(DX_(s)+.5f)*SZ,BY_+(DY_(s)+.5f)*SZ,SZ);if(phase==C_MOVE){float k=smooth(anim),x=mixf(DX_(last.from),DX_(last.to),k),y=mixf(DY_(last.from),DY_(last.to),k);flat(P.b[last.from],BX_+(x+.5f)*SZ,BY_+(y+.5f)*SZ,SZ*1.1f);}
  if(held_>=0&&P.stm==L)for(int i=0;i<nmv;i++)if(mv[i].from==held_){float x=BX_+(DX_(mv[i].to)+.5f)*SZ,y=BY_+(DY_(mv[i].to)+.5f)*SZ;if(mv[i].cap){color(236,60,60,255);ring2(x,y,SZ*.46f,2.4f);}else{color(40,170,90,230);disc(x,y,5);}}
  for(int c=0;c<2;c++){float x=c?291:27;portrait(c?rlook(0):ME,c,x,PY+26,17,0);color(255,255,255,P.stm==c?255:120);text(x,PY+46,c?"Black":"White",0,.85f,1);if(M.len){int s=ceilf(clk[c]);textf(x,PY+62,0,1.05f,1,"%d:%02d",s/60,s%60);}for(int i=0;i<ncap[c]&&i<16;i++)flat((1-c)<<3|capd[c][i],x-9+(i&1)*18,PY+92+(i/2)*15,14);}}
static void ctouch(const Pad*p){int L=TSIDE;if(P.stm!=L||!human(L))return;if(p->touchDown&&p->tx>=BX_&&p->tx<BX_+SZ*8&&p->ty>=BY_&&p->ty<BY_+SZ*8){int c=(p->tx-BX_)/SZ,q=(p->ty-BY_)/SZ;choose(L?q*8+7-c:(7-q)*8+c);}}
static void score(void){int a=0,b=0;for(int i=0;i<ncap[0];i++)a+=VAL[capd[0][i]]/100;for(int i=0;i<ncap[1];i++)b+=VAL[capd[1][i]]/100;bigscore(ME->name,rname(0),a,b,"Points taken");static const char*V[3]={"Board on the top screen","Rival on top, board on the Map tab","Media on top, board on the Map tab"};color(170,190,230,255);textf(160,PY+150,0,.95f,1,"Move %d",nh/2+1);text(160,PY+172,V[view_],0,.95f,1);text(160,PY+190,"Press Y to change it",0,.9f,1);}
const Sport CHESS={"Chess","A quiet table, a loud rival",O_CLUB,"no clock|10 minutes each|3 minutes each",{0,10,3},{"Circle Pad or D-pad: move the blue square. A picks up and puts down.","Or touch the board on the Map tab: a piece, then a square.","Y changes the view: board on top, your rival on top,","or the media player on top while you play below.","Castling and en passant work. A pawn at the end becomes a queen.",0},"board on the top screen|board on the touch screen|media player on top",start,update,top,score,map,bot,ctouch};
// nothing may be left over from the match before: two consoles have to start alike
static void wipe(void){memset(&P,0,sizeof P);memset(&anim,0,sizeof anim);memset(&bestm,0,sizeof bestm);memset(&bestv,0,sizeof bestv);memset(&cam,0,sizeof cam);memset(&capd,0,sizeof capd);memset(&clk,0,sizeof clk);memset(&cur,0,sizeof cur);memset(&haslast,0,sizeof haslast);memset(&held_,0,sizeof held_);memset(&hist,0,sizeof hist);memset(&last,0,sizeof last);memset(&mv,0,sizeof mv);memset(&ncap,0,sizeof ncap);memset(&nh,0,sizeof nh);memset(&nmv,0,sizeof nmv);memset(&nodes,0,sizeof nodes);memset(&nrm,0,sizeof nrm);memset(&ph_t,0,sizeof ph_t);memset(&phase,0,sizeof phase);memset(&ri,0,sizeof ri);memset(&rm,0,sizeof rm);memset(&rt,0,sizeof rt);memset(&rx_,0,sizeof rx_);memset(&ry_,0,sizeof ry_);memset(&think,0,sizeof think);memset(&touch_t,0,sizeof touch_t);memset(&view_,0,sizeof view_);memset(&wascheck,0,sizeof wascheck);}
