// PAL SPORTS - what every part of the game shares: maths, 2D and 3D drawing, PALs, sound, match setup.
#pragma once
#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <math.h>
#include "gfx.h"
#include "modelids.h"
#include "sndids.h"
#define PI 3.14159265f
typedef struct { float x,y,z; } V3;
static inline V3 v3(float x,float y,float z){V3 r={x,y,z};return r;}
static inline V3 add(V3 a,V3 b){return v3(a.x+b.x,a.y+b.y,a.z+b.z);}
static inline V3 sub(V3 a,V3 b){return v3(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V3 mul(V3 a,float k){return v3(a.x*k,a.y*k,a.z*k);}
static inline float dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V3 cross(V3 a,V3 b){return v3(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float len(V3 a){return sqrtf(dot(a,a));}
static inline V3 norm(V3 a){float l=len(a);return l>1e-6f?mul(a,1/l):v3(0,0,-1);}
static inline V3 mix3(V3 a,V3 b,float t){return add(a,mul(sub(b,a),t));}
static inline float clampf(float v,float a,float b){return v<a?a:v>b?b:v;}
static inline float mixf(float a,float b,float t){return a+(b-a)*t;}
static inline float smooth(float t){t=clampf(t,0,1);return t*t*(3-2*t);}
static inline float dist2(float ax,float az,float bx,float bz){return hypotf(ax-bx,az-bz);}
static inline float angdiff(float a,float b){float d=fmodf(a-b,2*PI);if(d>PI)d-=2*PI;if(d<-PI)d+=2*PI;return d;}
static inline float yaw_to(float dx,float dz){return atan2f(-dx,-dz);}         // yaw 0 looks along -z
static inline float approach(float v,float to,float step){return v<to?fminf(v+step,to):fmaxf(v-step,to);}
float rnd(void); float rnd2(void); int irnd(int n);                                 // 0..1, -1..1, 0..n-1
M4 ident(void); M4 mm(M4 a,M4 b); M4 mt(float x,float y,float z); M4 ms(float x,float y,float z); M4 rx(float a); M4 ry(float a); M4 rz(float a); V3 xf(const M4*m,V3 p);
// ---- textures
enum { TX_WHITE,TX_GRASS,TX_DIRT,TX_COURT,TX_CANVAS,TX_CONCRETE,TX_LANE,TX_PARQUET,TX_CROWD,TX_ADS,TX_CAMO,TX_BBALL,TX_MIPS,TX_FACES=TX_MIPS,TX_FONT,TX_BLOB,TX_IRIS,TX_BEARD,TX_JERSEY,TX_NET,TX_LOGO,TX_LINE,TX_BLADES,TX_SUITS,TX_ACH,TX_LETTERS,TX_GRAPE,TX_N };
extern int tex[TX_N];
// ---- 2D, in pixels
void color(int r,int g,int b,int a); void col3(const uint8_t*c,int a); void rect(float x,float y,float w,float h); void tri2(float ax,float ay,float bx,float by,float cx,float cy);
void line2(float ax,float ay,float bx,float by,float w); void disc(float x,float y,float r); void ring2(float x,float y,float r,float w); void box2(float x,float y,float w,float h,int r,int g,int b,int a);
float tw(const char*s,int big,float k); void text(float x,float y,const char*s,int big,float k,int al); void stext(float x,float y,const char*s,int big,float k,int al);   // al: 0 left, 1 middle, 2 right
void otext(float x,float y,const char*s,float k,int al,const uint8_t*c);            // big text with a dark outline
void textf(float x,float y,int big,float k,int al,const char*f,...); int wrap(float x,float y,const char*s,float w,float k,int al);
void grad(float x0,float y0,float x1,float y1,const uint8_t*a,const uint8_t*b); void picture(int t,float x,float y,float w,float h,float u0,float v0,float u1,float v1,int flags);
void button(float x,float y,float w,float h,bool on,const char*s,const char*r); void flush2(void); void gauge(float x,float y,float w,float h,float k,int r,int g,int b);
// ---- 3D
extern M4 view; extern V3 eye; extern float fov,T; extern const uint8_t WHT[3];
void setcam(V3 e,float yaw,float pitch,float f); void look(V3 e,V3 at,float f);
typedef struct { V3 e,a; float f; bool set; } Cam; void cam_to(Cam*c,V3 e,V3 a,float f,float rate,float dt); void cam_use(const Cam*c); void cam_face(Cam*c,V3 p,float yaw,float side,float back,float dt); // looks a PAL in the face
bool visible(V3 p,float r); bool project(V3 p,float*x,float*y);                       // screen position; false behind the camera
void part(int id,const M4*m,const uint8_t*c,float k,int tx,float du,float dv,int fl); void ballm(V3 p,float r,const uint8_t*c,bool low);
void skybox(const uint8_t c[4][3]); void blob(V3 p,float r,int a); void blobs_draw(void);  // round shadows, drawn together
void billboard(V3 p,float s,const uint8_t*c,int a); void ribbon(V3 a,V3 b,float w,const uint8_t*c,int al); void bills_draw(bool glow); void poly3(const V3*p,int n,const uint8_t*c,int a); void polys_draw(int flags);
void spawn(V3 p,V3 v,float life,float size,const uint8_t*c,int kind); void parts_draw(void); void parts_step(float dt); void parts_clear(void); void confetti(V3 p,int n); void burst(V3 p,int n,float v,const uint8_t*c); void shock(V3 p,float size,const uint8_t*c,bool flat); void jolt(float k); void hold_on(float s); void slowly(float s); void fireworks(V3 p,float w); extern int face_cam; /* a ring of force, a shaking camera, a short stop at the hit, slow motion (all only to look at) */  // kind 0 falls, 1 smoke, 2 floats
enum { SC_TENNIS,SC_BASEBALL,SC_BOWLING,SC_BOXING,SC_BASKET,SC_CLUB,SC_N }; void scene(int id); extern float crowd_x; // crowd_x: how wild the crowd is, 0..1
  // baked places
extern const uint8_t SKYDAY[4][3],SKYEVE[4][3];
// ---- PALs
enum { O_TENNIS,O_BASEBALL,O_BOWLING,O_GOLF,O_BOXING,O_BASKET,O_CLUB,O_N };
typedef struct { uint8_t style,c1,c2,shorts,shoes,hat; } Outfit;        // style: 0 the sport's first uniform, 1 its second, 2 plain, 3.. casual ones; hat: 0 off, 1 the uniform's
#define NTOP 52
#define NMOUTH 22 // 16 to 20 are lips, 21 crooked teeth
#define NEYES 9 // 4: one blind eye with a scar
#define NBEARD 10
#define NLIP 12
#define NBEAD 17 // the colors of the clothes, then all of them mixed
extern const uint8_t LIPC[NLIP][3];
#define NENT 16
#define NPLAIN 7
#define NSUIT 18
#define FROBE (NPLAIN+NSUIT) // fancy robe, coat suit (FROBE+1), suit and tie (FROBE+2), white shirt with a silly tie (FROBE+3): everyone has them, for every sport
#define NSTYLE (FROBE+4) // the suits come from the prize machine
#define LID(l) ((l)->name[NM_FLAGS]>>4&7) // eyelids: 0 open, 1 light, 2 half, 3 sleepy, 4 stern, 5 sad
#define NM_FLAGS 11 // last byte of a PAL's name: how it blinks: 0 a flat line, 1 never, 2 squeezed > <
typedef struct { uint8_t skin,eyes,iris,brow,browh,nose,nsize,ny,nx,mouth,msize,my,mx,top,topcol,beard,beardcol,lines,glass,glasscol,mask,maskcol,height,build; char name[12]; Outfit out[O_N]; uint8_t hair,haircol,beads,lipcol; } Look; // top: a hat (HATID), hair: an index of HAIRID
#define NHAIR 26
#define NHAT 41
extern const uint8_t HAIRID[NHAIR],HATID[NHAT]; void norm_look(Look*l); int hat_index(int top); int suit_hat(int style); void suit_color(Look*l,int outfit);
enum { IT_NONE,IT_RACKET,IT_BAT,IT_CLUB,IT_IRON,IT_PUTTER,IT_BOWL,IT_BBALL,IT_GLOVES,IT_MITT,IT_PADDLE,IT_CUE,IT_DART,IT_PBALL,IT_CARDS,IT_MALLET };
typedef struct { V3 pos; float yaw,walk,speed,crouch,lean,side,twist,hyaw,hpitch,air,scale; V3 hr,hl; int item; float ix,iy,iz; int outfit; bool nohands,bowtie,twohand,blink,asleep; int face; const uint8_t*ic; float squash; int eyes,mouth,brow; bool talk; int wear,bruise; float pitch; float kr,kl; bool fist; float gape; uint8_t ghost; } Pose; // ghost: only the hands and what they hold (the camera stands where the PAL does)
// // gape: a singing mouth, .05 nearly shut to 1 wide open
// // kr, kl: right and left leg, 1 knee pulled up, -1 trailing behind; fist: the metal one on the right hand; wear: 1 referee's things, 2 blazer, 3 film crew
  // face: 0 own, 1 happy, 2 sad, 3 dizzy
Pose pose0(V3 pos,float yaw,int outfit); void pal(const Look*l,const Pose*p); void pal_head(const Look*l,M4 H,float dist,int face); V3 pal_hand(const Pose*p,const Look*l,bool left,V3 off); M4 pal_item(const Pose*p,const Look*l);
#define NPOSE 18
void pose_apply(Pose*p,const int8_t*v); extern const char*EYEN[8],*MOUTHN[24];              // hands (6), head (2), lean, side, twist, crouch, jump, eyes, mouth, brow, item, talk
void pose_cheer(Pose*p,float t); void pose_sad(Pose*p,float t); void pose_run(Pose*p,float dt,float speed);
float height_off(const Look*l);
int hat_color(int top); void random_look(Look*l); void random_outfits(Look*l); void default_outfits(Look*l); int style_of(const Look*l,int sport); extern const char*STYLEN[17+NSUIT+4]; extern const uint8_t CLOTH[16][3],SKINC[10][3],HAIRC[12][3];
#define NCOL 16



int cell_of(int sport,int style);                                                // which drawing of the uniform sheet, -1 plain
// ---- the cast: everybody who is not the player
typedef struct { Look l; int skill; char line[8][72]; int nline; uint8_t sports,kind; bool mine,posed; int8_t pose[NPOSE]; } Npc;   // sports: bit per sport, bit 6 the club house
#define MAXNPC 120
enum{K_PHIL=8,K_HAZ,K_ITAL,K_HUG,K_GOLD,K_SKEL,K_ASTRO,K_HERO,K_BANANA,K_DISCO,K_KNIGHT,K_HOTDOG,K_CF,K_L2E,K_VIKING,K_COWBOY,K_PIRATE,K_WIZARD,K_NINJA,K_CHEF,K_DETECT,K_JESTER,K_SURFER,K_ANGEL,K_FARMER,K_FISHER,K_LORD,K_NERD,K_KERNEL,K_THREE,K_CONQ,K_MRX,K_GRAPE,K_DROOL,NKIND}; // 0 to 5: the tempers of ordinary PALs (cast.c)
extern const char*const KINDN[NKIND]; void special_cast(void); int kind_of(int n); bool boss(int n); int special_pick(int sport,int slot,const int*no,int nn); void beat(int n); const uint8_t*npc_gear(int n);
#define NPC_NET MAXNPC // the friend's PAL
extern Npc npc[MAXNPC+1]; extern int nnpc; void cast_init(void); int npc_pick(int sport,int skill,const int*not_,int nn); void npc_scan(void);
bool pal_encode(const Look*l,char*out,int n); bool pal_decode(const char*s,Look*l);
// arriving (enter.c)
extern const char*const ENTN[NENT]; void lamp_light(bool on,V3 p,float s); int entrance_of(int n); void bubble_off(int w); bool bubble_on(void); void crossed(Pose*q,float t,float lift); bool enter_begin(int sport); bool enter_update(const Pad*p,float dt); void enter_top(int sport); void enter_demo(int e,const Look*l,float t); void rnd_seed(uint32_t s);
// ---- saved things
#define NPALS 6
#define NSAY 7
enum{SAY_ARRIVE,SAY_START,SAY_GOOD,SAY_BAD,SAY_WIN,SAY_LOSE,SAY_GREET}; // what your own PAL says (mine.c)
const char*me_line(int k); void me_say(int k,float delay); void me_hear(const char*mood); void me_step(float dt); void me_draw(float y); void me_quiet(void); void me_bubble(const char*s,float x,float y,float wmax,int mood); void say_open(void); bool say_update(const Pad*p,float dt); void say_top(void); void say_bottom(void);
int dlg_count(const char*key); const char*dlg_line(const char*key,int i); const char*dlg_fill(const char*r); void sky2(void);
enum { C_TOKENS,C_PULLS,C_TALKS,C_WINROW,C_REPLAYS,C_SONGS,C_KO,C_HR,C_STRIKE,C_ACE,C_THREE,C_POT,C_STREAK,C_NET,C_NETW,C_PHIL,C_SPEC,C_KINDS,C_HAZ,C_ITAL,C_HUG,C_SOLD,C_BOSS,C_STAKE,C_N=24 }; // counters
// lines: 0 the PALs talk, 1 now and then, 2 only when you talk to them
extern int bub_force; bool hush(void);
typedef struct { int magic; Look pals[NPALS]; int npals,cur,music,bot3,gyro,vol,sfx,replays; uint8_t medal[16]; int wins[16],plays[16],best[16]; int skill,len[16],chips,champ,tokens; uint8_t own[32],skin[16],seen; int cnt[C_N]; uint32_t ach[2]; uint32_t uid,pts[16]; int share; uint8_t enter,say[7],gset[5],lines,ball,knows,hush,fill,noamb,novoice,spare[12]; char mine[7][72]; uint16_t level[16]; } Save; extern Save S; // level: how good you are at each game, 1000 is a pro
 void save_now(void);
extern Look*ME;
// ---- the match that is on
// ---- officials, the film crew and the replays (crew.c)
void crew_draw(int sc,int skip); void umpire_draw(V3 look_at,bool talk); void crew_things(int sc);
void rec_frame(V3 ball,V3 star,int sc); void rec_stop(void); extern bool rec_on; void rec_pal(const Look*l,const Pose*p); void rec_part(int id,const M4*m,const uint8_t*c,float k,int tx,float du,float dv,int fl);
void replay_ask(bool big); void replay_reset(void); bool replay_due(float dt); bool replay_step(const Pad*p,float dt); void replay_top(void);
typedef struct { int skill,len,mode; int rival[4]; float edge,fast; } Match; extern int force_rival; void rival_level(int n); int phil_pick(int sport,const int*no,int nn); extern Match M;            // skill 0..2; mode: sport's own (0 against the 3DS)
void finish(int result,const char*line);                                            // 1 won, 0 lost, 2 draw, 3 just a score
void say(const char*s,float t); void sayc(const char*s,float t,int r,int g,int b); void sayf(float t,const char*f,...); extern float say_t,bub_top;
void snd(int s,float vol,float pitch); void snd3(int s,V3 p,float vol,float pitch); void tone(void);
typedef struct { const char*name,*tag; int outfit; const char*lens; int lenv[3]; const char*help[7]; const char*modes; void(*start)(void),(*update)(const Pad*,float),(*top)(void),(*score)(void),(*map)(void); void(*bot)(Pad*); void(*touch)(const Pad*); } Sport;
extern const Sport TENNIS,BASEBALL,BOWLING,GOLF,BOXING,BASKET,HOLDEM,POOL,DARTS,BEERPONG,PINGPONG,AIRHOCKEY,CHESS; extern const Sport*const SPORTS[13];
// ---- a match between two people (net.c): both consoles run the same match from the same buttons. Player 0 is the host, player 1 the friend
extern bool NET; extern int SIDE,TSIDE; extern Pad PADS[2]; // SIDE: whose console this is, TSIDE: whose touch is being handled
uint32_t rnd_get(void); void rnd_put(uint32_t s); int crnd(int n); // crnd: chance that only this console sees
extern bool demo;                                                                   // the match plays by itself (tests and the title screen)
// the panel under the three tabs of the touch screen: y 28 to 240
#define PY 28
extern bool on_bottom;
void panel_title(const char*s);
// ---- maker and wardrobe
void maker_open(int pal,bool wardrobe); bool maker_update(const Pad*p,float dt); void maker_top(void); void maker_bottom(void);
// ---- the club house, tokens and prizes (hub.c). 0..11 hats, 12..19 suits (each with its own hat and a skin for all equipment), then 8 skins for each of 13 games
#define HATM(k) ((k)>22?M_HAT23+((k)-23)*2:(k)==22?M_HAT22:(k)<12?M_HAT0+(k)*2+((k)>0):M_HAT12+((k)-12)*2) // model of a goofy hat; its own colored part is the next one
#define NSKIN 9
#define NSKINS (NSKIN+NSUIT)
#define PSK (13+NSUIT)              // the prizes: 12 hats, the suits, the alien, the skins, the hen, 8 more hats, a special piece for 11 games, the crowbar
#define P_HEN (PSK+13*(NSKIN-1))
#define P_HAT2 (P_HEN+1)
#define P_GEAR (P_HAT2+8)
#define P_CROW (P_GEAR+11)
#define P_ENT (P_CROW+1)              // the ways to arrive: 1 to 14
#define NPRIZE (P_ENT+NENT-1)
#define P_CONQ (NPRIZE-1)              // the Conqueror's descent: only for beating him
#define FIST_ 128 // in the byte at NM_FLAGS: wears the metal fist (only the Conqueror)
bool fisted(int w); // player w boxes with the gauntlet won from him
bool eye_locked(int e); void conquer(Pose*q,float t);
#define PHAT(i) ((i)<12||(i)==PSK-1||((i)>=P_HEN&&(i)<P_GEAR))
#define SK_SPEC NSKINS             // after the colors: the game's special piece, and the crowbar
#define SK_CROW (NSKINS+1)
#define NSKALL (NSKINS+2)
int hat_of_prize(int i); const char*skin_name(int game,int k); bool gear(int w,int game,const M4*m); void gear_draw(int game,int kind,const M4*m); void hat_show(int top,const M4*m); void prize_show(int prize,V3 at,float s); const char*prize_name(int i,char*o); void give(int i); int gear_prize(int game);
#define PULL 5
enum { HUB_GACHA=1,HUB_MIRROR,HUB_MEDIA,HUB_TROPHY,HUB_BOARD,HUB_SING,HUB_MENU,HUB_MRX,HUB_GAME=100 };
extern const char*SKINN[NSKINS],*EQN[13]; const uint8_t*eqc(int game,const uint8_t*def); extern const uint8_t*pskin[2]; const uint8_t*eqp(int w,int game,const uint8_t*def); // equipment skins by player: 0 is ME, 1 the opponent
 const uint8_t*skin_col(int k); bool owned(int prize); bool has_skin(int game,int k); bool hat_locked(int top),style_locked(int style); int owned_count(int*h,int*s,int*k); void token(int n); void tokens_begin(void); void token_icon(float x,float y,float r); void token_toast(float dt);
int hub_update(const Pad*p,float dt); void hub_top(void),hub_map(void),hub_reset(void),hub_goto(int spot); bool hub_there(int spot); int hub_spots(void); int walker(int i); bool crowd_at(int i,V3*p,int*n); extern int intro_page; bool intro_update(const Pad*p); void intro_draw(void);
#define NACH 57
bool ach_got(int i); void ach_tick(float dt); void ach_toast(void); void ach_icon(int i,float x,float y,float s,bool got); void ach_top(void),ach_bottom(void),board_top(void),board_bottom(void); void gacha_open(void); void mrx_open(void),mrx_top(void),mrx_bottom(void),mrx_draw(void); bool mrx_update(const Pad*p,float dt); int mrx_n(void); bool gacha_update(const Pad*p,float dt); void gacha_top(void),gacha_bottom(void); void sing(bool on); bool is_singing(void); void singer_draw(void); void gfx_glass(int id,const M4*m); void chess_table(void); void sicon(int i,float x,float y,float k); void club_crowd(int busy); void tv_screen(void);
// ---- media
void media_init(void); void media_exit(void); void media_tick(float dt); void media_panel(void); void media_touch(const Pad*p); bool media_playing(void); bool media_picture(int*texid,float*u,float*v,float*aspect); void media_toggle(void); void media_tv(bool on,bool away); void media_next(int d); const char*media_title(void); void media_keys(const Pad*p); float media_level(int i); extern bool media_full,media_big; bool media_wide(void); void media_big_draw(void); bool media_hush(void); extern int talker; void wah(const char*s,int who,const V3*at); float media_loud(void); // full: the picture fills the top screen, big: the bottom one; loud: 0 to 1, how loud the voice part is right now
static inline bool in_box(const Pad*p,float x,float y,float w,float h){return p->tx>=x&&p->tx<x+w&&p->ty>=y&&p->ty<y+h;}
static inline bool hit(const Pad*p,float x,float y,float w,float h){return p->touchDown&&in_box(p,x,y,w,h);}
static inline int wrapi(int v,int n){return ((v%n)+n)%n;}
// ---- helpers for the games (play.c)
static inline bool human(int i){return NET||(i==0&&!demo);} static inline int lp(void){return NET?SIDE:0;} static inline const Pad*pad_of(int i,const Pad*p){return NET?&PADS[i]:p;}
static inline Look*rlook(int i){return &npc[M.rival[i]].l;}static inline const char*rname(int i){return npc[M.rival[i]].l.name;}
const char*talk_of(int n);                                                       // something that PAL says: its own lines come first
void dlg_init(void); const char*dlg(const char*key); bool chat_as(int slot,int n,V3 at,const char*key,float t); bool mute(int n); bool pair_line(int a,int b,char*say_,char*ans,int len); const char*voice(int n,const char*key),*own_line(int n,const char*key); bool chat(int slot,V3 at,const char*key,float t); void call_(const char*key,float t,int r,int g,int b); extern int dlg_n; extern const char*dlg_name;   // dialogue.txt: a random line of a section
void bubble(int who,V3 at,const char*s,float t); void bubbles_draw(void); void bubbles_step(float dt);   // speech over a PAL's head (2D pass)
int wraprows(const char*s,float w); void hint(const char*s);                                                           // button help at the bottom of the top screen
void names2(const char*a,const char*b,const char*sa,const char*sb,int turn);        // small score plates on the top screen
void bigscore(const char*a,const char*b,int sa,int sb,const char*sub);              // Scores tab
// score plates and pictures over the match (hud.c). x of things with al: 0 left, 1 middle, 2 right
extern int head_bruise; extern int hud_mood[2],hud_bruise[2]; void para(float x,float y,float w,float h,float s,const uint8_t*c,int a); void led(float x,float y,float h,const char*s,const uint8_t*c,int al); void hud_head(const Look*l,float x,float y,float r,float turn,int mood); int app_state(void); void nface(const Look*l,int team,float x,float y,float r); // a small face beside a name
float ntext(const Look*l,int team,float x,float y,const char*s,float k,int al,float wmax); const Look*named(const char*s,int*team); extern uint8_t col[4]; void ball_mark(V3 p,float r); void ball_shadow(float x,float y,float z,float up,float r,float(*ground)(float,float)); int walker(int i); bool boxing_rest(void); int dlg_count(const char*key); const char*dlg_line(const char*key,int k),*dlg_fill(const char*r); // S.ball: 0 off, 1 a ring, 2 a ring and an arrow. S.knows: 1 the Conqueror, 2 Threeman can be chosen
 void portrait(const Look*l,int team,float x,float y,float r,int mood); void hang(float w,float h);
void bell2(float x,float y,float s,float ring); void star2(float x,float y,float r,const uint8_t*c,int a); void pow2(float x,float y,float r,const char*s,const uint8_t*c,float k); void edges(const uint8_t*c,float k); void flashes(float hx,float hz,float depth,float y0,float y1,float rate); void tag(float x,float y,const char*s,int al,const uint8_t*c); void say_draw(const char*s,float t,float age,const uint8_t*c);
void meter2(float x,float y,float w,float h,float k,float lo,float hi);              // power bar with a good zone
void pdot(float x,float y,float r,const uint8_t*c,const char*s);
extern const uint8_t REDC[3],BLUC[3],YELC[3],GRNC[3],DARK[3];
