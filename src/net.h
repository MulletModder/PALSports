// Two people, two consoles. Both run the same match in step: only the buttons travel. See net.c.
#pragma once
#include "core.h"
enum { NET_OFF, NET_HOST, NET_GUEST, NET_BOARD };
enum { NS_IDLE, NS_START, NS_WAIT, NS_LOBBY, NS_GAME, NS_FAIL };   // NS_WAIT: a guest looking for the host
typedef struct { uint8_t sport,len,mode; } NetSetup; extern NetSetup net_setup;
extern int net_mode,net_state; extern char net_code[8],net_msg[96]; extern Look net_look[2]; extern uint8_t net_skin[2][16]; // 0 the host, 1 the guest
extern uint32_t net_seed; extern int net_mid,net_delay; extern bool net_friend,net_pub; extern float net_stall; // net_mid: number of the match that is on; net_stall: seconds without the friend's buttons
void net_host(void); void net_join(const char*code); void net_close(const char*why); void net_poll(float dt); bool net_diag(int i,char*o,int n); int net_meeting(void);
void net_go(void); void net_lobby(void);                                    // host: start a match, back to the room
void net_ready(void); bool net_tick(const Pad*p); void net_hash(uint32_t h);  // net_tick: gives the buttons of the next step in PADS, false: they aren't here yet
#define NBOARD 200
typedef struct { uint32_t id; Look l; uint16_t pts[13],win[13]; uint32_t play; bool mine; } Entry; extern Entry board[NBOARD]; extern int nboard;
void board_open(void); void board_share(bool on);
bool plat_net(bool on); uint32_t plat_ip(void); void plat_random(uint8_t*b,int n); const char*plat_netfile(void);
