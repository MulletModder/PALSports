// Mr X behind the bar of the club house: a secret shop. Three special things lie under the counter, never a plain color, now and then
// something you'd otherwise only get from beating a very rare rival. The stock is new every five minutes and whenever the game is started.
#include "core.h"
double plat_time(void);void plat_random(uint8_t*b,int n);
#define BARX 7.0f
#define BARZ -5.72f
#define XEVERY 300 // seconds a stock stays
#define XRARE 50   // one thing in so many comes from the locked drawer
enum{X_IDLE,X_PULL,X_SHOW};
enum{IT_VISOR=1000,IT_BAND,IT_NIL};
static int xph=X_IDLE,xit[3],xsel,xepoch=-1;static bool xsold[3],xfresh;double mrx_skip;static float xt,xsaid;static char xline[100];static bool xrare[3];
int mrx_n(void){static int id=-1;if(id<0||npc[id].kind!=K_MRX)for(int k=0;k<nnpc;k++)if(npc[k].kind==K_MRX)id=k;return id;}
static void xsay(const char*k){snprintf(xline,sizeof xline,"%s",dlg(k));xsaid=T;V3 z=v3(BARX,1.7f,BARZ);wah(xline,mrx_n(),&z);}
static const char*xname(int i,char*o){if(i==IT_VISOR)strcpy(o,"Grape Escape visor");else if(i==IT_BAND)strcpy(o,"Flaming headband");else if(i==IT_NIL)strcpy(o,"Nothing left");else prize_name(i,o);return o;}
static bool xhas(int i){return i==IT_NIL?false:i==IT_VISOR?S.knows>>2&1:i==IT_BAND?S.knows>>3&1:owned(i);}
static void xgive(int i){if(i==IT_VISOR)S.knows|=4;else if(i==IT_BAND)S.knows|=8;else if(i==IT_NIL)return;else give(i);}
static int xpool(int*c){int n=0;for(int i=0;i<NPRIZE;i++)if(!owned(i)&&i!=P_HEN&&i!=P_CROW&&i!=P_CONQ&&(PHAT(i)||i<PSK||i>=P_GEAR))c[n++]=i;return n;} // hats, whole suits, special pieces and entrances
static int xsecret(int*c){static const int R[5]={P_HEN,P_CROW,P_CONQ,IT_VISOR,IT_BAND};int n=0;for(int i=0;i<5;i++)if(!xhas(R[i]))c[n++]=R[i];return n;}
int mrx_force;static int xrnd(int n){uint32_t r;plat_random((uint8_t*)&r,4);return r%n;} // his own dice: the ones of the matches must stay the same for both players
static double xnow(void){return plat_time()+mrx_skip;}
static int xleft(void){int k=XEVERY-(int)fmod(xnow(),XEVERY);return k;}
static int xprice(int k){int i=xit[k];return xrare[k]?60:i>=P_ENT?18:PHAT(i)?10:14;}
static bool xgone(int k){return xit[k]==IT_NIL||xhas(xit[k]);}
static void stock(void){for(int k=0;k<3;k++){int c[NPRIZE],n=xsecret(c),w;for(int i=0;i<n;i++)for(int j=0;j<k;j++)if(c[i]==xit[j]){c[i--]=c[--n];break;}
    xrare[k]=n&&(mrx_force||xrnd(XRARE)==0);if(!xrare[k]){n=xpool(c);for(int i=0;i<n;i++)for(int j=0;j<k;j++)if(c[i]==xit[j]){c[i--]=c[--n];break;}}w=n?c[xrnd(n)]:IT_NIL;xit[k]=w;xsold[k]=false;}
  xepoch=(int)(xnow()/XEVERY);xsel=0;xph=X_PULL;xt=0;}
static void buy(int k){if(xgone(k)){snd(S_EMPTY,.8f,1);return;}int c=xprice(k);if(S.tokens<c){xsay("mrx.broke");snd(S_EMPTY,.8f,1);return;}S.tokens-=c;xgive(xit[k]);xsold[k]=true;save_now();V3 z=v3(BARX+(k-1)*.80f,1.40f,-5.02f);shock(z,.6f,YELC,false);burst(z,18,1.8f,YELC);snd(S_BUY,1,1);snd(S_CHIPS,.8f,1);xsay("mrx.done");
  for(int i=1;i<3;i++)if(!xgone((k+i)%3)){xsel=(k+i)%3;break;}}
void mrx_open(void){xph=X_SHOW;xt=0;parts_clear();for(int i=0;i<4;i++)bubble_off(i);if(xepoch!=(int)(xnow()/XEVERY))stock();xsay("mrx.hello");xfresh=true;}
#define CX(i) (12+(i)*100)
#define LIFT(i) (2.7f+(i)*1.15f)
bool mrx_update(const Pad*p,float dt){float o=xt;xt+=dt;parts_step(dt);uint32_t d=p->down;bool a=(d&K_A)||hit(p,12,PY+124,296,36),b=(d&K_B)||hit(p,162,PY+166,146,36),y=(d&K_Y)||hit(p,12,PY+166,146,36);
  if(xph==X_PULL){if((a||b)&&xt>1){if(xt<2.7f)xt=2.7f;}for(int i=0;i<3;i++){float t=.75f+i*.5f;if(o<t&&xt>=t)snd(S_BLOCK,.7f,.8f+.1f*i);t=LIFT(i);if(o<t&&xt>=t){V3 z=v3(BARX+(i-1)*.80f,1.45f,-5.02f);static const uint8_t w[3]={236,244,255};if(xit[i]==IT_NIL)continue;if(xrare[i]){shock(z,.9f,YELC,false);shock(z,.6f,WHT,false);burst(z,26,2.2f,YELC);confetti(z,30);jolt(.05f);snd(S_WIN,.9f,1);snd(S_CHEER,.8f,1);xsay("mrx.rare");xfresh=false;}else{shock(z,.45f,w,false);burst(z,8,1.2f,w);snd(S_REVEAL,.8f,1+.12f*i);}}}
    if(xt>LIFT(2)+1.2f){xph=X_SHOW;xt=0;if(xfresh)xsay("mrx.deal");}return true;}
  if(xepoch!=(int)(xnow()/XEVERY)){stock();xfresh=true;xsay("mrx.deal");return true;}
  if(d&(K_LEFT|K_RIGHT)){xsel=(xsel+((d&K_LEFT)?2:1))%3;tone();}for(int i=0;i<3;i++)if(hit(p,CX(i),PY+44,96,74)){if(xsel!=i)tone();xsel=i;}
  if(a){buy(xsel);return true;}if(y){xsay("mrx.talk");S.cnt[C_TALKS]++;tone();}if(b)return false;return true;}
// at the bar: polishes a cup, and always knows where you are
static void xpose(Pose*q,V3 look_){V3 v=sub(look_,q->pos);q->hyaw=clampf(angdiff(yaw_to(v.x,v.z),q->yaw),-1.1f,1.1f);q->hr=v3(.16f,.95f+.02f*sinf(T*5),-.30f);q->hl=v3(-.10f,.93f,-.32f);q->lean=.03f;}
void mrx_draw(void){int n=mrx_n();if(n<0)return;for(int i=0;i<4;i++)if(app_state()==5&&M.rival[i]==n)return;Pose q=pose0(v3(BARX,.40f,BARZ),PI,O_CLUB);if(!visible(v3(BARX,1,BARZ),1.2f))return;xpose(&q,eye);pal(&npc[n].l,&q);V3 h=pal_hand(&q,&npc[n].l,true,v3(0,.02f,-.05f));M4 m=mm(mt(h.x,h.y,h.z),mm(rz(.4f*sinf(T*2.5f)),ms(1,1,1)));static const uint8_t g[3]={214,232,244};part(M_CUP,&m,g,1.1f,tex[TX_WHITE],0,0,0);}
void mrx_top(void){gfx_near=.1f;gfx_far=60;app_focus=2.2f;float cl=xph==X_PULL?smooth(clampf((xt-.3f)*1.2f,0,1)):xph==X_SHOW?1:0;look(v3(mixf(BARX+.35f,BARX,cl),mixf(1.62f,1.78f,cl),mixf(-3.05f,-3.0f,cl)),v3(BARX,mixf(1.36f,1.42f,cl),-5.55f),44*PI/180);scene(SC_CLUB);
  int n=mrx_n();if(n>=0){Pose q=pose0(v3(BARX,.40f,BARZ),PI,O_CLUB);xpose(&q,v3(BARX,0,-3));q.hyaw*=.6f;if(T-xsaid<2.2f)q.talk=true;if(xph==X_PULL){float k=xt<.75f?smooth(xt*2.2f):xt<2.4f?.8f+.2f*fabsf(cosf((xt-.75f)*2*PI)):1-smooth((xt-2.4f)*2.5f);q.crouch=k*.95f;q.pos.y-=.38f*k;q.lean=.35f*k;q.hr=v3(.30f,1.0f+.35f*k,-.45f);q.hl=v3(-.30f,1.0f+.35f*k,-.45f);if(k<.05f)q.talk=T-xsaid<2.2f;}else if(xph==X_SHOW){q.hr=v3(.34f,.98f,-.30f);q.hl=v3(-.34f,.98f,-.30f);q.hpitch=-.06f;}else{V3 h=pal_hand(&q,&npc[n].l,true,v3(0,.02f,-.05f));M4 m=mm(mt(h.x,h.y,h.z),rz(.4f*sinf(T*2.5f)));static const uint8_t g[3]={214,232,244};part(M_CUP,&m,g,1.1f,tex[TX_WHITE],0,0,0);}pal(&npc[n].l,&q);}
  if(xph!=X_IDLE)for(int i=0;i<3;i++){float t0=.75f+i*.5f,L=xph==X_SHOW?99:xt-LIFT(i);if(xph==X_PULL&&xt<t0)continue;float in=xph==X_SHOW?1:smooth((xt-t0)*3);V3 c=v3(mixf(BARX,BARX+(i-1)*.80f,in),1.065f,mixf(-5.35f,-5.02f,in));blob(v3(c.x,1.066f,c.z),.26f,130);blobs_draw();static const uint8_t st[3]={196,204,220},go[3]={255,206,70},dk[3]={40,44,60};
      if(L<.5f){float u=clampf(L*2.2f,0,1);u=u*u;const uint8_t*k=xrare[i]&&xph==X_PULL&&xt>LIFT(i)-.35f?go:st;float w=xph==X_PULL&&L>-.35f&&L<0?sinf(T*60)*.012f:0;M4 m=mm(mt(c.x+w,c.y+.02f+u*1.4f,c.z),ms(2.6f,2.4f*(1-.0f*u),2.6f));part(M_CAPTOP,&m,k,1.15f,tex[TX_WHITE],0,0,0);}
      if(L>0&&!xgone(i)){float s=clampf(L*3.5f,0,1)*(xph==X_SHOW&&i==xsel?1.12f:1);int it=xit[i];V3 z=v3(c.x,1.36f+.02f*sinf(T*2+i),c.z);if(it==IT_VISOR||it==IT_BAND){float q=.78f*s;M4 m=mm(mt(z.x,z.y-1.62f*q,z.z),mm(ry(T*1.2f),ms(q,q,q)));hat_show(it==IT_VISOR?50:51,&m);}else if(it==P_CONQ){for(int k=0;k<nnpc;k++)if(npc[k].kind==K_CONQ){Pose c=pose0(v3(z.x,1.075f,z.z),PI+.5f*sinf(T),O_BOXING);c.scale=.40f*s;conquer(&c,T);c.air=0;c.pos.y=1.10f;pal(&npc[k].l,&c);}}else prize_show(it,z,s*(PHAT(it)?.72f:it<PSK?.39f:it>=P_ENT?.62f:.46f));}(void)dk;}
  parts_draw();gfx_2d();
  if(xph==X_IDLE||T-xsaid<3.4f){float w=tw(xline,0,1);float bw=w>250?266:w+18;int rows=wraprows(xline,bw-14);float bh=rows*18+8,x0=200,y0=6;box2(x0-bw/2-18,y0,bw+36,bh,250,252,255,240);portrait(&npc[n<0?0:n].l,1,x0-bw/2-14,y0+bh/2,15,0);color(24,30,60,255);wrap(x0+8,y0+4,xline,bw-14,1,1);}
  if(xph!=X_IDLE)for(int i=0;i<3;i++){float L=xph==X_SHOW?99:xt-LIFT(i);if(L<.2f)continue;char b[48];xname(xit[i],b);bool g=xgone(i),on=xph==X_SHOW&&i==xsel;float w=126,x=200+(i-1)*132,sc=tw(b,0,.92f)>w-8?.92f*(w-8)/tw(b,0,.92f):.92f;if(sc<.62f)sc=.62f;
      if(on)box2(x-w/2-3,195,w+6,41,255,255,255,255);if(g)box2(x-w/2,198,w,35,44,48,64,235);else if(xrare[i])box2(x-w/2,198,w,35,214,146,24,250);else box2(x-w/2,198,w,35,24,30,66,240);color(255,255,255,g?150:255);text(x,199+(.92f-sc)*8,b,0,sc,1);
      if(xit[i]==IT_NIL)continue;if(g){color(170,226,170,255);text(x,215,xsold[i]?"Sold to you":"You have it",0,.85f,1);}else{token_icon(x-(xrare[i]?42:14),223,7);color(xrare[i]?70:255,xrare[i]?34:226,xrare[i]?0:130,255);char p[32];snprintf(p,32,xrare[i]?"%d  very rare!":"%d",xprice(i));text(x-(xrare[i]?31:3),215,p,0,.88f,0);}}
  flush2();}
void mrx_bottom(void){color(255,226,130,255);text(160,2,"Mr X's secret shop",1,.8f,1);box2(12,PY+4,296,34,30,40,84,240);token_icon(32,PY+21,10);color(255,236,160,255);textf(48,PY+11,0,1.15f,0,"%d tokens",S.tokens);int l=xleft();color(170,190,230,255);textf(300,PY+13,0,.92f,2,"new stock in %d:%02d",l/60,l%60);
  if(xph==X_PULL){color(255,255,255,255);text(160,PY+104,"He reaches under the counter...",0,1.1f,1);return;}
  for(int i=0;i<3;i++){bool g=xgone(i),on=i==xsel;float x=CX(i);if(on)box2(x-2,PY+42,100,78,255,168,40,255);if(g)box2(x,PY+44,96,74,40,46,66,255);else if(xrare[i])box2(x,PY+44,96,74,150,96,14,255);else box2(x,PY+44,96,74,40,60,116,255);char b[48];xname(xit[i],b);float sc=.9f;int n=wraprows(b,88);color(255,255,255,g?140:255);wrap(x+48,PY+(n>1?48:56),b,90,sc,1);
    if(xit[i]==IT_NIL)continue;if(g){color(170,226,170,255);text(x+48,PY+95,xsold[i]?"Sold to you":"You have it",0,.85f,1);}else{int c=xprice(i);token_icon(x+34,PY+104,8);if(S.tokens<c)color(255,150,140,255);else color(255,236,160,255);textf(x+46,PY+95,0,1.05f,0,"%d",c);}}
  char t[48];if(xit[xsel]==IT_NIL)strcpy(t,"Nothing left for you");else if(xgone(xsel))strcpy(t,"Yours. It's in the wardrobe");else snprintf(t,48,"Buy it for %d tokens (A)",xprice(xsel));button(12,PY+124,296,36,!xgone(xsel),t,0);button(12,PY+166,146,36,false,"Just talk (Y)",0);button(162,PY+166,146,36,false,"Leave (B)",0);}
int mrx_item(int k){return xit[k];}void mrx_done(void){xph=X_SHOW;} // for the tests
