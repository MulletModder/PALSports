# Synthesises every sound and tune of PAL SPORTS (all original). 22050 Hz mono s16.
import numpy as np, sys
SR=22050; R=np.random.RandomState(5); OUT=sys.argv[1]; names=[]
t=lambda d:np.arange(int(SR*d))/SR
def lp(x,f):
    a=1-np.exp(-2*np.pi*np.asarray(f)/SR)*np.ones(len(x)); y=np.zeros(len(x)); s=0.
    for i in range(len(x)): s+=a[i]*(x[i]-s); y[i]=s
    return y
def hp(x,f): return x-lp(x,f)
N=lambda d:R.uniform(-1,1,int(SR*d))
def sw(d,a,b,k=3): u=t(d); f=b+(a-b)*np.exp(-u*k/d); return np.sin(2*np.pi*np.cumsum(f)/SR)
env=lambda d,k:np.exp(-t(d)*k)
def save(n,x,v=.9): x=np.asarray(x); x=x/np.abs(x).max()*v; k=min(200,len(x)); x[-k:]*=np.linspace(1,0,k); (x*32767).astype('<i2').tofile(f'{OUT}/{n}.pcm'); names.append(n)
d=.09; save('step',lp(N(d),700)*env(d,45),.5)
def click(d,f): return hp(N(d),f)*env(d,60)+np.sin(2*np.pi*f*.6*t(d))*env(d,70)*.6
def seq(L,parts):
    o=np.zeros(int(SR*L)); 
    for a,x in parts: i=int(a*SR); e=min(len(o),i+len(x)); o[i:e]+=x[:e-i]
    return o
save('reload',seq(.9,[(0,click(.12,1800)),(.38,click(.15,1200)*1.2),(.7,click(.12,2400))]),.6); save('swap',seq(.2,[(0,click(.1,2200)),(.07,click(.1,1500))]),.45); save('empty',click(.08,2600),.5)
d=.11; save('beep',np.sign(np.sin(2*np.pi*1180*t(d)))*.4*env(d,8)+np.sin(2*np.pi*1180*t(d))*env(d,8),.6)
tone=lambda f,d,k=6:(np.sin(2*np.pi*f*t(d))+.35*np.sin(4*np.pi*f*t(d)))*env(d,k)
save('plant',seq(1,[(0,tone(392,.3)),(.15,tone(330,.3)),(.3,tone(262,.7,4))]),.7); save('defuse',seq(1,[(0,tone(330,.3)),(.12,tone(440,.3)),(.24,tone(660,.7,4)),(0,hp(N(.6),3000)*env(.6,6)*.4)]),.7)
save('hit',tone(900,.07,40),.6); save('head',seq(.25,[(0,tone(1500,.2,18)),(.03,tone(2250,.2,18))]),.7); save('hurt',np.tanh(2*(sw(.16,300,120)*env(.16,16)+lp(N(.16),1200)*env(.16,25))),.7)
save('go',seq(.7,[(0,tone(523,.2)),(.14,tone(784,.5))]),.6); save('win',seq(1.6,[(i*.14,tone(f,.8,4)) for i,f in enumerate((392,494,587,784,988))]),.7); save('lose',seq(1.6,[(i*.2,tone(f,.8,4)) for i,f in enumerate((392,370,311,233))]),.7)
save('buy',seq(.3,[(0,tone(1050,.1,25)),(.07,tone(1580,.2,18))]),.5); save('bounce',tone(620,.08,45),.4); save('menu',tone(740,.07,35),.4)
def cluck(f,d): u=t(d); g=f*(1+.35*np.sin(np.pi*np.clip(u/d*1.4,0,1))); ph=2*np.pi*np.cumsum(g)/SR; return (np.sin(ph)+.6*np.sin(2*ph)+.4*np.sin(3*ph)+.25*np.sin(5*ph))*np.sin(np.pi*np.clip(u/d,0,1))**.6
save('cluck',seq(.5,[(0,cluck(430,.07)),(.13,cluck(410,.06)),(.26,cluck(470,.16))]),.5); save('squawk',seq(.5,[(0,cluck(620,.10)),(.11,np.tanh(2*cluck(840,.30)))]),.6)
save('tick',click(.05,1500),.45); save('reveal',seq(1.3,[(i*.09,tone(f,.8,4)) for i,f in enumerate((523,659,784,1047,1319))]),.7)
# --- sports
def nz(d,cut,k,hi=0): x=lp(N(d),cut)*env(d,k); return hp(x,hi) if hi else x
save('racket',seq(.25,[(0,tone(520,.12,45)),(0,nz(.12,3500,40)*1.4),(0,tone(1240,.2,30)*.4)]),.75); save('bat',seq(.4,[(0,hp(N(.05),2500)*env(.05,90)*2),(0,tone(980,.2,34)),(0,tone(430,.25,26)*.8)]),.85); save('mitt',np.tanh(3*nz(.18,1400,34)+2*sw(.18,240,90)*env(.18,30)),.8)
save('putt',seq(.12,[(0,tone(1500,.1,60)),(0,nz(.06,3000,70))]),.5); save('drive',seq(.35,[(0,hp(N(.05),3000)*env(.05,80)*1.6),(0,tone(760,.2,38)),(0,nz(.3,1800,16)*.7)]),.8); save('cup',seq(.7,[(0,tone(420,.1,40)),(.09,tone(380,.1,40)),(.16,tone(350,.12,34)),(.30,tone(784,.4,8)*.7),(.40,tone(1175,.3,8)*.6)]),.7)
save('splash',lp(N(.9),np.linspace(5200,700,int(SR*.9)))*env(.9,4)*np.clip(t(.9)*60,0,1),.7); save('sand',nz(.35,2600,12),.5); d=1.4; save('roll',(lp(N(d),260)*3+lp(N(d),900)*.5)*(1+.3*np.sin(2*np.pi*11*t(d))),.6)
def pinhit(f): return sum(np.sin(2*np.pi*f*k*t(.22))*env(.22,20+k*9)/k for k in (1,2.3,3.9))+nz(.22,5000,60)*.6
save('pins',seq(1.0,[(0,pinhit(620)*1.3)]+[(R.uniform(.01,.42)**1.3,pinhit(R.uniform(480,1100))*R.uniform(.35,.95)) for _ in range(17)]),.9); save('pin1',pinhit(780),.6); save('gutter',seq(.8,[(0,sw(.3,190,60)*env(.3,12)),(.05,lp(N(.7),500)*env(.7,4)*2)]),.7)
save('jab',np.tanh(2.6*nz(.14,2400,42)+1.4*sw(.14,330,110)*env(.14,36)),.8); save('hook',np.tanh(3.4*nz(.3,1500,20)+2.4*sw(.3,210,55)*env(.3,16)),.95); save('block',np.tanh(2*nz(.12,900,40)),.55); save('whoosh',lp(N(.2),np.concatenate([np.linspace(500,3200,int(SR*.1)),np.linspace(3200,500,int(SR*.2)-int(SR*.1))]))*np.sin(np.pi*t(.2)/.2)**2,.35)
bell=lambda d:sum(np.sin(2*np.pi*f*t(d))*env(d,k)*a for f,k,a in ((1046,3,1),(2093*1.01,5,.6),(2810,7,.5),(4200,12,.3))); save('bell',bell(1.4),.8); save('bell3',seq(1.9,[(0,bell(.5)),(.28,bell(.5)),(.56,bell(1.3))]),.8); save('buzzer',np.sign(np.sin(2*np.pi*196*t(.9)))*.5+np.sign(np.sin(2*np.pi*247*t(.9)))*.4,.45); save('whistle',np.sin(2*np.pi*(2350*t(.45)+4*np.sin(2*np.pi*38*t(.45))))*np.clip(t(.45)*60,0,1)+hp(N(.45),4000)*.12,.35)
save('dribble',np.tanh(2*sw(.16,170,70)*env(.16,28)+nz(.16,900,50)),.6); save('swish',lp(hp(N(.35),1800),np.linspace(7000,2500,int(SR*.35)))*np.sin(np.pi*np.clip(t(.35)/.35,0,1))**1.5,.6); save('rim',seq(.5,[(0,tone(310,.4,12)),(0,tone(742,.35,16)*.8),(0,tone(1190,.25,22)*.5),(0,nz(.08,2000,50))]),.6); save('slam',seq(.9,[(0,np.tanh(3*sw(.4,120,40)*env(.4,9)+2*nz(.4,1500,14))),(.05,tone(290,.7,7)*.6),(.16,tone(270,.5,9)*.4)]),.95); save('squeak',np.sin(2*np.pi*np.cumsum(1700+500*np.sin(np.pi*t(.1)/.1))/SR)*np.sin(np.pi*t(.1)/.1),.18)
save('click',seq(.12,[(0,tone(1900,.08,75)),(0,nz(.05,5200,90))]),.6); save('cushion',np.tanh(2*nz(.14,500,34)),.5); save('pocket',seq(.55,[(0,nz(.1,800,30)*2),(.10,tone(210,.2,18)),(.24,tone(180,.25,16)*.7)]),.7); save('dart',seq(.2,[(0,nz(.1,1600,45)*2),(0,tone(260,.15,40))]),.7); save('pong',tone(1250,.07,55),.55); save('pong2',tone(930,.07,55),.55); save('plop',seq(.4,[(0,sw(.12,300,900)*env(.12,18)),(.05,nz(.3,1800,14)*.6)]),.6); save('puck',seq(.14,[(0,tone(1480,.1,60)),(0,nz(.06,3800,70)*1.4)]),.6); save('goal',seq(1.1,[(0,nz(.12,700,30)*2)]+[(.12+i*.10,tone(f,.5,7)) for i,f in enumerate((659,784,988,1319))]),.7)
save('card',hp(N(.09),2600)*np.sin(np.pi*t(.09)/.09)**2,.4); save('chips',seq(.32,[(x,sum(np.sin(2*np.pi*f*t(.06))*env(.06,70) for f in (2900,4300,5600))) for x in (0,.045,.09,.15,.21)]),.45); save('star',seq(.6,[(i*.05,tone(f,.4,9)) for i,f in enumerate((988,1319,1568,2093))]),.6); save('fire',lp(N(.8),np.linspace(300,2600,int(SR*.8)))*np.sin(np.pi*t(.8)/.8),.7)
for i,(a,b) in enumerate(((210,150),(260,300),(180,240),(320,210))): # short babble for table talk
    d=.09; f=np.linspace(a,b,int(SR*d)); ph=2*np.pi*np.cumsum(f)/SR; save('talk%d'%(i+1),lp(np.sign(np.sin(ph))*.5+np.sin(ph),1500)*np.sin(np.pi*t(d)/d)**.7,.4)
# people: many voices of filtered noise
def crowd(d,f0,f1,n=26):
    o=np.zeros(int(SR*d))
    for _ in range(n): v=R.uniform(150,420); u=t(d); vib=v*(1+.05*np.sin(2*np.pi*R.uniform(3,6)*u+R.uniform(0,6))+np.interp(u/d,(0,.3,1),(f0,.12,f1))); ph=2*np.pi*np.cumsum(vib)/SR+R.uniform(0,6); a=np.sin(np.pi*np.clip((u-R.uniform(0,.12))/(d-.12),0,1))**.7; o+=(np.sin(ph)+.5*np.sin(2*ph)+.35*np.sin(3*ph)+.2*np.sin(5*ph))*a*R.uniform(.4,1)
    return o
cl=np.zeros(int(SR*1.9)); 
for _ in range(190): i=int(R.uniform(0,1.75)**1*SR); x=hp(N(.03),1500)*env(.03,120)*R.uniform(.3,1); cl[i:i+len(x)]+=x[:len(cl)-i]
cl*=np.interp(t(1.9),(0,.2,1.2,1.9),(.4,1,.8,0)); save('cheer',crowd(1.9,.0,.25)/9+lp(N(1.9),2200)*np.sin(np.pi*t(1.9)/1.9)*1.2+cl*.8,.8); save('clap',cl,.55); save('aww',crowd(1.2,.30,-.35)/9,.6); save('ooh',crowd(.8,-.10,.30)/9,.55)
# ---- music, three loops. A tune is (beat, midi note, length)
F=lambda n:440*2**((n-69)/12)
def song(name,bpm,beats,parts,v):
    b=60/bpm; Ln=int(SR*b*beats); o=np.zeros(Ln+SR*2)
    def put(at,x,g): i=int(at*b*SR); o[i:i+len(x)]+=x[:len(o)-i]*g
    parts(put,b); o[:SR*2]+=o[Ln:Ln+SR*2]; save(name,o[:Ln],v)
def pluck(f,d,k0=4): u=t(d); return sum(np.sin(2*np.pi*f*k*u)/k**1.3*np.exp(-u*(k0+k*2)) for k in range(1,6))*np.clip((d-u)*60,0,1)
def horn(f,d): u=t(d); return sum(np.sin(2*np.pi*f*k*u+.3*np.sin(2*np.pi*5.5*u)*k*np.clip(u-.15,0,1))/k for k in range(1,7))*np.clip(u*50,0,1)*np.exp(-u*1.4)*np.clip((d-u)*25,0,1)
kick=lambda:sw(.2,140,45)*env(.2,13); hat=lambda k=60:hp(N(.05),6000)*env(.05,k); snare=lambda:hp(N(.16),1300)*env(.16,20)+tone(190,.16,26)*.6
def menu(put,b): # bright and bouncy, C major
    ch=((60,64,67),(57,60,64),(65,69,72),(67,71,74))*3+((65,69,72),(67,71,74),(60,64,67),(60,64,67)); ro=(36,33,41,43)*3+(41,43,36,43)
    for r in range(16):
        for q,n in ((0,0),(.75,0),(1.5,7),(2,12),(2.75,12),(3.5,7)): put(r*4+q,pluck(F(ro[r]+n),.4),.6)
        for q in (.5,1.5,2.5,3.5): [put(r*4+q,pluck(F(n),.22,9),.17) for n in ch[r]]
        for q in range(4): put(r*4+q,kick(),.62 if q in (0,2) else .2); put(r*4+q+.5,hat(),.14); put(r*4+q,hat(90),.08)
        for q in (1,3): put(r*4+q,snare(),.24)
    A=((0,76,.5),(.5,79,.5),(1,84,1),(2,83,.5),(2.5,79,.5),(3,76,1),(4,81,.5),(4.5,79,.5),(5,76,1.5),(7,72,.5),(7.5,74,.5),(8,77,.5),(8.5,81,.5),(9,84,1),(10,81,.5),(10.5,77,.5),(11,81,1),(12,79,1.5),(13.5,81,.5),(14,79,.5),(14.5,77,.5),(15,74,1))
    for rep in (0,16,32): [put(q+rep,horn(F(n-(12 if rep==16 else 0)),l*b*.95),.22) for q,n,l in A]
    [put(48+q,horn(F(n),l*b*.95),.22) for q,n,l in ((0,81,1),(1,84,1),(2,81,.5),(2.5,77,1.5),(4,83,1),(5,86,1),(6,83,.5),(6.5,79,1.5),(8,84,.5),(8.5,79,.5),(9,76,.5),(9.5,79,.5),(10,84,2),(12.5,79,.5),(13,81,.5),(13.5,83,.5))]
def club(put,b): # slow swing for the club house, F minor
    ch=((56,60,63,67),(56,60,63,67),(53,58,61,65),(55,58,61,64),(56,60,63,67),(53,56,60,63),(55,58,61,65),(52,58,60,64)); wk=((41,44,48,51),(53,51,48,44),(46,49,53,49),(48,46,43,40),(41,44,48,46),(44,48,49,51),(43,46,49,46),(48,52,55,52))
    for r in range(8):
        for q in range(4): put(r*4+q,pluck(F(wk[r][q]),.55,3),.62); put(r*4+q,hat(28),.10); 
        for q in (1.67,3.67): put(r*4+q,hat(45),.08)
        for q in (1,3): put(r*4+q,hp(N(.12),2500)*env(.12,24),.10)
        for q in ((.67,2.67) if r%2 else (1.67,3)): [put(r*4+q,pluck(F(n),.5,5),.11) for n in ch[r]]
    u=lambda d:t(d); vib=lambda f,d:np.sin(2*np.pi*f*u(d)+1.2*np.sin(2*np.pi*f*4*u(d))*env(d,9))*env(d,2.6)*np.clip((d-u(d))*20,0,1)
    [put(q,vib(F(n),l*b+.25),.30) for q,n,l in ((0.67,72,.6),(1.67,75,.6),(2.67,77,1.4),(5,80,.6),(5.67,79,.6),(6.67,75,1.2),(8.67,73,.6),(9.67,77,.6),(10.67,80,1.2),(12.67,79,.6),(13.67,76,.6),(14.67,72,1.2),(16.67,72,.4),(17,75,.6),(17.67,79,.6),(18.67,84,1.4),(21,82,.6),(21.67,80,.6),(22.67,77,1.2),(24.67,79,.6),(25.67,77,.6),(26.67,73,1.2),(28.67,70,.6),(29.67,72,.6),(30.67,76,1))]
song('music',132,64,menu,.75); song('club',96,32,club,.72)
# the singer's own number: a doo-wop tune with a made-up voice (no words, only vowels). Its loudness goes into src/singenv.h for the mouth
VOW={'a':((800,1,90),(1200,.6,110),(2700,.22,160)),'o':((480,1,80),(850,.55,100),(2600,.12,160)),'u':((330,1,70),(760,.28,90),(2400,.07,160))}
def voice(f,d,v,g=1):
    u=t(d); f0=f*(1+.011*np.sin(2*np.pi*5.4*u)*np.clip((u-.18)*4,0,1)-.05*np.exp(-u*28)); ph=2*np.pi*np.cumsum(f0)/SR; x=np.zeros(len(u))
    for k in range(1,int(4200/f)+1):
        q=k*f; a=sum(w/(1+((q-c)/b)**2) for c,w,b in VOW[v])+.02; x+=np.sin(ph*k)*a/k**.35
    return x*np.clip(u*28,0,1)*np.clip((d-u)*14,0,1)*(1-.25*u/d)*g
LEAD=((0,67,1,'a'),(1,69,.5,'u'),(1.5,71,1.5,'a'),(3.5,69,.5,'u'),(4,67,1,'o'),(5,64,2,'o'),(7.5,62,.5,'u'),(8,64,1,'a'),(9,67,.5,'u'),(9.5,69,1.5,'a'),(11.5,71,.5,'u'),(12,69,2.6,'o'),
 (16,67,1,'a'),(17,69,.5,'u'),(17.5,71,1.5,'a'),(19.5,74,.5,'u'),(20,76,1.4,'a'),(21.5,74,.5,'u'),(22,71,1.4,'o'),(24,72,.9,'a'),(25,71,.5,'u'),(25.5,69,.9,'o'),(26.5,67,1,'u'),(28,67,3,'a'),
 (32,76,2,'a'),(34.5,74,.5,'u'),(35,71,.9,'o'),(36,74,2,'a'),(38.5,71,.5,'u'),(39,69,.9,'o'),(40,72,2,'a'),(42.5,71,.5,'u'),(43,69,.9,'o'),(44,71,1,'a'),(45,69,1,'o'),(46,66,1.6,'u'),
 (48,67,1,'a'),(49,69,.5,'u'),(49.5,71,1.5,'a'),(51.5,74,.5,'u'),(52,76,1.4,'a'),(53.5,74,.5,'u'),(54,71,1.4,'o'),(56,72,.5,'u'),(56.5,72,.5,'u'),(57,71,.9,'a'),(58,69,.9,'o'),(59,66,.8,'u'),(60,67,3.2,'a'))
def serenade(put,b):
    ch=((55,59,62),(52,55,59),(48,52,55),(50,54,57)); pr=[0,1,2,3]*2+[1,1,2,3]+[0,1,2,0]; ro=(43,40,36,38)
    for r in range(16):
        c=ch[pr[r]]; n0=ro[pr[r]]
        for q,n in ((0,0),(1,4),(2,7),(3,9 if r%2 else 4)): put(r*4+q,pluck(F(n0+n),.5,3),.62); put(r*4+q,hat(32),.10); put(r*4+q+.67,hat(55),.07)
        for q in (1,3): put(r*4+q,snare(),.13)
        for q in range(4): [put(r*4+q+x,pluck(F(n+12),.20,8),.075) for x in (0,.33,.67) for n in c]
        for q,l in ((0,.6),(1.67,.5),(2.67,1)): [put(r*4+q,voice(F(n),l*b,'u' if l<1 else 'o'),.035) for n in c] # two friends in the back
    [put(q,voice(F(n-5),l*b*.96,v),.20) for q,n,l,v in LEAD]
song('serenade',104,64,serenade,.78)
_b=60/104; _n=int(64*_b*30); _e=np.zeros(_n)
for q,n,l,v in LEAD:
    a,z=int(q*_b*30),int((q+l*.96)*_b*30); m={'a':1.,'o':.72,'u':.42}[v]
    for i in range(a,min(z+1,_n)): x=(i-a)/max(1,z-a); _e[i]=max(_e[i],m*min(1,.5+x*4)*min(1,(1-x)*5+.1))
open(__import__('os').path.dirname(sys.argv[2])+'/singenv.h','w').write('// generated by tools/snd.py: how far the singer opens the mouth, 30 a second\n#define SING_LEN %d\nstatic const unsigned char SINGENV[SING_LEN]={%s};\n'%(_n,','.join(str(int(x*255)) for x in _e)))
# ---- generic disco for the club house: four on the floor, open hats between, octave bass, chopped guitar, strings and brass. A minor
def strg(f,d): # a string section: three slightly detuned saws, soft start
    u=t(d); return sum(np.sin(2*np.pi*f*(1+q)*k*u+k*q*900)/k for q in (-.004,0,.005) for k in range(1,int(min(9,6500/f))+1))*np.clip(u*14,0,1)*np.clip((d-u)*12,0,1)/3
def chop(f): u=t(.07); return sum(np.sin(2*np.pi*f*k*u)/k**.6*np.exp(-u*(38+k*9)) for k in range(1,9))
def bassd(f,d): u=t(d); return np.tanh(1.6*sum(np.sin(2*np.pi*f*k*u)/k*np.exp(-u*(5+k*5)) for k in range(1,7)))*np.clip((d-u)*60,0,1)
def ohat(): return hp(N(.17),5200)*env(.17,17)
def dclap(): return seq(.2,[(x,hp(N(.03),1100)*env(.03,90)) for x in (0,.011,.023)]+[(.03,hp(N(.16),1100)*env(.16,24)*.8)])
def disco(put,b):
    A,D,G,C,F_,E=(33,(57,60,64,67)),(38,(57,60,62,65)),(31,(55,59,62,65)),(36,(55,59,60,64)),(29,(53,57,60,64)),(28,(52,56,59,62))
    pr=(A,D,G,C,F_,D,E,E, A,D,G,C,F_,D,E,A)
    for r,(ro,ch) in enumerate(pr):
        brk=r in (8,9)
        for q in range(4):
            if not brk: put(r*4+q,kick(),.80)
            put(r*4+q+.5,ohat(),.20); put(r*4+q+.25,hat(80),.07); put(r*4+q+.75,hat(80),.09)
            put(r*4+q,bassd(F(ro),.4*b),.50); put(r*4+q+.5,bassd(F(ro+12),.36*b),.42)
        if r%2: put(r*4+3.75,bassd(F(ro+10),.2*b),.4)
        for q in (1,3): put(r*4+q,dclap(),.26)
        for q in (.5,.75,1.25,1.75,2.5,2.75,3.25,3.5): [put(r*4+q,chop(F(n+12)),.055) for n in ch[1:]]
        [put(r*4,strg(F(n+12),4*b*.98),.035) for n in ch]
        if r in (7,15): [put(r*4+2+i*.25,strg(F(n),.24*b),.11) for i,n in enumerate((76,78,80,81,83,85,86,88))] # the run up
    L=((0,76,.75),(.75,74,.25),(1,76,1),(2.5,81,.5),(3,79,1),(4,77,.75),(4.75,76,.25),(5,74,1.5),(7,72,.5),(7.5,74,.5),(8,74,.75),(8.75,72,.25),(9,74,1),(10.5,79,.5),(11,77,1),(12,76,2.4),
       (16,81,.75),(16.75,79,.25),(17,77,1),(18.5,76,.5),(19,77,1),(20,81,.5),(20.5,79,.5),(21,77,.5),(21.5,74,1),(24,76,.5),(24.75,80,.5),(25.5,83,2))
    for q,n,l in L: put(q,strg(F(n),l*b*.96),.17); put(q,strg(F(n+12),l*b*.96),.06)
    for q,n in ((0,69),(.5,69),(1.25,72),(2,74),(2.75,76)): # brass answers over the second half
        for r in (8,9,12,13): [put(r*4+q,horn(F(n+z+(5 if r%4==1 else 0)),.3*b if q<2 else .6*b),.10) for z in (0,-5)]
    for q,n,l in L[16:]: put(q+24+2*0,strg(F(n),l*b*.96),.10)
    for q,n,l in L[:8]: put(q+40,strg(F(n),l*b*.96),.13)
song('disco',118,64,disco,.78)
# ---- a background for each place, 10 seconds that join up at the ends
D_=10.; n_=int(SR*D_)
class Amb:
    def __init__(s): s.o=np.zeros(n_)
    def at(s,a,x,g=1): i=(int(a*SR)+np.arange(len(x)))%n_; np.add.at(s.o,i,x*g); return s
    def bed(s,x,g=1): w=np.linspace(0,1,SR); k=len(x)-SR; y=x[:n_].copy(); y[:SR]=y[:SR]*np.sqrt(w)+x[n_:n_+SR]*np.sqrt(1-w); s.o+=y/np.sqrt(np.mean(y*y))*g; return s
def wind(cut=420): u=t(D_+1); return lp(N(D_+1),cut)*(1+.5*np.sin(2*np.pi*u*.1)+.3*np.sin(2*np.pi*u*.3+1))
def murmur(n,cut=1500): # n people chatting, each with an own voice, own pauses and made-up syllables
    a=Amb()
    for _ in range(n):
        f=R.choice((115,130,190,215))*R.uniform(.88,1.14); p=R.uniform(0,D_); e=p+D_-.5; g=R.uniform(.35,1)
        while p<e:
            for _ in range(R.randint(3,9)):
                d=R.uniform(.10,.24); a.at(p%D_,voice(f*R.uniform(.9,1.18),d,'aou'[R.randint(3)]),g*R.uniform(.5,1)); p+=d*R.uniform(.85,1.1)
                if p>=e: break
            p+=R.uniform(.3,1.6)
    a.o=np.concatenate([lp(np.tile(a.o,2),cut)[n_:]]); a.o/=np.sqrt(np.mean(a.o**2)); return a.o
def chirp(): # one bird, two to five notes
    f=R.uniform(2300,3900); L=[]; x=0
    for _ in range(R.randint(2,6)): d=R.uniform(.05,.13); u=t(d); g=f*(1+R.uniform(-.16,.16)*u/d+.05*np.sin(np.pi*u/d)); L.append((x,np.sin(2*np.pi*np.cumsum(g)/SR)*np.sin(np.pi*u/d)**1.2)); x+=d+R.uniform(.03,.09)
    return seq(x+.15,L)
def laugh(f): return seq(1.1,[(i*.15,voice(f*(1.15-.05*i),.11,'a')*(1-.13*i)) for i in range(6)])
def clink(): return sum(np.sin(2*np.pi*f*t(.35))*env(.35,k)*g for f,k,g in ((3150,16,1),(4870,22,.6),(6900,30,.35)))
def yell(f,d): return voice(f*np.float64(1),d,'a')+.6*voice(f*1.5,d,'o')
def cough(): return seq(.4,[(0,nz(.1,1500,30)),(.17,nz(.13,1200,26))])
def few(a,k,fn,g0,g1):
    for q in np.arange(k)*D_/k+R.uniform(0,D_/k*.8,k): x=fn(); a.at(q,x/np.abs(x).max(),R.uniform(g0,g1))
def asave(name,a,v): y=a.o; y=np.tanh(y/np.abs(y).max()*1.5); (y/np.abs(y).max()*v*32767).astype('<i2').tofile(f'{OUT}/{name}.pcm'); names.append(name)
def far(x,c): return lp(np.concatenate([x,np.zeros(1500)]),c)
claps=lambda: seq(1.6,[(R.uniform(0,1.2),hp(N(.03),1500)*env(.03,120)*R.uniform(.3,1)) for _ in range(45)])
a=Amb().bed(wind(),.5); a.o+=murmur(22)*.55; few(a,5,chirp,.3,.7); few(a,2,cough,.6,.9); few(a,1,lambda:far(claps(),4000),.9,1.0); asave('am_tennis',a,.42)
a=Amb().bed(wind(350),.5); a.o+=murmur(34)*.8; few(a,3,lambda:far(yell(R.uniform(190,260),.7),2200),1.2,2.0); few(a,1,claps,.7,.9)
def organ(f,d): u=t(d); return sum(np.sin(2*np.pi*f*k*u)*g for k,g in ((1,1),(2,.7),(3,.35),(4,.3)))*np.clip(u*60,0,1)*np.clip((d-u)*30,0,1)*(1+.12*np.sin(2*np.pi*6.5*u))
for i,n in enumerate((60,64,67,72,71,67,69,65,67)): a.at(4.2+i*.24,far(organ(F(n),.22 if i<8 else .7),2600),.50)
asave('am_base',a,.45)
a=Amb().bed(lp(N(D_+1),160),.30); a.o+=murmur(10)*.24
def lane(): return far(seq(3.0,[(0,(lp(N(1.7),240)*4)*np.linspace(.2,1,int(SR*1.7)))]+[(1.7+R.uniform(0,.4)**1.2,pinhit(R.uniform(480,1000))*R.uniform(.4,1)) for _ in range(12)]),4200)
few(a,4,lane,1.8,3.0); few(a,1,lambda:laugh(210),.8,1.0); asave('am_bowl',a,.42)
a=Amb().bed(wind(500),.45); a.bed(hp(wind(3500),900),.09); few(a,9,chirp,.5,1.6); u=t(D_); a.o+=np.sin(2*np.pi*4300*u)*np.clip(np.sin(2*np.pi*17*u),0,1)*np.clip(np.sin(2*np.pi*u*.4),0,1)**2*.14; asave('am_golf',a,.32)
a=Amb().bed(lp(hp(N(D_+1),200),900),.8); a.o+=murmur(46,1900)*1.3; few(a,5,lambda:far(yell(R.uniform(170,300),R.uniform(.4,.9)),2400),1.6,2.8); few(a,2,lambda:np.sin(2*np.pi*np.cumsum(np.interp(t(.6),(0,.2,.35,.6),(1700,2500,1900,2700)))/SR)*np.sin(np.pi*t(.6)/.6),.35,.6); few(a,1,claps,1.2,1.5); asave('am_box',a,.50)
a=Amb().bed(lp(hp(N(D_+1),200),800),.7); a.o+=murmur(38,1700)*1.1
for i in range(8): a.at(i*1.25,far(sw(.22,90,50)*env(.22,14),300),2.2); a.at(i*1.25+.31,far(sw(.22,90,50)*env(.22,14),300),2.0); a.at(i*1.25+.62,far(claps()[:int(SR*.12)],3500),1.1) # stamp, stamp, clap
few(a,3,lambda:far(yell(R.uniform(180,280),.5),2300),1.2,2.0); few(a,3,lambda:np.sin(2*np.pi*np.cumsum(1700+500*np.sin(np.pi*t(.1)/.1))/SR)*np.sin(np.pi*t(.1)/.1),.25,.5); asave('am_bask',a,.48)
a=Amb().bed(lp(N(D_+1),200),.35); a.o+=murmur(16)*.7; few(a,6,clink,.35,.8); few(a,2,lambda:laugh(R.choice((130,220))),1.0,1.5); few(a,2,lambda:far(click(.1,2000),3500),.5,.8); asave('am_club',a,.36)
# ---- how PALs talk: a soft, low mumble with the mouth nearly closed. Quiet on purpose, no buzz, no sharp starts. Three lengths, three of each
VK=sys.argv[3] if len(sys.argv)>3 else 'hum' # hum: a mumble; wood: soft wooden taps
def hum(notes): # (length, note at the start, note at the end, how far the mouth opens)
    n=sum(int(SR*d) for d,_,_,_ in notes); f=np.zeros(n); o=np.zeros(n); g=np.zeros(n); i=0
    for d,a,b,m in notes:
        k=int(SR*d); w=np.linspace(0,1,k); f[i:i+k]=a+(b-a)*w; op=np.sin(np.pi*w)**1.2; o[i:i+k]=m*op; g[i:i+k]=.10+.90*op; i+=k
    f=lp(f,14); f[:200]=f[200]; o=lp(o,20); u=np.arange(n)/SR; fr=F(0)*2**(f/12)*(1+.004*np.sin(2*np.pi*4.6*u)); ph=2*np.pi*np.cumsum(fr)/SR; x=np.zeros(n); c=400+260*o
    for k in range(1,9): q=k*fr; x+=np.sin(ph*k)*(1/k**.8)*(.22+1/(1+((q-c)/170)**2))*np.exp(-(q/1100)**2)
    e=np.clip(u*14,0,1)*np.clip((u[-1]-u)*9,0,1)*(1-.35*u/u[-1]); return lp(x*lp(g,26)*e,1500)
def wood(notes): return lp(seq(sum(d for d,_,_,_ in notes)+.05,[(sum(q[0] for q in notes[:i]),(np.sin(2*np.pi*F(a)*t(.2))+.18*np.sin(2*np.pi*F(a)*3.9*t(.2))*env(.2,40))*env(.2,22)*np.clip(t(.2)*160,0,1)*m) for i,(d,a,b,m) in enumerate(notes)]),1600)
for i,(ln,cnt) in enumerate(((.55,2),(1.0,5),(1.55,8))):
    for v in range(3):
        w=R.uniform(.75,1.2,cnt); w[-1]*=1.4; w=w/w.sum()*ln; b=R.uniform(47,49.5)+(12 if VK=='wood' else 0); L=[]
        for j in range(cnt): a_=b+R.choice((-2,-1,0,0,1,2))-1.5*j/cnt; L.append((w[j],a_,a_+(R.choice((-1,0,1)) if j<cnt-1 else (-2.5 if v else 2)),R.uniform(.5,1.)))
        save('wah%d'%(i*3+v+1),(wood if VK=='wood' else hum)(L),.34)
open(sys.argv[2],'w').write('// generated by tools/snd.py\nenum{%s,S_COUNT};\nstatic const char*const SNDN[]={%s};\n'%(','.join('S_'+n.upper() for n in names),','.join('"%s"'%n for n in names)))
