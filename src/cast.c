// The special characters: who they are, what they look like, when they turn up, and what beating them does.
// How each kind talks is in tools/dialogue.txt, in the sections that begin with the kind's name.
#include "core.h"
const char*const KINDN[NKIND]={"cheerful","grumpy","shy","braggy","dreamy","brainy","","","philtrumite","silent","italian","headhugger","tycoon","skeleton","astronaut","hero","banana","disco","knight","hotdog","counterforce","left2extract","viking","cowboy","pirate","wizard","ninja","chef","detective","jester","surfer","angel","farmer","fisher","lord","nerd","kernel","threeman","conqueror","mrx","grape","drool"};
#define SU(k) (NPLAIN+(k))
typedef struct{const char*n;uint8_t kind,skill,style,c1,c2,c3,sh,top,tc,skin,eyes,iris,brow,mouth,beard,hair,hc,glass,gc,mask,mc,height,build,gear;}Row_;
enum{GN=0,GX=SK_SPEC,GC=SK_CROW}; // what they play with: nothing special, the special pieces, the crowbar, or a skin color
static const Row_ TB[]={
 // name        kind        lv style   c1 c2 c3 sh  top tc skin ey ir br mo be ha hc gl gc ma mc he bu gear
 {"Philtrex", K_PHIL,     2,SU(10), 12,13,12,12,  0, 0, 1, 1, 0, 3, 6, 9, 3, 1, 0, 0, 0, 0, 5, 1,NSKIN+10},
 {"Bristlor", K_PHIL,     2,SU(10), 12,13,12,12,  0, 0, 3, 3, 0, 6, 8, 9,11, 1, 0, 0, 0, 0, 6, 2,NSKIN+10},
 {"Stachion", K_PHIL,     2,SU(10), 12,13,12,12,  0, 0, 0, 2, 0, 3, 8, 9, 7, 3, 0, 0, 0, 0, 4, 1,NSKIN+10},
 {"Lord Lip", K_PHIL,     2,SU(10), 12,13,12,12,  0, 0, 2, 0, 0, 6, 6, 9, 2, 6, 0, 0, 0, 0, 5, 1,NSKIN+10},
 {"Silent Sam",K_HAZ,     1,SU(8),   1,15,12,15,  0, 0, 0, 1, 0, 3, 6, 1, 3, 1, 0, 0, 0, 0, 4, 1,NSKIN+8},
 {"Hush",     K_HAZ,      1,SU(8),   6,15,12,15,  0, 0, 3, 2, 0, 3, 8, 0,17, 1, 3, 0, 0, 0, 3, 0,NSKIN+8},
 {"Gino",     K_ITAL,     1,SU(11), 12, 5,12,10, 41, 5, 1, 0, 0, 2, 0, 2, 3, 1, 0, 0, 0, 0, 2, 2,NSKIN+11},
 {"Peppe",    K_ITAL,     0,SU(11),  2, 8,12,10, 41, 8, 1, 2, 0, 1, 1, 7,12, 1, 0, 0, 0, 0, 5, 0,NSKIN+11},
 {"Carlo",    K_ITAL,     2,SU(11),  6, 1,12,10, 41, 1, 2, 3, 0, 2, 5, 9, 1, 1, 0, 0, 0, 0, 1, 2,NSKIN+11},
 {"Mrrgh",    K_HUG,      0,4,       3,10,14,15, 40, 0, 2, 0, 0, 0, 6, 0, 3, 1, 0, 0, 0, 0, 3, 1,3},
 {"Unngh",    K_HUG,      1,6,      14, 0,15,15, 40, 0, 0, 0, 0, 0, 3, 1, 9, 2, 0, 0, 0, 0, 4, 2,3},
 {"Goldie",   K_GOLD,     1,SU(0),   2,15,15,15, 31, 0, 3, 6, 0, 1, 4, 0, 5, 1, 4, 2, 0, 0, 3, 1,9},
 {"Rattles",  K_SKEL,     1,SU(1),  12,15,15,15, 32, 0, 9, 1, 0, 7, 5, 0, 0, 0, 0, 0, 0, 0, 4, 0,NSKIN+1},
 {"Cosmo",    K_ASTRO,    1,SU(2),  12, 6,12,12, 33, 0, 1, 2, 0, 1, 1, 0, 4, 3, 0, 0, 0, 0, 3, 1,NSKIN+2},
 {"Captain OK",K_HERO,    1,SU(3),   6, 0, 0, 0, 34, 2, 1, 0, 0, 2, 5, 0, 7, 1, 0, 4, 0, 0, 6, 2,NSKIN+3},
 {"Peel",     K_BANANA,   0,SU(4),   2,10, 2,10, 35, 0, 0, 6, 0, 0, 3, 0, 0, 0, 0, 0, 0, 0, 5, 0,NSKIN+4},
 {"Boogie",   K_DISCO,    1,SU(5),  12, 2,12,12, 36, 0, 3, 6, 0, 1, 5, 3, 13,1, 3, 2, 0, 0, 4, 1,NSKIN+5},
 {"Sir Clank",K_KNIGHT,   1,SU(6),  13,14,13,14, 37, 0, 0, 1, 0, 2, 6, 6, 3, 3, 0, 0, 0, 0, 5, 2,NSKIN+6},
 {"Frank",    K_HOTDOG,   0,SU(7),   1, 0, 1,10, 38, 0, 1, 3, 0, 5, 1, 0, 0, 0, 0, 0, 0, 0, 1, 2,NSKIN+7},
 {"Sgt Flash",K_CF,       2,SU(9),  11,10,11,10,  7, 0, 1, 1, 0, 3, 6, 1, 3, 1, 0, 0, 5, 1, 4, 1,NSKIN+9},
 {"Cpl Smoke",K_CF,       1,SU(9),  11,10,11,10,  7, 0, 3, 3, 0, 6, 8, 0, 9, 1, 0, 0, 3, 8, 3, 0,NSKIN+9},
 {"Riley",    K_L2E,      1,SU(9),  11,10,11,10,  3, 4, 0, 2, 0, 5, 9, 0,16, 2, 0, 0, 0, 0, 2, 0,1},
 {"Doc Moss", K_L2E,      2,SU(9),  11,10,11,10, 17, 4, 2, 1, 0, 3, 7, 6, 1, 6, 1, 0, 0, 0, 4, 2,1},
 {"Ulf",      K_VIKING,   1,SU(12), 10,11,10,10, 24,13, 0, 1, 0, 2, 5, 8,17, 3, 0, 0, 0, 0, 6, 2,NSKIN+12},
 {"Sigrid",   K_VIKING,   2,SU(12), 10,11,10,10, 24,13, 0, 3, 0, 3, 4, 0,21, 4, 0, 0, 0, 0, 4, 1,NSKIN+12},
 {"Bjorn",    K_VIKING,   0,SU(12), 10,11,10,10, 24,13, 1, 0, 0, 1, 1, 8,22, 8, 0, 0, 0, 0, 5, 2,NSKIN+12},
 {"Dusty",    K_COWBOY,   1,SU(13), 11, 0, 7,10, 25,11, 2, 1, 0, 2, 4, 3, 3, 1, 0, 0, 0, 0, 5, 0,NSKIN+13},
 {"Clay",     K_COWBOY,   2,SU(13), 11, 0, 7,10, 25,15, 1, 2, 0, 3, 6, 1,12, 2, 0, 0, 0, 0, 4, 1,NSKIN+13},
 {"June",     K_COWBOY,   0,SU(13), 11, 0, 7,10, 25, 9, 3, 0, 0, 1, 1, 0,22, 1, 0, 0, 0, 0, 2, 1,NSKIN+13},
 {"Red Bess", K_PIRATE,   1,SU(14), 12, 0,15,15, 42,15, 0, 3, 0, 1, 5, 0,18, 8, 0, 0, 0, 0, 4, 1,NSKIN+14},
 {"Salty",    K_PIRATE,   2,SU(14), 12, 0,15,15, 42, 0, 2, 2, 0, 2, 8, 6,12, 6, 0, 0, 0, 0, 3, 2,NSKIN+14},
 {"Merlo",    K_WIZARD,   2,SU(15),  8, 2, 8, 8, 22, 8, 0, 0, 0, 1, 0, 8,17, 7, 1, 2, 0, 0, 5, 0,NSKIN+15},
 {"Kage",     K_NINJA,    2,SU(16), 15, 0,15,15, 49,15, 1, 3, 0, 3, 6, 0, 0, 1, 0, 0, 0, 0, 3, 0,NSKIN+16},
 {"Basil",    K_CHEF,     1,SU(17), 12, 0,14,15, 29,12, 1, 2, 0, 1, 3, 2, 3, 1, 0, 0, 0, 0, 2, 2,GX},
 {"Inspector",K_DETECT,   2,6,      11,10,10,10, 43,11, 0, 1, 0, 1, 4, 9, 4, 2, 1, 2, 0, 0, 4, 1,5},
 {"Jingles",  K_JESTER,   1,3,       8, 2, 8, 0, 44, 0, 6, 6, 0, 1, 5, 0, 0, 0, 0, 0, 0, 0, 1, 1,8},
 {"Finn",     K_SURFER,   0,1,       5,12, 6, 2, 45,14, 2, 0, 0, 0, 1, 1,18, 4, 0, 0, 0, 0, 4, 1,5},
 {"Celeste",  K_ANGEL,    1,0,      12, 2,12,12, 46, 0, 3, 6, 0, 1, 0, 0,17, 4, 0, 0, 0, 0, 3, 0,9},
 {"Maizie",   K_FARMER,   1,0,       0,12,10,10, 47, 2, 0, 2, 0, 0, 1, 0,22, 3, 0, 0, 0, 0, 2, 1,GX},
 {"Gil",      K_FISHER,   0,5,       2, 7,14,15, 48, 6, 1, 0, 0, 0, 7, 8, 3, 6, 0, 0, 0, 0, 3, 2,5},
 {"Lord Monty",K_LORD,    2,FROBE,     8, 2,14,15, 20,15, 0, 7, 3, 2, 4, 2, 9, 5, 6, 2, 0, 0, 5, 1,9},
 {"Lady Plume",K_LORD,    1,FROBE,     9,12,14,15, 21, 0, 1, 7, 6, 4,16, 0,21, 6, 6, 2, 0, 0, 3, 0,NSKIN+8},
 {"Threeman", K_THREE,    2,SU(8),   1,15,12,15,  0, 0, 1, 5, 2, 2, 6, 4, 3, 2, 2, 0, 0, 0, 4, 1,GC},
 {"The Kernel",K_KERNEL,  2,1,      12, 0, 0,12, 15,12, 1, 0, 0, 1, 3, 3,12, 7, 0, 0, 0, 0, 5, 1,GX},
 {"Conqueror",K_CONQ,     2,SU(10), 12,13,12,12,  0, 0, 1, 4, 2, 3,21, 9, 24, 7, 0, 0, 0, 0, 6, 2,NSKIN+10},
 {"Handlebara",K_PHIL,     2,SU(10), 12,13,12,12,  0, 0, 1, 3, 3, 6, 8, 9,18, 3, 0, 0, 0, 0, 5, 1,NSKIN+10},
 {"Whiskar",   K_PHIL,     2,SU(10), 12,13,12,12,  0, 0, 3, 0, 0, 3, 6, 9,12, 1, 0, 0, 0, 0, 6, 2,NSKIN+10},
 {"Fuzzara",   K_PHIL,     2,SU(10), 12,13,12,12,  0, 0, 2, 2, 4, 3, 8, 9,20, 2, 0, 0, 0, 0, 3, 0,NSKIN+10},
 {"Tashmir",   K_PHIL,     2,SU(10), 12,13,12,12,  0, 0, 4, 1, 0, 6, 6, 9, 2, 1, 0, 0, 0, 0, 4, 1,NSKIN+10},
 {"Upperlip",  K_PHIL,     2,SU(10), 12,13,12,12,  0, 0, 0, 6, 5, 3, 6, 9, 7, 6, 0, 0, 0, 0, 5, 2,NSKIN+10},
 {"Milton",   K_NERD,     1,FROBE+3,  12, 0, 6,15,  0, 0, 0, 0, 0, 1, 1, 0, 4, 3, 2, 0, 0, 0, 2, 0,0},
 {"Dextra",   K_NERD,     2,FROBE+3,  12, 0, 6,15,  0, 0, 2, 2, 0, 0, 1, 0,20, 1, 1, 0, 0, 0, 3, 0,0},
 {"Poindex",  K_NERD,     0,FROBE+3,  12, 0, 6,10,  0, 0, 1, 6, 0, 4, 7, 0, 3, 1, 1, 1, 0, 0, 5, 0,0},
 {"Prof Quark",K_NERD,    2,FROBE+3,  12, 0, 6,15,  0, 0, 3, 1, 0, 2, 0, 1, 1, 6, 2, 5, 0, 0, 4, 2,0},
 {"Mr X",     K_MRX,      2,FROBE+2,   7,12,15,15,  0, 0, 0, 5, 4, 3, 6, 0,25, 1, 0, 0, 0, 0, 5, 0,0},
 {"Dr. Keliver",K_NERD,   2,FROBE+3,  12, 0, 6,15,  0, 0, 1, 3, 0, 5, 1, 0, 0, 6, 2, 0, 0, 0, 3, 1,0}, // bald, glasses, and very proud of his tie
 {"Vina",     K_GRAPE,    2,1,       8,12,12,12, 18, 8, 0, 0, 0, 0,18, 0,20, 2, 4, 0, 0, 0, 3, 1,0}, // the face of Grape Escape soda: purple visor, round shades
 {"Blaze",    K_DROOL,    2,1,       0, 2, 0,15, 17, 0, 0, 0, 3, 2,30, 8, 5, 3, 0, 0, 0, 0, 4, 2,0}, // the face of Dragon Drool hot sauce: ginger spikes, a big beard, red headband
};
#define NTB ((int)(sizeof TB/sizeof*TB))
static uint8_t gears[MAXNPC][16];
const uint8_t*npc_gear(int n){return n<0||n>=MAXNPC||!npc[n].kind?0:gears[n];}
int nspecial;
void special_cast(void){nspecial=NTB;for(int i=0;i<NTB&&nnpc<MAXNPC-20;i++){const Row_*r=&TB[i];int id=nnpc;Npc*n=&npc[nnpc++];memset(n,0,sizeof*n);Look*l=&n->l;rnd_seed(777+i*91);random_look(l);random_outfits(l);
  l->skin=r->skin;l->eyes=r->eyes;l->iris=r->iris;l->brow=r->brow;l->browh=0;l->lines=0;l->mouth=r->mouth;l->msize=2;l->my=3;l->mx=2;l->nsize=2;l->ny=3;l->nx=2;l->beard=r->beard;l->beardcol=r->hc;l->hair=r->hair;l->haircol=r->hc;l->beads=r->hc==4?0:16;l->top=r->top;l->topcol=r->tc;l->glass=r->glass;l->glasscol=r->gc;l->mask=r->mask;l->maskcol=r->mc;l->height=r->height;l->build=r->build;
  bool suit=(r->style>=NPLAIN&&r->style!=FROBE)||r->kind==K_KERNEL;for(int k=0;k<O_N;k++){if(suit)l->out[k]=(Outfit){r->style,r->c1,r->c2,r->c3,r->sh,0};else{l->out[k]=(Outfit){k==O_CLUB?r->style:l->out[k].style%2,r->c1,r->c2,k==O_TENNIS||k==O_BASKET||k==O_BOXING?r->c2:r->c3,r->sh,0};}}
  if(r->kind==K_KERNEL){for(int k=0;k<O_CLUB;k++)l->out[k].style=4;l->nose=1;l->browh=4;l->name[NM_FLAGS]=8;}
  if(r->kind==K_THREE){l->glasscol=0;l->browh=1;l->nose=3;l->my=2;l->lines=2;}
  if(r->kind==K_DROOL){for(int k=0;k<O_N;k++)l->out[k].style=0;l->nose=2;l->mouth=23;l->msize=3;l->my=4;}
  if(r->kind==K_GRAPE){for(int k=0;k<O_N;k++)l->out[k].style=0;l->beads=8;l->glasscol=0;l->nose=3;l->msize=1;l->lipcol=0;}
  if(r->kind==K_MRX){l->lines=2;l->nose=3;l->browh=2;}
  snprintf(l->name,12,"%s",r->n);l->name[NM_FLAGS]=r->kind==K_PHIL||r->kind==K_HAZ||r->kind==K_THREE||r->kind==K_MRX?4:r->kind==K_KERNEL?8:r->kind==K_CONQ?(char)(4|FIST_):0;n->skill=r->skill;n->sports=127;n->kind=r->kind;
  for(int g=0;g<13;g++)gears[id][g]=r->gear==GC?((1|2|8|128|256|1024)>>g&1?SK_CROW:g==4||g==2||g==11||g==9?NSKIN+8:0):r->gear;}}
// which kind somebody is: the special ones know, your own PALs and everybody else go by what they wear
int kind_of(int n){const Npc*q=&npc[n];if(q->kind)return q->kind;const Look*l=&q->l;if(l->top==40)return K_HUG;int s=l->out[O_CLUB].style-NPLAIN;if(s==NSUIT+3)return K_NERD;static const uint8_t K[NSUIT]={K_GOLD,K_SKEL,K_ASTRO,K_HERO,K_BANANA,K_DISCO,K_KNIGHT,K_HOTDOG,K_HAZ,0,K_PHIL,K_ITAL,K_VIKING,K_COWBOY,K_PIRATE,K_WIZARD,K_NINJA,K_CHEF};
  if(s==9)return l->name[0]&1?K_CF:K_L2E;if(s>=0&&s<NSUIT)return K[s];switch(l->top){case 42:return K_PIRATE;case 43:return K_DETECT;case 44:return K_JESTER;case 45:return K_SURFER;case 46:return K_ANGEL;case 47:return K_FARMER;case 48:return K_FISHER;case 24:return K_VIKING;case 25:return K_COWBOY;}return n%6;} // six everyday tempers
bool boss(int n){int k=npc[n].kind;return k==K_KERNEL||k==K_THREE||k==K_CONQ;}
static int nth(int from,int to,const int*no,int nn){int c[MAXNPC],m=0;for(int i=0;i<nnpc;i++){int k=npc[i].kind;if(k<from||k>to)continue;bool bad=false;for(int j=0;j<nn;j++)bad|=no[j]==i;if(!bad)c[m++]=i;}return m?c[irnd(m)]:-1;}
// a chance for a special rival; -1: an ordinary one. The Kernel comes once in about 120 matches, the Conqueror as often but only in boxing, Threeman once in 60, Mr X once in 48
int special_pick(int sport,int slot,const int*no,int nn){if(!slot){int r=irnd(240);if(r<2)return nth(K_KERNEL,K_KERNEL,no,nn);if(r<6)return nth(K_THREE,K_THREE,no,nn);if(r<8&&sport==4)return nth(K_CONQ,K_CONQ,no,nn);if(r>=8&&r<13)return nth(K_MRX,K_MRX,no,nn);if(r>=13&&r<18)return nth(K_GRAPE,K_GRAPE,no,nn);if(r>=18&&r<23)return nth(K_DROOL,K_DROOL,no,nn);}int r=irnd(100);if(r<15)return S.skill<2&&!demo?-1:nth(K_PHIL,K_PHIL,no,nn);if(r<45)return nth(K_PHIL+1,K_KERNEL-1,no,nn);return -1;}
// how good a rival plays: philtrumites play on Ultra Hard, a level of their own where nobody else turns up, with less mistakes (edge), faster and stronger (fast)
int force_rival=-1; // tests
int phil_pick(int sport,const int*no,int nn){return sport==4&&!nn&&irnd(12)==0?nth(K_CONQ,K_CONQ,no,nn):nth(K_PHIL,K_PHIL,no,nn);}
void rival_level(int n){int k=n>=0&&n<nnpc?npc[n].kind:0;M.skill=S.skill>2?2:S.skill;M.edge=M.fast=1;if(demo&&force_rival<0&&S.skill<3)return;if(k==K_PHIL||S.skill>2)M.skill=2,M.edge=.40f,M.fast=1.22f;if(boss(n))M.skill=2,M.edge=.40f,M.fast=k==K_CONQ?1.34f:1.22f;}
// after a match that you won against the 3DS
void beat(int n){int k=npc[n].kind;if(!k)return;S.cnt[C_SPEC]++;if(k<K_KERNEL)S.cnt[C_KINDS]|=1<<(k-K_PHIL);switch(k){case K_PHIL:S.cnt[C_PHIL]++;break;case K_HAZ:S.cnt[C_HAZ]++;break;case K_ITAL:S.cnt[C_ITAL]++;break;case K_HUG:S.cnt[C_HUG]++;break;case K_CF:case K_L2E:S.cnt[C_SOLD]++;break;case K_KERNEL:S.cnt[C_BOSS]|=1;give(P_HEN);break;case K_THREE:S.cnt[C_BOSS]|=2;give(12+8);give(P_CROW);break;case K_CONQ:S.cnt[C_BOSS]|=4;S.cnt[C_PHIL]++;if(!owned(P_CONQ)&&!S.skin[4])S.skin[4]=SK_CROW;give(P_CONQ);break;case K_GRAPE:S.cnt[C_BOSS]|=8;S.knows|=4;break;case K_DROOL:S.cnt[C_BOSS]|=16;S.knows|=8;break;}if(S.cnt[C_PHIL]>=50)give(12+10);}
