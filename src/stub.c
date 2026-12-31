#include "core.h"
static void n(void){}static void u(const Pad*p,float d){finish(3,"stub");}static void t(void){}static void b(Pad*p){}
#ifndef HAVE_TENNIS
const Sport TENNIS={"Tennis","Coming",0,"1|2|3",{1,2,3},{0},0,n,u,t,t,t,b,0};
#endif
#ifndef HAVE_BASEBALL
const Sport BASEBALL={"Baseball","Coming",0,"1|2|3",{1,2,3},{0},0,n,u,t,t,t,b,0};
#endif
#ifndef HAVE_BOWLING
const Sport BOWLING={"Bowling","Coming",0,"1|2|3",{1,2,3},{0},0,n,u,t,t,t,b,0};
#endif
#ifndef HAVE_GOLF
const Sport GOLF={"Golf","Coming",0,"1|2|3",{1,2,3},{0},0,n,u,t,t,t,b,0};
#endif
#ifndef HAVE_BOXING
const Sport BOXING={"Boxing","Coming",0,"1|2|3",{1,2,3},{0},0,n,u,t,t,t,b,0};
#endif
#ifndef HAVE_BASKET
const Sport BASKET={"Basketball","Coming",0,"1|2|3",{1,2,3},{0},0,n,u,t,t,t,b,0};
#endif
#ifndef HAVE_HOLDEM
const Sport HOLDEM={"Texas hold'em","Coming",0,"1|2|3",{1,2,3},{0},0,n,u,t,t,t,b,0};
#endif
#ifndef HAVE_POOL
const Sport POOL={"Pool","Coming",0,"1|2|3",{1,2,3},{0},0,n,u,t,t,t,b,0};
#endif
#ifndef HAVE_DARTS
const Sport DARTS={"Darts","Coming",0,"1|2|3",{1,2,3},{0},0,n,u,t,t,t,b,0};
#endif
#ifndef HAVE_BEERPONG
const Sport BEERPONG={"Beer pong","Coming",0,"1|2|3",{1,2,3},{0},0,n,u,t,t,t,b,0};
#endif
#ifndef HAVE_PINGPONG
const Sport PINGPONG={"Ping pong","Coming",0,"1|2|3",{1,2,3},{0},0,n,u,t,t,t,b,0};
#endif
#ifndef HAVE_AIRHOCKEY
const Sport AIRHOCKEY={"Air hockey","Coming",0,"1|2|3",{1,2,3},{0},0,n,u,t,t,t,b,0};
#endif
#ifndef HAVE_GOLF
void golf_view(void){}
#endif
#ifndef HAVE_MEDIA
void media_init(void){}void media_tv(bool a,bool b){}void media_exit(void){}void media_tick(float d){}void media_panel(void){}void media_touch(const Pad*p){}bool media_playing(void){return false;}bool media_picture(int*i,float*u,float*v,float*a){return false;}void media_keys(const Pad*p){}float media_level(int i){return 0;}bool media_full,media_big;bool media_wide(void){return false;}void media_big_draw(void){}bool media_hush(void){return false;}float media_loud(void){return 0;}
#endif
