#ifdef TESTLOG
#include "../src/core.h"
#include <stdio.h>
#include <string.h>
#include "../src/net.h"
int app_state(void);void app_res(char*);
#include <stdlib.h>
extern bool demo;void app_goto(int,int);void app_start(int);extern FILE*test_log;
static bool net_test(Pad*p,float dt){static int on=-1;static bool host;static float t,lg;static uint32_t r;static int hold,go,st=-1;static uint32_t held;extern FILE*tl_;t+=dt;
  if(on<0){if(t<4)return true;FILE*f=fopen("sdmc:/3ds/PALSports/test.txt","r");if(!f){on=0;return false;}char w[8]="",c[16]="";fscanf(f,"%7s %15s",w,c);fclose(f);on=1;host=w[0]=='h';r=host?77:991;strcpy(S.pals[0].name,host?"Hosty":"Guesty");app_goto(18,0);if(host){net_setup.sport=atoi(c);net_host();fprintf(tl_,"CODE %s\n",net_code);}else net_join(c);app_goto(19,0);fflush(tl_);t=0;}
  if(!on)return false;if(app_state()!=st){st=app_state();fprintf(tl_,"NET state %d at %.1f msg %s\n",st,t,net_msg);fflush(tl_);}
  if(st==19&&host&&net_friend&&t>2&&!go){go=1;net_go();}
  if((lg+=dt)>5){lg=0;char b[100];fprintf(tl_,"NET t %.1f game %.2f mid %d delay %d stall %.2f relays %d friend %d\n",t,T,net_mid,net_delay,net_stall,net_meeting(),net_friend);for(int i=0;i<3;i++)if(net_diag(i,b,100))fprintf(tl_,"  %s\n",b);fflush(tl_);}
  if(st==5){if(--hold<=0){r=r*1664525u+1013904223u;hold=2+(r>>8)%14;static const uint32_t B[8]={K_A,K_A,K_B,K_X,K_Y,0,K_A,0};held=B[(r>>16)&7];}static uint32_t o;p->held=held;p->down=held&~o;o=held;p->cx=(int)((r>>8)%5-2)*.5f;p->cy=(int)((r>>12)%5-2)*.5f;}
  if(st==7){static int d;if(!d++){char b[100];app_res(b);fprintf(tl_,"NET END %s rng %08x at %.2f\n",b,(unsigned)net_seed,T);fflush(tl_);}}
  return true;}
void test_pad(Pad*p,float dt){if(net_test(p,dt))return;static float t;static int k=-1;if(p->held&(K_A|K_B))return;t+=dt;static const int S0=6;static int nw;if(nw<4){static const float W[4]={2,7,7,17};if(t>W[nw]){t=0;if(nw==2){for(int i=0;i<nnpc;i++)if(npc[i].kind==K_CONQ)force_rival=i;app_start(4);}else if(nw==0){S.pals[0].top=34;S.pals[0].topcol=2;S.pals[0].glasscol=4;say_open();app_goto(21,0);}else if(nw==1)app_goto(16,0);else force_rival=-1;nw++;}return;}if(k<0){if(t<6)return;k=0;t=0;app_goto(12,0);return;}
  if(k<3){if(k==0&&t>3){p->touch=p->touchDown=true;p->tx=100;p->ty=135;k=1;t=0;}else if(k==1&&t>6){p->touch=p->touchDown=true;p->tx=285;p->ty=105;k=2;t=0;}else if(k==2&&t>1){p->touch=p->touchDown=true;p->tx=100;p->ty=135;k=3;t=0;}return;}
  if(k==3){if(t>10){k=4;t=99;}return;}
  if(k<17){if(t>10){extern FILE*tl_;int g=k-4;demo=true;app_start(g);if(tl_)fprintf(tl_,"game %d\n",g);k++;t=0;}return;}
  static const int ST[6]={14,15,16,17,18,19};if(k<23&&t>8){demo=false;app_goto(ST[k-17],0);k++;t=0;}}
#endif
