// Everything the PALs and the announcer say. romfs/dialogue.txt has the game's own lines; the player's file
// /3ds/PALSports/dialogue.txt, made on the PAL maker site, replaces whole sections of it. An empty section stays silent.
#include "core.h"
#define NSEC 480
#define NLINE 3200
typedef struct{char key[28];int first,n,last;}Sec;static Sec sec[NSEC];static int nsec,nline_;static const char*line_[NLINE];int dlg_n;const char*dlg_name="";
static void parse(char*t){Sec*s=0;while(t&&*t){char*e=strpbrk(t,"\r\n"),*nx=e?e+1:0;if(e)*e=0;while(*t==' ')t++;int l=strlen(t);while(l&&t[l-1]==' ')t[--l]=0;
    if(*t=='['){char*q=strchr(t,']');if(q){*q=0;s=0;for(int i=0;i<nsec;i++)if(!strcmp(sec[i].key,t+1))s=&sec[i];if(!s&&nsec<NSEC){s=&sec[nsec++];snprintf(s->key,28,"%s",t+1);}if(s)s->first=nline_,s->n=0,s->last=-1;}}
    else if(*t&&*t!='#'&&s&&nline_<NLINE){for(char*c=t;*c;c++)if((uint8_t)*c<32||(uint8_t)*c>126)*c=' ';line_[nline_++]=t;s->n++;}
    t=nx;}}
void dlg_init(void){int n;char*d=plat_load("dialogue.txt",&n);char*b=malloc(n+1);nsec=nline_=0;if(d&&b){memcpy(b,d,n);b[n]=0;free(d);parse(b);}parse(plat_text("dialogue.txt"));}   // the texts stay in memory: the lines point into them
static const char*raw(const char*key){for(int i=0;i<nsec;i++)if(!strcmp(sec[i].key,key)){Sec*s=&sec[i];if(!s->n)return "";int k=crnd(s->n);if(k==s->last)k=wrapi(k+1,s->n);s->last=k;return line_[s->first+k];}return "";}
const char*dlg_fill(const char*r){static char o[4][100];static int w;char*b=o[w=(w+1)&3];int n=0;while(*r&&n<98){const char*v=0;char num[12];int l=0;if(*r=='{'){if(!strncmp(r,"{you}",5))v=ME->name,l=5;else if(!strncmp(r,"{rival}",7))v=rname(0),l=7;else if(!strncmp(r,"{name}",6))v=dlg_name,l=6;else if(!strncmp(r,"{n}",3))snprintf(num,12,"%d",dlg_n),v=num,l=3;}if(v){while(*v&&n<98)b[n++]=*v++;r+=l;}else b[n++]=*r++;}b[n]=0;return b;}
const char*dlg(const char*key){return dlg_fill(raw(key));}
int dlg_count(const char*key){for(int i=0;i<nsec;i++)if(!strcmp(sec[i].key,key))return sec[i].n;return 0;}const char*dlg_line(const char*key,int k){for(int i=0;i<nsec;i++)if(!strcmp(sec[i].key,key)&&k<sec[i].n)return line_[sec[i].first+k];return "";}
// what a situation is for the one who speaks: something good, something bad, small talk ...
static const char*mood_of(const char*key){static const char*const M_[][2]={{"start","start"},{"win","win"},{"lose","lose"},{"greet","greet"},{"arrive","arrive"},{"good","good"},{"strike","good"},{"putt","good"},{"raise","good"},{"allin","good"},{"take","good"},{"taunt","good"},{"down","good"},{"up","good"},{"block","good"},{"steal","good"},{"foul","good"},{"bad","bad"},{"youstrike","bad"},{"homerun","bad"},{"water","bad"},{"hurt","bad"},{"lost","bad"},{"trouble","bad"},{"fold","bad"},{"bust","bad"}};
  const char*d=strrchr(key,'.');d=d?d+1:key;if(!strcmp(key,"holdem.win"))return "good";if(!strcmp(key,"holdem.lose"))return "bad";if(!strcmp(key,"chess.check"))return "good";for(unsigned i=0;i<sizeof M_/sizeof*M_;i++)if(!strcmp(d,M_[i][0]))return M_[i][1];return "idle";}
// what one kind of PAL says to another, and the answer: a line "kind: line | answer" in the section of the one who begins
static const char*pkind(int n){int k=kind_of(n);return k<K_PHIL?"pal":k==K_NERD&&!strncmp(npc[n].l.name,"Dr. Keliver",11)?"keliver":KINDN[k];}
bool pair_line(int a,int b,char*say_,char*ans,int len){char key[40];snprintf(key,40,"pair.%s",pkind(a));const char*w=pkind(b);int l=strlen(w);for(int i=0;i<nsec;i++)if(!strcmp(sec[i].key,key))for(int k=0;k<sec[i].n;k++){const char*t=line_[sec[i].first+k];if(strncmp(t,w,l)||t[l]!=':')continue;t+=l+1;while(*t==' ')t++;char q[180];snprintf(q,180,"%s",t);char*bar=strchr(q,'|');ans[0]=0;if(bar){char*z=bar;while(z>q&&z[-1]==' ')z--;*z=0;bar++;while(*bar==' ')bar++;snprintf(ans,len,"%s",dlg_fill(bar));}snprintf(say_,len,"%s",dlg_fill(q));return true;}return false;}
bool mute(int n){int k=kind_of(n);return k==K_HAZ||k==K_THREE;}
// the words of PAL n: hazard suits and Threeman say nothing, special PALs have lines of their own, everybody else mixes the game's lines with those of their temper
const char*voice(int n,const char*key){int k=kind_of(n);char b[64];const char*s="",*m=mood_of(key);if(mute(n))return "";if(k==K_NERD&&!strncmp(npc[n].l.name,"Dr. Keliver",11)){snprintf(b,64,"keliver.%s",m);if(*(s=dlg(b)))return s;}if(k<K_PHIL&&(crnd(2)||!strcmp(m,"arrive")))return dlg(key);
  snprintf(b,64,"%s.%s",KINDN[k],key);if(!*(s=dlg(b))){snprintf(b,64,"%s.%s",KINDN[k],m);s=dlg(b);}if(!*s&&!strcmp(m,"greet")){snprintf(b,64,"%s.idle",KINDN[k]);s=dlg(b);}if(!*s){snprintf(b,64,"%s.any",KINDN[k]);s=dlg(b);}return !*s&&k<K_PHIL?dlg(key):s;}
const char*own_line(int n,const char*key){const Npc*q=&npc[n];return !mute(n)&&q->mine&&q->nline&&crnd(3)==0?q->line[crnd(q->nline)]:voice(n,key);}
bool chat_as(int slot,int n,V3 at,const char*key,float t){if(NET)return false;const char*s=own_line(n,key);if(!*s)return false;talker=n;bubble(slot&3,at,s,t);return true;}
bool chat(int slot,V3 at,const char*key,float t){if(!NET)me_hear(mood_of(key));return chat_as(slot,M.rival[slot&3],at,key,t);}
void call_(const char*key,float t,int r,int g,int b){const char*s=dlg(key);if(*s)sayc(s,t,r,g,b);}
