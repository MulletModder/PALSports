// Things several games use: speech bubbles, hints, score plates.
#include "core.h"
int app_state(void);
const uint8_t REDC[3]={236,72,72},BLUC[3]={64,140,240},YELC[3]={255,212,72},GRNC[3]={96,206,110},DARK[3]={24,28,48};
int wraprows(const char*s,float w){color(0,0,0,0);return wrap(0,-900,s,w,1,0);}
static struct{char s[80];V3 at;float t;}bub[4];
const char*talk_of(int n){Npc*q=&npc[n];if(q->nline)return q->line[crnd(q->nline)];return "Good luck!";}
int bub_n,bub_force; // 1: also said when the PALs talk now and then, 2: always
bool hush(void){return S.lines==2||(S.lines==1&&crnd(3));}
// PALs talk in a soft mumble. Everybody has a pitch of their own, and long lines take longer. talker: the PAL who says the next bubble
int talker=-1;void wah(const char*s,int who,const V3*at){if(S.novoice||!*s)return;int n=strlen(s),k=who<0||who>=1000?0:kind_of(who);float p=who<0?1:.84f+((who*7)%11)*.036f;if(k==K_CONQ)p=.76f;if(k==K_HUG)p=.72f;if(k==K_NERD)p=1.26f;int c=S_WAH1+(n<14?0:n<36?3:6)+crnd(3);if(at)snd3(c,*at,1,p);else snd(c,.6f,p);}
void bubble(int w,V3 at,const char*s,float t){if(bub_force<2&&*s&&(bub_force?S.lines==2:hush()))return;bub_n+=*s!=0;snprintf(bub[w&3].s,80,"%s",s);bub[w&3].at=at;bub[w&3].t=t;wah(s,talker>=0?talker:1000+(w&3),&at);talker=-1;}
bool bubble_on(void){for(int i=0;i<4;i++)if(bub[i].t>0)return true;return false;}
void bubble_off(int w){bub[w&3].t=0;}
void bubbles_step(float dt){for(int i=0;i<4;i++)if(bub[i].t>0)bub[i].t-=dt;}
float bub_top;void bubbles_draw(void){float P[4][4];int np=0;int ord[4]={0,1,2,3};for(int i=0;i<4;i++)for(int j=i+1;j<4;j++)if(bub[ord[j]].t>bub[ord[i]].t){int t=ord[i];ord[i]=ord[j];ord[j]=t;}for(int o=0;o<4;o++){int i=ord[o];if(bub[i].t<=0)continue;float x,y;if(!project(bub[i].at,&x,&y))continue;float w=tw(bub[i].s,0,1);float bw=w>150?(w>290?w/3+34:w/2+30):w+16;if(bw>190)bw=190;int rows=wraprows(bub[i].s,bw-12);float bh=rows*18+8;x=clampf(x,bw/2+4,396-bw/2);y=clampf(y,bh+(app_state()==5?bub_top>0?bub_top:36:10),200);
  bool hit=true;for(int tr=0;tr<9&&hit;tr++){float tx=x+(tr?((tr+1)/2)*32*(tr&1?1:-1):0);if(tx<bw/2+4||tx>396-bw/2)continue;hit=false;for(int k=0;k<np;k++)if(fabsf(tx-P[k][0])<(bw+P[k][2])/2+3&&y-bh<P[k][1]+2&&y>P[k][1]-P[k][3]-2)hit=true;if(!hit)x=tx;}if(hit)continue;P[np][0]=x;P[np][1]=y;P[np][2]=bw;P[np++][3]=bh; // no bubble lies over another: it steps aside, or waits until there is room
  int a=255*clampf(bub[i].t*4,0,1);color(20,26,50,a);rect(x-bw/2-1,y-bh-1,bw+2,bh+2);tri2(x-7,y,x+7,y,x,y+9);color(255,255,255,a);rect(x-bw/2,y-bh,bw,bh);tri2(x-5,y,x+5,y,x,y+7);color(24,30,60,a);wrap(x,y-bh+4,bub[i].s,bw-12,1,1);}bub_top=0;}
void hint(const char*s){if(S.gyro||demo)return;float w=tw(s,0,.92f)+18;box2(200-w/2,219,w,18,20,28,60,190);color(235,242,255,255);text(200,219,s,0,.92f,1);}
void meter2(float x,float y,float w,float h,float k,float lo,float hi){gauge(x,y,w,h,k,255,170,50);color(90,230,120,150);rect(x+w*lo,y,w*(hi-lo),h);color(255,255,255,255);rect(x+w*clampf(k,0,1)-1.5f,y-3,3,h+6);}
void pdot(float x,float y,float r,const uint8_t*c,const char*s){color(14,18,36,255);disc(x,y,r+1.4f);col3(c,255);disc(x,y,r);if(s){color(255,255,255,255);stext(x,y-9*r/8,s,0,r/8,1);}}
