// A friend on another 3DS, and the results board, without a server of our own and without ever showing anybody's internet address.
//  * Over the internet every packet goes through a public MQTT broker, under a topic made from the room code and
//    encrypted with a key made from the room code. Each console only ever talks to the broker, and addresses are never sent.
//  * On the same Wi-Fi the guest calls out to the home network, and the consoles talk directly without the internet.
//  * In a match both consoles run the same game step by step (60 a second) from the same buttons. Buttons take effect a few steps
//    later, so that they arrive in time; when they don't, the match waits.
//  * The board: every player who wants to be on it leaves one message at the brokers, which keep it for others to read.
// An address with port 0 is a player behind the broker: the "ip" is that player's random number for this session.
#include "net.h"
#include <unistd.h>
#include <fcntl.h>
#include <errno.h>
#include <netdb.h>
#include <poll.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <arpa/inet.h>
#ifdef NETSIM
#define PORT (getenv("NET_PORT")?atoi(getenv("NET_PORT")):24890) // tests run side by side
#else
#define PORT 24890
#endif
#define VERSION 6 // both consoles need the same cast and rules
#define BOARDV 2 // the results board has not changed since v0.2
int net_mode,net_state;char net_code[8],net_msg[96];NetSetup net_setup;Look net_look[2];uint8_t net_skin[2][16];uint32_t net_seed;int net_mid,net_delay=5;bool net_friend;float net_stall;Entry board[NBOARD];int nboard;
typedef struct sockaddr_in Addr;
static float now,stateT;static int us=-1;static uint8_t K[32],ntag[4];static uint32_t myid;static void fail(const char*why);
// ---------------------------------------------------------------- SHA-256, used for the topic, the key and the cipher stream
static const uint32_t SK[64]={0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
#define ROR(x,n) ((x)>>(n)|(x)<<(32-(n)))
void net_sha(const uint8_t*m,int n,uint8_t o[32]){uint32_t h[8]={0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19};int tot=(n+9+63)/64;
  for(int b=0;b<tot;b++){uint8_t k[64];for(int i=0;i<64;i++){int p=b*64+i;k[i]=p<n?m[p]:p==n?0x80:0;}if(b==tot-1)for(int i=0;i<4;i++)k[63-i]=(uint32_t)(n*8)>>(8*i);
    uint32_t w[64],a[8];for(int i=0;i<16;i++)w[i]=(uint32_t)k[i*4]<<24|k[i*4+1]<<16|k[i*4+2]<<8|k[i*4+3];for(int i=16;i<64;i++)w[i]=w[i-16]+(ROR(w[i-15],7)^ROR(w[i-15],18)^w[i-15]>>3)+w[i-7]+(ROR(w[i-2],17)^ROR(w[i-2],19)^w[i-2]>>10);
    memcpy(a,h,32);for(int i=0;i<64;i++){uint32_t t=a[7]+(ROR(a[4],6)^ROR(a[4],11)^ROR(a[4],25))+((a[4]&a[5])^(~a[4]&a[6]))+SK[i]+w[i],u=(ROR(a[0],2)^ROR(a[0],13)^ROR(a[0],22))+((a[0]&a[1])^(a[0]&a[2])^(a[1]&a[2]));for(int j=7;j;j--)a[j]=a[j-1];a[4]+=t;a[0]=t+u;}
    for(int i=0;i<8;i++)h[i]+=a[i];}
  for(int i=0;i<32;i++)o[i]=h[i/4]>>(24-8*(i%4));}
static void derive(const char*what,uint8_t o[32]){uint8_t b[64];memcpy(b,K,32);int n=strlen(what);memcpy(b+32,what,n);net_sha(b,32+n,o);}
#define SEALMAX 1420
static int seal(const uint8_t*m,int n,uint8_t*o){static uint8_t b[SEALMAX+64];uint8_t s[32];plat_random(o,8);memcpy(b,K,32);memcpy(b+32,o,8);for(int i=0;i<n;i++){if(i%32==0){b[40]='s';b[41]=i/32;net_sha(b,42,s);}o[16+i]=m[i]^s[i%32];}b[40]='m';memcpy(b+41,o+16,n);net_sha(b,41+n,s);memcpy(o+8,s,8);return n+16;}
static int unseal(const uint8_t*m,int n,uint8_t*o){static uint8_t b[SEALMAX+64];uint8_t s[32];n-=16;if(n<=0||n>SEALMAX)return 0;memcpy(b,K,32);memcpy(b+32,m,8);b[40]='m';memcpy(b+41,m+16,n);net_sha(b,41+n,s);if(memcmp(s,m+8,8))return 0;for(int i=0;i<n;i++){if(i%32==0){b[40]='s';b[41]=i/32;net_sha(b,42,s);}o[i]=m[16+i]^s[i%32];}return n;}
// ---------------------------------------------------------------- packets
typedef struct{uint8_t b[1400];int n,r;bool bad;}Buf;
static void w8(Buf*b,int v){if(b->n<1400)b->b[b->n++]=v;}static void w16(Buf*b,int v){w8(b,v);w8(b,v>>8);}static void w32(Buf*b,uint32_t v){w16(b,v);w16(b,v>>16);}static void wf(Buf*b,float f){uint32_t v;memcpy(&v,&f,4);w32(b,v);}static void wn(Buf*b,const void*p,int n){for(int i=0;i<n;i++)w8(b,((const uint8_t*)p)[i]);}
static int r8(Buf*b){if(b->r>=b->n){b->bad=true;return 0;}return b->b[b->r++];}static int r16(Buf*b){int a=r8(b);return (int16_t)(a|r8(b)<<8);}static uint32_t r32(Buf*b){uint32_t a=(uint16_t)r16(b);return a|(uint32_t)(uint16_t)r16(b)<<16;}static float rf(Buf*b){uint32_t v=r32(b);float f;memcpy(&f,&v,4);return isfinite(f)?f:(b->bad=true,0);}static void rn(Buf*b,void*p,int n){for(int i=0;i<n;i++)((uint8_t*)p)[i]=r8(b);}
static void relay(const Buf*b,const Addr*a);static bool far_(const Addr*a){return !a->sin_port;}
static Buf pk(int type){Buf b;b.n=b.r=0;b.bad=false;wn(&b,ntag,4);w8(&b,type);return b;}
#ifdef NETSIM // PC tests: a late and lossy line. NET_DELAY in ms, NET_LOSS in percent
typedef struct{Buf b;Addr a;float t;bool on;}Late;static Late late[4000];
static void rawsend(const Buf*b,const Addr*a){if(far_(a))relay(b,a);else sendto(us,b->b,b->n,0,(const struct sockaddr*)a,sizeof*a);}
static void out(const Buf*b,const Addr*a){static int d=-1,l;if(d<0){d=getenv("NET_DELAY")?atoi(getenv("NET_DELAY")):0;l=getenv("NET_LOSS")?atoi(getenv("NET_LOSS")):0;}if(rand()%100<l)return;if(!d){rawsend(b,a);return;}for(int i=0;i<4000;i++)if(!late[i].on){late[i]=(Late){*b,*a,now+d*.001f*(.8f+.4f*(rand()%100)*.01f),true};return;}}
static void simpump(void){for(int i=0;i<4000;i++)if(late[i].on&&late[i].t<=now){late[i].on=false;rawsend(&late[i].b,&late[i].a);}}
#else
static void out(const Buf*b,const Addr*a){if(far_(a))relay(b,a);else sendto(us,b->b,b->n,0,(const struct sockaddr*)a,sizeof*a);}
#endif
static bool same(const Addr*a,const Addr*b){return a->sin_addr.s_addr==b->sin_addr.s_addr&&a->sin_port==b->sin_port;}
static Addr mkaddr(uint32_t ip,int port){Addr a;memset(&a,0,sizeof a);a.sin_family=AF_INET;a.sin_addr.s_addr=ip;a.sin_port=port;return a;}
static void nonblock(int s){fcntl(s,F_SETFL,fcntl(s,F_GETFL,0)|O_NONBLOCK);}
// ---------------------------------------------------------------- the brokers
typedef struct{char host[64];int port;uint32_t ip;int s,st,err,step,fl,zero;float t,ping,again;uint8_t rx[8192],tx[6000];int n,nt;}Broker;   // st: 0 no address yet, 1 connecting, 2 greeted, 3 ready, -1 waiting to retry
#define NB 3
static Broker br[NB];static int resolving;static uint32_t lanip;static int lanport;
static void servers(void){static const char*B[NB]={"broker.emqx.io","test.mosquitto.org","broker.hivemq.com"};for(int i=0;i<NB;i++){memset(&br[i],0,sizeof br[i]);br[i].s=-1;strcpy(br[i].host,B[i]);br[i].port=1883;}
  FILE*f=plat_netfile()?fopen(plat_netfile(),"r"):0;if(f){char l[128],k[16],h[64];int p,nb=0;while(fgets(l,128,f))if(sscanf(l,"%15s %63s %d",k,h,&p)==3&&!strcmp(k,"broker")&&nb<NB){if(!nb)for(int i=1;i<NB;i++)br[i].host[0]=0;strcpy(br[nb].host,h);br[nb++].port=p;}fclose(f);}}
static uint32_t lookup(const char*h){struct in_addr a;if(inet_aton(h,&a))return a.s_addr;struct addrinfo hi,*r=0;memset(&hi,0,sizeof hi);hi.ai_family=AF_INET;hi.ai_socktype=SOCK_STREAM;uint32_t ip=0;if(!getaddrinfo(h,0,&hi,&r)&&r){ip=((Addr*)r->ai_addr)->sin_addr.s_addr;freeaddrinfo(r);}if(!ip){struct hostent*e=gethostbyname(h);if(e&&e->h_addr_list&&e->h_addr_list[0])memcpy(&ip,e->h_addr_list[0],4);}return ip;}
// the host listens on .../h, every guest on a topic with its own number
static int topic(char*o,uint32_t who){uint8_t h[32];derive("topic",h);strcpy(o,"palsportroom/1/");for(int i=0;i<10;i++)sprintf(o+15+i*2,"%02x",h[i]);if(who)sprintf(o+35,"/%08x",(unsigned)who);else strcpy(o+35,"/h");return strlen(o);}
static int btopic(char*o,uint32_t id){if(id)return sprintf(o,"palsportboard/1/%08x",(unsigned)id);return sprintf(o,"palsportboard/1/+");}static void boardpub(Broker*b);
static void bdrop(Broker*b){if(!b->err)b->err=-1;b->step=b->st;if(b->s>=0)close(b->s);b->s=-1;b->st=b->ip?-1:0;b->t=now;b->n=b->nt=0;}
static void bflush(Broker*b){if(b->s<0||!b->nt)return;int k=send(b->s,b->tx,b->nt,0);if(k<0){int e=errno;if(e!=EAGAIN&&e!=EWOULDBLOCK){b->err=e;bdrop(b);}return;}memmove(b->tx,b->tx+k,b->nt-k);b->nt-=k;}
static void bsend(Broker*b,const uint8_t*p,int n){if(b->s<0||b->nt+n>(int)sizeof b->tx)return;memcpy(b->tx+b->nt,p,n);b->nt+=n;bflush(b);}
// one packet to a player behind the broker. When the line is jammed the packet is dropped, like UDP would: newer ones follow
static void relay(const Buf*p,const Addr*a){static uint8_t o[SEALMAX+100],in[SEALMAX];char t[48];int tl=topic(t,net_mode==NET_HOST?a->sin_addr.s_addr:0);if(p->n+4>SEALMAX)return;memcpy(in,&myid,4);memcpy(in+4,p->b,p->n);int n=p->n+4+16,rl=2+tl+n,k=0;o[k++]=0x30;if(rl>127){o[k++]=(rl&127)|128;o[k++]=rl>>7;}else o[k++]=rl;o[k++]=0;o[k++]=tl;memcpy(o+k,t,tl);k+=tl;seal(in,p->n+4,o+k);k+=n;
  int only=a->sin_zero[0];for(int i=0;i<NB;i++)if(br[i].st==3&&(!only||only==i+1)&&br[i].nt<2500)bsend(&br[i],o,k);}
static void arrive(const uint8_t*m,int n,int via);static int ltopic(char*o){return sprintf(o,"palsportlobby/1/%08x",(unsigned)myid);}
static void brun(Broker*b){
  if(!b->ip)return;if(b->st<=0){if(b->st<0&&now-b->t<4)return;b->s=socket(AF_INET,SOCK_STREAM,0);if(b->s<0){b->err=errno;b->step=0;b->st=-1;b->t=now;return;}nonblock(b->s);int one=1;setsockopt(b->s,IPPROTO_TCP,TCP_NODELAY,&one,sizeof one);Addr a=mkaddr(b->ip,htons(b->port));int r=connect(b->s,(struct sockaddr*)&a,sizeof a);if(r<0&&errno!=EINPROGRESS&&errno!=EWOULDBLOCK&&errno!=EALREADY){b->err=errno;bdrop(b);return;}b->st=1;b->err=0;b->t=b->again=now;b->n=0;return;}
  if(b->st==1){ // the 3DS's poll() can report a hang-up while it is still connecting, so only the greeting itself decides
    if(now-b->again<.1f)return;b->again=now;struct pollfd p={b->s,POLLOUT,0};poll(&p,1,0);b->fl=p.revents;{
      uint8_t o[96]={0x10,0,0,4,'M','Q','T','T',4,2,0,60,0,0};uint8_t r[8];plat_random(r,8);int k=14;o[k++]='p';o[k++]='s';for(int i=0;i<8;i++){static const char*X="0123456789abcdef";o[k++]=X[r[i]>>4];o[k++]=X[r[i]&15];}o[13]=k-14;if(net_mode==NET_HOST){char t[48];int tl=ltopic(t);o[9]=0x26;o[k++]=0;o[k++]=tl;memcpy(o+k,t,tl);k+=tl;o[k++]=0;o[k++]=0;} /* the broker itself takes a public room off the list when the line to its host breaks */ o[1]=k-2;b->nt=0;errno=0;int w=send(b->s,o,k,0),e=errno;if(w==k){b->st=2;b->t=now;b->zero=0;return;}
      if(w<0&&(e==ENOTCONN||e==EAGAIN||e==EWOULDBLOCK||e==EINPROGRESS||e==EALREADY)&&now-b->t<8)return;
      int q=0;socklen_t l=sizeof q;if(!getsockopt(b->s,SOL_SOCKET,SO_ERROR,&q,&l)&&q)e=q;b->err=e?e:-1;bdrop(b);}return;}
  if(b->st==2&&now-b->t>8){b->err=-2;bdrop(b);return;}
  if(b->st==3&&now-b->ping>25){static const uint8_t p[2]={0xC0,0};b->ping=now;bsend(b,p,2);if(b->s<0)return;}
  bflush(b);if(b->s<0)return;int r=recv(b->s,b->rx+b->n,b->n>4096?sizeof b->rx-b->n:4000,0); /* small reads: the 3DS handles 8 KB and more in another way */ int e=errno;if(r<0&&e!=EAGAIN&&e!=EWOULDBLOCK){b->err=e;bdrop(b);return;}if(r)b->zero=0;else if(++b->zero>30){b->err=-3;bdrop(b);return;} /* one empty answer may be a hiccup, thirty in a row mean closed */ if(r>0)b->n+=r;
  while(b->n>=2){int l=b->rx[1]&127,h=2;if(b->rx[1]&128){if(b->n<3)break;l|=(b->rx[2]&127)<<7;h=3;if(b->rx[2]&128){bdrop(b);return;}}if(h+l>(int)sizeof b->rx){bdrop(b);return;}if(b->n<h+l)break;uint8_t*p=b->rx+h;int ty=b->rx[0]>>4;
    if(ty==2){if(l<2||p[1]){bdrop(b);return;}char t[48];int tl=net_mode==NET_BOARD?btopic(t,0):topic(t,net_mode==NET_HOST?0:myid);uint8_t o[64]={0x82,(uint8_t)(tl+5),0,1,0,(uint8_t)tl};memcpy(o+6,t,tl);o[6+tl]=0;bsend(b,o,7+tl);if(b->s<0)return;b->ping=now;}
    if(ty==9){b->st=3;b->err=0;if(net_mode==NET_BOARD){boardpub(b);if(b->s<0)return;}}
    if(ty==3&&l>2){int tl=p[0]<<8|p[1];if(2+tl<l)arrive(p+2+tl,l-2-tl,b-br+1);if(us<0)return;if(b->s<0)return;}
    memmove(b->rx,b->rx+h+l,b->n-h-l);b->n-=h+l;}}
// one line for each relay, for the room screen: which step failed and with which error
bool net_diag(int i,char*o,int n){if(i>=NB||!br[i].host[0]||net_state<=NS_START)return false;Broker*b=&br[i];static const char*S[4]={"start","connect","greeting","line"};
  if(!b->ip)snprintf(o,n,"%s: no address found",b->host);else if(b->st==3)snprintf(o,n,"%s: ready",b->host);else if(b->st>=1&&!b->err)snprintf(o,n,"%s: %s...",b->host,b->st==1?"connecting":"greeting");else if(!b->err)snprintf(o,n,"%s: waiting",b->host);
  else if(b->err==-2)snprintf(o,n,"%s: %s, no answer",b->host,S[b->step&3]);else snprintf(o,n,"%s: %s, %s %d/%d",b->host,S[b->step&3],b->err==-3?"closed":"error",b->err,b->fl);return true;}
int net_meeting(void){int n=0;for(int i=0;i<NB;i++)n+=br[i].st==3;return n;}
// ---------------------------------------------------------------- the room
static struct{bool on;uint32_t id;Addr a;float last;}pe;static Addr srv;static bool joined,playing;static float lastRx,sendT,rtt,theirT,theirAt;static uint32_t pseq;static int rmid; // rmid: the match the other side is ready for
typedef struct{uint8_t b[8];}In;static In in_[2][256];static int tick_,mine_,got_,ack_;static uint32_t hs[2][8];static int hn[2]; // mine_: my buttons are known up to this step, got_: the friend's, ack_: mine that arrived there
static const Addr*other(void){return net_mode==NET_HOST?&pe.a:&srv;}
static void clean(Look*l){{char t[128];Look q;if((l->name[11]&15)>8||(l->name[11]>>4)>6)l->name[11]=0;if(pal_encode(l,t,sizeof t)&&pal_decode(t,&q))*l=q;}l->name[10]=0;for(char*c=l->name;*c;c++)if(*c<32||*c>126)*c='?';if(!l->name[0])strcpy(l->name,"Friend");norm_look(l);l->skin%=10;l->iris%=8;l->brow%=8;l->topcol%=16;l->haircol%=12;l->beardcol%=12;l->glasscol%=16;l->maskcol%=16;l->height%=7;l->lipcol%=NLIP;l->beads%=NBEAD;l->hair%=NHAIR;for(int i=0;i<O_N;i++){Outfit*o=&l->out[i];o->style%=NSTYLE;o->c1%=16;o->c2%=16;o->shorts%=16;o->shoes%=16;}}
static void wme(Buf*b){Look l=S.pals[S.cur];wn(b,&l,sizeof l);wn(b,S.skin,13);}static void rthem(Buf*b,int i){Look l;uint8_t s[16]={0};rn(b,&l,sizeof l);rn(b,s,13);if(b->bad)return;clean(&l);for(int k=0;k<13;k++)if(s[k]>=NSKALL)s[k]=0;net_look[i]=l;memcpy(net_skin[i],s,16);}
static void fail(const char*why){net_close(why);net_state=NS_FAIL;}
// ---- public rooms: only when the host switches it on. The code, the game and the PAL's name then lie open at the brokers, and the website (docs/index.html) shows them
bool net_pub;static char lobwas[80];static float lobt;static int lobr;
static void lobsend(const char*m){char t[48];uint8_t o[128];int tl=ltopic(t),n=strlen(m),k=0;o[k++]=0x31;o[k++]=2+tl+n;o[k++]=0;o[k++]=tl;memcpy(o+k,t,tl);k+=tl;memcpy(o+k,m,n);k+=n;for(int i=0;i<NB;i++)if(br[i].st==3)bsend(&br[i],o,k);}
static void lobby(void){char m[80]="";int r=0;for(int i=0;i<NB;i++)r|=(br[i].st==3)<<i;if(net_pub&&net_state==NS_LOBBY&&!pe.on&&!playing)snprintf(m,sizeof m,"1|%d|%s|%d|%d|%d|%.10s",VERSION,net_code,net_setup.sport,net_setup.len,net_setup.mode,net_look[0].name);
  if(!strcmp(m,lobwas)&&(!*m||(r==lobr&&now>=lobt&&now-lobt<20)))return;strcpy(lobwas,m);lobt=now;lobr=r;lobsend(m);}
static void bye(void){Buf b=pk('Q');if(net_mode==NET_HOST?pe.on:joined)for(int k=0;k<3;k++)out(&b,other());
#ifdef NETSIM
  now+=9;simpump();
#endif
}
void net_close(const char*why){if(*lobwas){lobsend("");*lobwas=0;}net_pub=false;if(us>=0){bye();close(us);us=-1;}for(int i=0;i<NB;i++)if(br[i].s>=0){close(br[i].s);br[i].s=-1;}if(net_mode)plat_net(false);net_mode=NET_OFF;net_state=NS_IDLE;playing=joined=net_friend=false;memset(&pe,0,sizeof pe);snprintf(net_msg,sizeof net_msg,"%s",why?why:"");}
static void begin(int mode){net_close(0);net_mode=mode;net_state=NS_START;stateT=now;plat_random((uint8_t*)&myid,4);myid|=1;resolving=-1;pseq=0;net_mid=rmid=0;sendT=0;rtt=.1f;theirT=-1;int i=mode==NET_GUEST;net_look[i]=S.pals[S.cur];clean(&net_look[i]);memset(net_skin,0,sizeof net_skin);memcpy(net_skin[i],S.skin,13);}
static void setcode(void){uint8_t b[40]="palsport room ";memcpy(b+14,net_code,6);net_sha(b,20,K);for(int i=0;i<20000;i++)net_sha(K,32,K);uint8_t h[32];derive("udp",h);memcpy(ntag,h,4);} // slow on purpose, so that codes are hard to guess in bulk
static const char*AB="ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
static bool opensock(void){if(!plat_net(true)){fail("Turn on Wi-Fi on this 3DS first.");return false;}us=socket(AF_INET,SOCK_DGRAM,0);if(us<0){fail("The network didn't start. Try again.");return false;}nonblock(us);
  Addr a=mkaddr(0,htons(PORT));int r=-1;if(net_mode==NET_HOST)r=bind(us,(struct sockaddr*)&a,sizeof a);if(r<0){uint16_t x;plat_random((uint8_t*)&x,2);for(int k=0;k<20&&r<0;k++){a.sin_port=htons(25000+(x+k*37)%20000);r=bind(us,(struct sockaddr*)&a,sizeof a);}}if(r<0){fail("The network didn't start. Try again.");return false;}
  int one=1;setsockopt(us,SOL_SOCKET,SO_BROADCAST,&one,sizeof one);lanport=a.sin_port;lanip=plat_ip();return true;}
void net_host(void){begin(NET_HOST);uint8_t r[6];plat_random(r,6);for(int i=0;i<6;i++)net_code[i]=AB[r[i]&31];net_code[6]=0;}
void net_join(const char*code){begin(NET_GUEST);int n=0;for(;*code&&n<6;code++){char c=*code;if(c>='a'&&c<='z')c-=32;if(c=='O'||c=='0')c='Q';if(c=='I'||c=='1')c='L';if(strchr(AB,c))net_code[n++]=c;}net_code[n]=0;if(n<6)fail("A room code has 6 letters and numbers.");}
// ---- the match
void net_go(void){if(net_mode!=NET_HOST||!pe.on)return;bool f=far_(&pe.a);net_delay=clampf(ceilf((rtt*.62f+(f?.050f:.012f))*60)+2,4,36);net_mid=net_mid%250+1;plat_random((uint8_t*)&net_seed,4);net_seed|=1;playing=true;net_ready();sendT=0;}
void net_lobby(void){if(net_mode==NET_HOST){playing=false;net_state=NS_LOBBY;sendT=0;}}
void net_ready(void){memset(in_,0,sizeof in_);for(int s=0;s<2;s++)for(int i=0;i<256;i++)in_[s][i].b[7]=0;tick_=0;mine_=got_=ack_=net_delay;hn[0]=hn[1]=0;net_stall=0;net_state=NS_GAME;lastRx=now;}
static In pack(const Pad*p){In o;static const uint16_t KB[12]={K_A,K_B,K_X,K_Y,K_L,K_R,K_UP,K_DOWN,K_LEFT,K_RIGHT,K_ZL,K_ZR};uint32_t h=0,d=0;for(int i=0;i<12;i++){if(p->held&KB[i])h|=1<<i;if(p->down&KB[i])d|=1<<i;}int tx=clampf(p->tx,0,319),ty=clampf(p->ty,0,239);o.b[0]=(int8_t)(clampf(p->cx,-1,1)*100);o.b[1]=(int8_t)(clampf(p->cy,-1,1)*100);o.b[2]=h;o.b[3]=(h>>8)|(d&15)<<4;o.b[4]=d>>4;o.b[5]=tx;o.b[6]=ty;o.b[7]=(tx>>8)|(p->tab&3)<<1|p->touch<<3|p->touchDown<<4;return o;}
static void unpack(const In*o,Pad*p){static const uint16_t KB[12]={K_A,K_B,K_X,K_Y,K_L,K_R,K_UP,K_DOWN,K_LEFT,K_RIGHT,K_ZL,K_ZR};memset(p,0,sizeof*p);p->cx=(int8_t)o->b[0]/100.f;p->cy=(int8_t)o->b[1]/100.f;int h=o->b[2]|(o->b[3]&15)<<8,d=o->b[3]>>4|o->b[4]<<4;for(int i=0;i<12;i++){if(h>>i&1)p->held|=KB[i];if(d>>i&1)p->down|=KB[i];}p->tx=o->b[5]|(o->b[7]&1)<<8;p->ty=o->b[6];p->tab=o->b[7]>>1&3;p->touch=o->b[7]>>3&1;p->touchDown=o->b[7]>>4&1;}
bool net_tick(const Pad*p){int me=net_mode==NET_GUEST;if(tick_>=got_)return false;if(mine_-ack_>200)return false;in_[me][mine_&255]=pack(p);mine_++;unpack(&in_[0][tick_&255],&PADS[0]);unpack(&in_[1][tick_&255],&PADS[1]);tick_++;return true;}
void net_hash(uint32_t h){if(tick_%30)return;int me=net_mode==NET_GUEST,k=tick_/30;hs[me][k&7]=h;hn[me]=k;if(hn[!me]>=k&&hn[!me]-k<8&&hs[!me][k&7]!=h)fail("The two games didn't match any more. Sorry! Start again.");}
static void sendin(void){Buf b=pk('I');w32(&b,myid);w8(&b,net_mid);w32(&b,got_);w32(&b,ack_);int n=mine_-ack_;if(n>120)n=120;w8(&b,n);for(int i=0;i<n;i++)wn(&b,&in_[net_mode==NET_GUEST][(ack_+i)&255],8);int me=net_mode==NET_GUEST;w32(&b,hn[me]);w32(&b,hs[me][hn[me]&7]);out(&b,other());}
static void recvin(Buf*b){int m=r8(b);if(m!=net_mid||net_state!=NS_GAME){return;}rmid=m;int a=r32(b),f=r32(b),n=r8(b);if(a>ack_&&a<=mine_)ack_=a;int o=net_mode==NET_HOST;for(int i=0;i<n;i++){In x;rn(b,&x,8);if(b->bad)return;if(f+i==got_&&got_-tick_<200){in_[o][got_&255]=x;got_++;}}int k=r32(b);uint32_t h=r32(b);if(b->bad)return;if(k>hn[o]){hn[o]=k;hs[o][k&7]=h;int me=!o;if(k&&hn[me]>=k&&hn[me]-k<8&&hs[me][k&7]!=h)fail("The two games didn't match any more. Sorry! Start again.");}}
// ---- packets of the room
static void echo(Buf*b){wf(b,now);wf(b,theirT<0?-1:theirT);wf(b,theirT<0?0:now-theirAt);}static void rttin(Buf*b){float t=rf(b),e=rf(b),h=rf(b);if(b->bad)return;theirT=t;theirAt=now;if(e>=0){float d=now-e-h;if(d>=0&&d<5)rtt+=(d-rtt)*(d>rtt?.35f:.15f);}}
static void hostin(Buf*b,int ty,const Addr*from){
  if(ty=='J'){int v=r8(b);uint32_t id=r32(b);if(v!=VERSION){Buf o=pk('V');w32(&o,id);out(&o,from);return;}bool nu=!pe.on;if(pe.on&&pe.id!=id){Buf o=pk('F');w32(&o,id);out(&o,from);return;}if(nu){rthem(b,1);if(b->bad)return;memset(&pe,0,sizeof pe);pe.on=true;pe.id=id;pe.a=*from;net_friend=true;theirT=-1;rtt=far_(from)?.25f:.03f;snd(S_STAR,.7f,1);}pe.last=now;Buf o=pk('W');w32(&o,id);out(&o,from);sendT=0;return;}
  uint32_t id=r32(b);if(b->bad||!pe.on||id!=pe.id)return;pe.last=lastRx=now;if(far_(from)||!same(&pe.a,from))pe.a=*from;
  if(ty=='Q'){pe.on=net_friend=false;if(playing){char m[96];snprintf(m,96,"%s left the match.",net_look[1].name);fail(m);}return;}
  if(ty=='K'){int m=r8(b);rttin(b);if(playing&&m==net_mid)rmid=m;}if(ty=='I')recvin(b);}
static void guestin(Buf*b,int ty,const Addr*from){
  if(ty=='W'||ty=='F'||ty=='V'){if(r32(b)!=myid||joined)return;if(ty=='F'){fail("There is already a friend in that room.");return;}if(ty=='V'){fail("The other 3DS has a different version of the game.");return;}joined=true;srv=*from;net_state=NS_LOBBY;lastRx=now;net_friend=false;snd(S_STAR,.7f,1);return;}
  if(!joined)return;if(!far_(from)&&!same(&srv,from))return;if(far_(from)&&far_(&srv))srv=*from;
  if(ty=='Q'){fail(playing?"The host left the match.":"The host closed the room.");return;}
  if(ty=='L'){uint32_t s=r32(b);if((int32_t)(s-pseq)<=0)return;NetSetup q;rn(b,&q,sizeof q);int m=r8(b),pl=r8(b);uint32_t sd=r32(b);int d=r8(b);rttin(b);rthem(b,0);if(b->bad||q.sport>12||q.len>2||q.mode>2||d>60)return;pseq=s;lastRx=now;net_friend=true;net_setup=q;if(!pl){playing=false;net_state=NS_LOBBY;net_mid=0;}else if(m!=net_mid){net_mid=m;net_seed=sd;net_delay=d;playing=true;net_ready();}}
  if(ty=='I'){uint32_t id=r32(b);(void)id;lastRx=now;recvin(b);}}
static void run_(void){bool h=net_mode==NET_HOST;float gap=h?far_(&pe.a)?.050f:.016f:far_(&srv)?.050f:.016f;
  if(h&&pe.on&&now-pe.last>10){pe.on=net_friend=false;if(playing){fail("The connection to your friend was lost.");return;}}
  if(!h&&joined&&now-lastRx>10){fail("The connection to the host was lost.");return;}
  if(!h&&!joined){static float t;if(now<t)t=0;if(now-t>.5f){t=now;Buf b=pk('J');w8(&b,VERSION);w32(&b,myid);wme(&b);
#ifdef NETSIM
      if(!getenv("NET_NOLAN"))
#endif
      {Addr a=mkaddr(0xffffffff,htons(PORT));out(&b,&a);if(lanip){a.sin_addr.s_addr=lanip|htonl(255);out(&b,&a);}
#ifdef NETSIM
       a.sin_addr.s_addr=htonl(0x7f000001);out(&b,&a);
#endif
      }Addr a=mkaddr(0,0);for(int i=0;i<NB;i++)if(br[i].st==3){a.sin_zero[0]=i+1;out(&b,&a);}}if(now-stateT>40)fail("No room with that code answers. Check the code and that the host is waiting.");return;}
  static float inT;if(now<inT)inT=0;if(playing&&net_state==NS_GAME&&now-inT>=gap-.002f){inT=now;sendin();}
  float g=playing&&rmid==net_mid?1.0f:playing?.12f:.25f;if(now<sendT)sendT=0;if(now-sendT>g&&(h?pe.on:true)){sendT=now;if(h){Buf b=pk('L');w32(&b,++pseq);wn(&b,&net_setup,sizeof net_setup);w8(&b,net_mid);w8(&b,playing);w32(&b,net_seed);w8(&b,net_delay);echo(&b);wme(&b);out(&b,&pe.a);}else{Buf b=pk('K');w32(&b,myid);w8(&b,net_mid);echo(&b);out(&b,&srv);}}}
// ---------------------------------------------------------------- the board: one message per player, kept by the brokers
static int unpub;
static void boardpub(Broker*b){uint8_t o[400];char t[48];int tl=btopic(t,S.uid),n=0;Buf p;p.n=p.r=0;p.bad=false;if(S.share==1){w32(&p,S.uid);w8(&p,BOARDV);Look l=S.pals[S.cur];wn(&p,&l,sizeof l);uint32_t pl=0;for(int i=0;i<13;i++){w16(&p,S.pts[i]>65000?65000:S.pts[i]);w16(&p,S.wins[i]>65000?65000:S.wins[i]);pl+=S.plays[i];}w32(&p,pl);}
  else if(!unpub)return; // an empty message takes the old one away
  n=p.n?p.n+16:0;int rl=2+tl+n,k=0;o[k++]=0x31;if(rl>127){o[k++]=(rl&127)|128;o[k++]=rl>>7;}else o[k++]=rl;o[k++]=0;o[k++]=tl;memcpy(o+k,t,tl);k+=tl;if(n)seal(p.b,p.n,o+k);k+=n;bsend(b,o,k);}
static void boardin(Buf*b){Entry e;memset(&e,0,sizeof e);e.id=r32(b);if(r8(b)!=BOARDV)return;rn(b,&e.l,sizeof e.l);for(int i=0;i<13;i++){e.pts[i]=r16(b);e.win[i]=r16(b);}e.play=r32(b);if(b->bad||!e.id||e.id==S.uid)return;clean(&e.l);for(int i=0;i<nboard;i++)if(board[i].id==e.id){if(e.play>=board[i].play)board[i]=e;return;}
  if(nboard<NBOARD){board[nboard++]=e;return;}int w=-1;uint32_t m=~0u;for(int i=0;i<nboard;i++){uint32_t s=0;for(int k=0;k<13;k++)s+=board[i].pts[k];if(!board[i].mine&&s<m)m=s,w=i;}uint32_t s=0;for(int k=0;k<13;k++)s+=e.pts[k];if(w>=0&&s>m)board[w]=e;}
static void boardme(void){int k=-1;for(int i=0;i<nboard;i++)if(board[i].mine)k=i;if(k<0){if(nboard==NBOARD)nboard--;k=nboard++;}Entry*e=&board[k];memset(e,0,sizeof*e);e->id=S.uid;e->mine=true;e->l=S.pals[S.cur];for(int i=0;i<13;i++)e->pts[i]=S.pts[i]>65000?65000:S.pts[i],e->win[i]=S.wins[i]>65000?65000:S.wins[i];}
void board_open(void){if(!S.uid){plat_random((uint8_t*)&S.uid,4);S.uid|=1;save_now();}nboard=0;boardme();begin(NET_BOARD);unpub=S.share==2;}
void board_share(bool on){S.share=on?1:2;unpub=!on;save_now();for(int i=0;i<NB;i++)if(br[i].st==3)boardpub(&br[i]);}
// ---------------------------------------------------------------- every frame
static void arrive(const uint8_t*m,int n,int via){static Buf b;if(n>SEALMAX)return;n=unseal(m,n,b.b);if(net_mode==NET_BOARD){if(n<9)return;b.n=n;b.r=0;b.bad=false;boardin(&b);return;}if(n<9||n>1400)return;uint32_t id;memcpy(&id,b.b,4);if(memcmp(b.b+4,ntag,4))return;b.n=n;b.r=9;b.bad=false;int ty=b.b[8];
  Addr a=mkaddr(id,0);a.sin_zero[0]=via;if(net_mode==NET_HOST)hostin(&b,ty,&a);else guestin(&b,ty,&a);}
void net_poll(float dt){now+=dt;
#ifdef NETSIM
  if(us>=0)simpump();
#endif
  if(!net_mode||net_state==NS_FAIL)return;
  if(net_state==NS_START){ // one slow thing per frame, so the screen can say what is going on
    if(resolving==-1){resolving=0;return;}if(resolving==0){if(!opensock())return;if(net_mode==NET_BOARD)net_sha((const uint8_t*)"pal sports board",16,K);else setcode();servers();resolving=1;return;}
    int i=resolving-1;if(i<NB&&br[i].host[0])br[i].ip=lookup(br[i].host);resolving++;if(resolving>NB){net_state=net_mode==NET_GUEST?NS_WAIT:NS_LOBBY;stateT=now;}return;}
  static float retry;static int which;if(now<retry)retry=0;if(!playing&&!joined&&!pe.on&&!net_meeting()&&now-retry>5){retry=now;which=(which+1)%NB;if(br[which].host[0]&&!br[which].ip)br[which].ip=lookup(br[which].host);}
  for(int i=0;i<NB&&us>=0;i++)brun(&br[i]);if(us<0||net_mode==NET_BOARD)return;if(net_mode==NET_HOST)lobby();
  for(int k=0;k<200&&us>=0;k++){static Buf b;Addr a;socklen_t l=sizeof a;int n=recvfrom(us,b.b,sizeof b.b,0,(struct sockaddr*)&a,&l);if(n<=0)break;b.n=n;b.r=0;b.bad=false;
#ifdef NETSIM
    if(!a.sin_port)continue;
#else
    if(!a.sin_port||(lanip&&((a.sin_addr.s_addr^lanip)&0xffff)))continue; // only the home network may talk to us directly
#endif
    if(n<5||memcmp(b.b,ntag,4))continue;b.r=5;if(net_mode==NET_HOST)hostin(&b,b.b[4],&a);else guestin(&b,b.b[4],&a);}
  if(us>=0)run_();}
