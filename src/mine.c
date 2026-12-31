// What your own PAL says. Seven moments; for each one a ready-made line, a surprise, nothing, or a line you typed yourself.
// The ready-made lines are the [me.*] sections of dialogue.txt, so the PAL maker site can change them too.
#include "core.h"
enum{SURPRISE,SILENT,OWN,FIRST}; // S.say: how each moment is set; FIRST and up: a ready-made line
static const char*const KEY[NSAY]={"me.arrive","me.start","me.good","me.bad","me.win","me.lose","me.greet"};
static const char*const LBL[NSAY]={"Arriving","Match starts","That went well","That went badly","I win","I lose","Talking to PALs"};
static int sel;static char now_[100];static float now_t,wait_t,cool,talk_t;static int next_=-1;
static int options(int k){return FIRST+dlg_count(KEY[k]);}
const char*me_line(int k){int v=S.say[k];if(v==SILENT)return "";if(v==OWN)return dlg_fill(S.mine[k]);if(v>=options(k))v=SURPRISE;return v==SURPRISE?dlg(KEY[k]):dlg_fill(dlg_line(KEY[k],v-FIRST));}
void me_quiet(void){now_t=wait_t=cool=0;next_=-1;}
void me_say(int k,float delay){if(demo||(k!=SAY_GREET&&hush()))return;next_=k;wait_t=delay;}
// the rival said something: now and then your PAL answers. Good for them is bad for you
void me_hear(const char*mood){if(demo||cool>0||next_>=0||crnd(2))return;if(!strcmp(mood,"good"))me_say(SAY_BAD,1.3f);else if(!strcmp(mood,"bad"))me_say(SAY_GOOD,1.3f);}
void me_step(float dt){if(now_t>0)now_t-=dt;if(cool>0)cool-=dt;if(next_>=0&&(wait_t-=dt)<=0){const char*s=me_line(next_);next_=-1;if(*s){snprintf(now_,sizeof now_,"%s",s);now_t=2.6f;cool=9;wah(now_,-1,0);}}}
void me_bubble(const char*s,float x,float y,float wmax,int mood){float w=tw(s,0,.98f);if(w>wmax)w=wmax;int rows=wraprows(s,wmax/.98f);float h=rows*17+9;color(0,0,0,70);rect(x+20,y-h/2+2,w+32,h);box2(x+18,y-h/2,w+32,h,250,252,255,240);portrait(ME,0,x,y,15,mood);color(24,30,60,255);wrap(x+36+w/2,y-h/2+4,s,wmax,.98f,1);}
void me_draw(float y){if(now_t>0){gfx_2d();int r=wraprows(now_,170/.98f);me_bubble(now_,22,r>2?y-(r-2)*9:y,170,1);flush2();}}
// ---- the page where you pick
static float RY(int i){return PY+2+i*22.f;}
static void demo_(void){talk_t=2.2f;}
void say_open(void){sel=0;demo_();}
static void write_(void){char b[72];snprintf(b,72,"%s",S.mine[sel]);if(plat_ask(b,70,"What should your PAL say?")){snprintf(S.mine[sel],72,"%s",b);S.say[sel]=OWN;snd(S_STAR,.7f,1);}demo_();}
bool say_update(const Pad*p,float dt){if(talk_t>0)talk_t-=dt;uint32_t d=p->down;int o=sel,dir=(d&(K_RIGHT|K_A))?1:(d&K_LEFT)?-1:0;if(d&K_DOWN)sel=wrapi(sel+1,NSAY);if(d&K_UP)sel=wrapi(sel-1,NSAY);
  if(p->touchDown)for(int i=0;i<NSAY;i++)if(p->ty>=RY(i)&&p->ty<RY(i)+21){sel=i;dir=p->tx>280?1:p->tx>118&&p->tx<146?-1:o==i?1:0;}
  if(o!=sel){tone();demo_();}
  if(dir){int v=S.say[sel],n=options(sel);do v=wrapi(v+dir,n);while(v==OWN&&!S.mine[sel][0]);S.say[sel]=v;tone();demo_();}
  if((d&(K_X|K_Y))||(p->touchDown&&p->ty>=PY+160&&p->ty<PY+186)){write_();return true;}
  if((d&(K_B|K_START))||(p->touchDown&&p->ty>=PY+186)){save_now();return false;}return true;}
static const char*val(int k){int v=S.say[k];return v==SILENT?"(says nothing)":v==OWN?S.mine[k]:v==SURPRISE||v>=options(k)?"(a surprise)":dlg_line(KEY[k],v-FIRST);}
static const char*full(int k){static int was=-1,wv=-1;static char b[100];int v=S.say[k];if(v!=SURPRISE)return dlg_fill(val(k));if(was!=k||wv!=v||talk_t>2.15f){snprintf(b,100,"%s",dlg(KEY[k]));}was=k;wv=v;return b;}
void say_top(void){sky2();app_focus=3;setcam(v3(0,1.18f,4.6f),0,0,38*PI/180);blob(v3(0,.01f,0),.45f,130);blobs_draw();Pose q=pose0(v3(0,0,0),PI+.25f*sinf(T*.7f),O_CLUB);q.talk=talk_t>0&&S.say[sel]!=SILENT&&fmodf(T,.28f)<.16f;
  if(sel==SAY_WIN||sel==SAY_GOOD){pose_cheer(&q,T);}else if(sel==SAY_LOSE||sel==SAY_BAD){q.hr=v3(.10f,1.10f,-.30f);q.lean=.10f;q.face=2;}else q.hr=v3(.38f,1.28f+.05f*sinf(T*9),-.1f);pal(ME,&q);
  gfx_2d();color(255,255,255,255);otext(200,4,LBL[sel],.85f,1,WHT);const char*s=full(sel);if(S.say[sel]==SILENT)s="...";float w=tw(s,0,1.15f);if(w>300)w=300;int r=wraprows(s,300/1.15f);float h=r*21+12;box2(200-w/2-14,32,w+28,h,250,252,255,248);color(250,252,255,248);tri2(192,32+h,208,32+h,200,42+h);color(24,30,60,255);wrap(200,38,s,300,1.15f,1);flush2();}
void say_bottom(void){color(255,226,130,255);text(160,3,"What my PAL says",1,.72f,1);
  for(int i=0;i<NSAY;i++){float y=RY(i);bool on=i==sel;box2(8,y,304,20,on?64:34,on?104:48,on?190:96,255);color(on?255:206,on?232:220,on?140:246,255);text(14,y+2,LBL[i],0,.92f,0);char b[80];snprintf(b,80,"%s",val(i));bool cut=false;while(tw(b,0,.86f)>(cut?126:134)&&strlen(b)>3){b[strlen(b)-1]=0;cut=true;}if(cut)strcat(b,"...");color(255,255,255,255);text(212,y+3,b,0,.86f,1);if(on){color(255,214,84,255);tri2(138,y+5,138,y+15,131,y+10);tri2(292,y+5,292,y+15,299,y+10);}}
  button(20,PY+160,280,24,false,"Advanced: write my own (X)",0);button(20,PY+187,280,22,false,"Done (B)",0);}
