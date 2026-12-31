// Mr X behind the bar of the club house. For a fee he pulls three special things from under the counter: never a plain color, now and
// then something you'd otherwise only get from beating a very rare rival.
#include "core.h"
#define BARX 7.0f
#define BARZ -5.72f
#define XPRICE 25
#define XRARE 50   // one thing in so many comes from the locked drawer
enum{X_IDLE,X_PULL,X_SHOW};
enum{IT_VISOR=1000,IT_BAND,IT_TOKENS};
static int xph=X_IDLE,xit[3],xnew,xtalk;static float xt,xsaid;static char xline[100];static bool xrare[3];
int mrx_n(void){static int id=-1;if(id<0||npc[id].kind!=K_MRX)for(int k=0;k<nnpc;k++)if(npc[k].kind==K_MRX)id=k;return id;}
static void xsay(const char*k){snprintf(xline,sizeof xline,"%s",dlg(k));xsaid=T;V3 z=v3(BARX,1.7f,BARZ);wah(xline,mrx_n(),&z);}
static const char*xname(int i,char*o){if(i==IT_VISOR)strcpy(o,"Grape Escape visor");else if(i==IT_BAND)strcpy(o,"Flaming headband");else if(i==IT_TOKENS)strcpy(o,"8 tokens back");else prize_name(i,o);return o;}
static bool xhas(int i){return i==IT_VISOR?S.knows>>2&1:i==IT_BAND?S.knows>>3&1:owned(i);}
static void xgive(int i){if(i==IT_VISOR)S.knows|=4;else if(i==IT_BAND)S.knows|=8;else if(i==IT_TOKENS)S.tokens=S.tokens>991?999:S.tokens+8;else give(i);}
static int xpool(int*c){int n=0;for(int i=0;i<NPRIZE;i++)if(!owned(i)&&i!=P_HEN&&i!=P_CROW&&i!=P_CONQ&&(PHAT(i)||i<PSK||i>=P_GEAR))c[n++]=i;return n;} // hats, whole suits, special pieces and entrances
static int xsecret(int*c){static const int R[5]={P_HEN,P_CROW,P_CONQ,IT_VISOR,IT_BAND};int n=0;for(int i=0;i<5;i++)if(!xhas(R[i]))c[n++]=R[i];return n;}
int mrx_force;static void deal(void){if(S.tokens<XPRICE){xsay("mrx.broke");snd(S_EMPTY,.8f,1);return;}S.tokens-=XPRICE;xnew=0;bool any=false;for(int k=0;k<3;k++){int c[NPRIZE],n=xsecret(c);xrare[k]=n&&(mrx_force||irnd(XRARE)==0);if(!xrare[k])n=xpool(c);xit[k]=n?c[irnd(n)]:IT_TOKENS;xgive(xit[k]);any|=xrare[k];}xnew=any;save_now();xph=X_PULL;xt=0;xsay("mrx.deal");snd(S_CHIPS,1,1);}
void mrx_open(void){xph=X_IDLE;xt=0;parts_clear();for(int i=0;i<4;i++)bubble_off(i);xsay("mrx.hello");}
#define LIFT(i) (2.7f+(i)*1.15f)
bool mrx_update(const Pad*p,float dt){float o=xt;xt+=dt;parts_step(dt);uint32_t d=p->down;bool a=(d&K_A)||hit(p,20,PY+84,280,38),b=(d&K_B)||hit(p,20,PY+168,280,34),y=(d&K_Y)||hit(p,20,PY+126,280,38);
  if(xph==X_PULL){if((a||b)&&xt>1){if(xt<2.7f)xt=2.7f;}for(int i=0;i<3;i++){float t=.75f+i*.5f;if(o<t&&xt>=t)snd(S_BLOCK,.7f,.8f+.1f*i);t=LIFT(i);if(o<t&&xt>=t){V3 z=v3(BARX+(i-1)*.80f,1.45f,-5.02f);static const uint8_t w[3]={236,244,255};if(xrare[i]){shock(z,.9f,YELC,false);shock(z,.6f,WHT,false);burst(z,26,2.2f,YELC);confetti(z,30);jolt(.05f);snd(S_WIN,.9f,1);snd(S_CHEER,.8f,1);xsay("mrx.rare");}else{shock(z,.45f,w,false);burst(z,8,1.2f,w);snd(S_REVEAL,.8f,1+.12f*i);}}}
    if(xt>LIFT(2)+1.2f){xph=X_SHOW;xt=0;if(!xnew)xsay("mrx.done");}return true;}
  if(a){deal();return true;}if(y){xsay("mrx.talk");S.cnt[C_TALKS]++;tone();}if(b)return false;return true;}
// at the bar: polishes a cup, and always knows where you are
static void xpose(Pose*q,V3 look_){V3 v=sub(look_,q->pos);q->hyaw=clampf(angdiff(yaw_to(v.x,v.z),q->yaw),-1.1f,1.1f);q->hr=v3(.16f,.95f+.02f*sinf(T*5),-.30f);q->hl=v3(-.10f,.93f,-.32f);q->lean=.03f;}
void mrx_draw(void){int n=mrx_n();if(n<0)return;for(int i=0;i<4;i++)if(app_state()==5&&M.rival[i]==n)return;Pose q=pose0(v3(BARX,.40f,BARZ),PI,O_CLUB);if(!visible(v3(BARX,1,BARZ),1.2f))return;xpose(&q,eye);pal(&npc[n].l,&q);V3 h=pal_hand(&q,&npc[n].l,true,v3(0,.02f,-.05f));M4 m=mm(mt(h.x,h.y,h.z),mm(rz(.4f*sinf(T*2.5f)),ms(1,1,1)));static const uint8_t g[3]={214,232,244};part(M_CUP,&m,g,1.1f,tex[TX_WHITE],0,0,0);}
void mrx_top(void){gfx_near=.1f;gfx_far=60;app_focus=2.2f;float cl=xph==X_PULL?smooth(clampf((xt-.3f)*1.2f,0,1)):xph==X_SHOW?1:0;look(v3(mixf(BARX+.35f,BARX,cl),mixf(1.62f,1.78f,cl),mixf(-3.05f,-3.0f,cl)),v3(BARX,mixf(1.36f,1.42f,cl),-5.55f),44*PI/180);scene(SC_CLUB);
  int n=mrx_n();if(n>=0){Pose q=pose0(v3(BARX,.40f,BARZ),PI,O_CLUB);xpose(&q,v3(BARX,0,-3));q.hyaw*=.6f;if(T-xsaid<2.2f)q.talk=true;if(xph==X_PULL){float k=xt<.75f?smooth(xt*2.2f):xt<2.4f?.8f+.2f*fabsf(cosf((xt-.75f)*2*PI)):1-smooth((xt-2.4f)*2.5f);q.crouch=k*.95f;q.pos.y-=.38f*k;q.lean=.35f*k;q.hr=v3(.30f,1.0f+.35f*k,-.45f);q.hl=v3(-.30f,1.0f+.35f*k,-.45f);if(k<.05f)q.talk=T-xsaid<2.2f;}else if(xph==X_SHOW){q.hr=v3(.34f,.98f,-.30f);q.hl=v3(-.34f,.98f,-.30f);q.hpitch=-.06f;}else{V3 h=pal_hand(&q,&npc[n].l,true,v3(0,.02f,-.05f));M4 m=mm(mt(h.x,h.y,h.z),rz(.4f*sinf(T*2.5f)));static const uint8_t g[3]={214,232,244};part(M_CUP,&m,g,1.1f,tex[TX_WHITE],0,0,0);}pal(&npc[n].l,&q);}
  if(xph!=X_IDLE)for(int i=0;i<3;i++){float t0=.75f+i*.5f,L=xph==X_SHOW?99:xt-LIFT(i);if(xph==X_PULL&&xt<t0)continue;float in=xph==X_SHOW?1:smooth((xt-t0)*3);V3 c=v3(mixf(BARX,BARX+(i-1)*.80f,in),1.065f,mixf(-5.35f,-5.02f,in));blob(v3(c.x,1.066f,c.z),.26f,130);blobs_draw();static const uint8_t st[3]={196,204,220},go[3]={255,206,70},dk[3]={40,44,60};
      if(L<.5f){float u=clampf(L*2.2f,0,1);u=u*u;const uint8_t*k=xrare[i]&&xph==X_PULL&&xt>LIFT(i)-.35f?go:st;float w=xph==X_PULL&&L>-.35f&&L<0?sinf(T*60)*.012f:0;M4 m=mm(mt(c.x+w,c.y+.02f+u*1.4f,c.z),ms(2.6f,2.4f*(1-.0f*u),2.6f));part(M_CAPTOP,&m,k,1.15f,tex[TX_WHITE],0,0,0);}
      if(L>0){float s=clampf(L*3.5f,0,1);int it=xit[i];V3 z=v3(c.x,1.36f+.02f*sinf(T*2+i),c.z);if(it==IT_VISOR||it==IT_BAND){float q=.78f*s;M4 m=mm(mt(z.x,z.y-1.62f*q,z.z),mm(ry(T*1.2f),ms(q,q,q)));hat_show(it==IT_VISOR?50:51,&m);}else if(it==IT_TOKENS){M4 m=mm(mt(z.x,z.y,z.z),mm(ry(T*2),mm(rx(PI/2),ms(5*s,5*s,5*s))));part(M_CHIP,&m,YELC,1.1f,tex[TX_WHITE],0,0,0);}else if(it==P_CONQ){for(int k=0;k<nnpc;k++)if(npc[k].kind==K_CONQ){Pose c=pose0(v3(z.x,1.075f,z.z),PI+.5f*sinf(T),O_BOXING);c.scale=.40f*s;conquer(&c,T);c.air=0;c.pos.y=1.10f;pal(&npc[k].l,&c);}}else prize_show(it,z,s*(PHAT(it)?.72f:it<PSK?.42f:it>=P_ENT?.62f:.46f));}(void)dk;}
  parts_draw();gfx_2d();
  if(xph==X_IDLE||T-xsaid<3.4f||xph==X_SHOW){float w=tw(xline,0,1);float bw=w>250?266:w+18;int rows=wraprows(xline,bw-14);float bh=rows*18+8,x0=200,y0=xph==X_IDLE?14:6;box2(x0-bw/2-18,y0,bw+36,bh,250,252,255,240);portrait(&npc[n<0?0:n].l,1,x0-bw/2-14,y0+bh/2,15,0);color(24,30,60,255);wrap(x0+8,y0+4,xline,bw-14,1,1);}
  if(xph!=X_IDLE)for(int i=0;i<3;i++){float L=xph==X_SHOW?99:xt-LIFT(i);if(L<.2f)continue;char b[48];xname(xit[i],b);float w=126,x=200+(i-1)*132,sc=tw(b,0,.92f)>w-8?.92f*(w-8)/tw(b,0,.92f):.92f;if(sc<.62f)sc=.62f;if(xrare[i])box2(x-w/2,204,w,30,214,146,24,245);else box2(x-w/2,208,w,22,24,30,66,235);color(255,255,255,255);text(x,(xrare[i]?204:210)+(.92f-sc)*8,b,0,sc,1);if(xrare[i]){color(70,34,0,255);text(x,217,"very rare!",0,.85f,1);}}
  flush2();}
void mrx_bottom(void){color(255,226,130,255);text(160,2,"Mr X, at the bar",1,.8f,1);box2(20,PY+4,280,36,30,40,84,240);token_icon(46,PY+22,11);color(255,236,160,255);textf(66,PY+11,0,1.3f,0,"%d tokens",S.tokens);color(S.tokens<XPRICE?255:170,S.tokens<XPRICE?150:190,S.tokens<XPRICE?140:230,255);textf(292,PY+14,0,.95f,2,"he asks %d",XPRICE);
  color(170,190,230,255);if(xph==X_PULL){color(255,255,255,255);text(160,PY+112,"He reaches under the counter...",0,1.1f,1);return;}wrap(160,PY+44,xph==X_SHOW?"They are yours. You find them in the wardrobe.":"Three special things from under the counter. Very rarely one that others have to fight for.",284,.88f,1);
  button(20,PY+84,280,38,true,xph==X_SHOW?"Three more (A)":"Show me three things (A)",0);button(20,PY+126,280,38,false,"Just talk (Y)",0);button(20,PY+168,280,34,false,"Leave him to it (B)",0);}
