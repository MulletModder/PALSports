# original promo tune, 128 BPM, stereo 48 kHz -> music.wav (float npy)
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;B=60/128;BAR=4*B;L=66.0;R=np.random.RandomState(3)
N=int(L*SR);dr=np.zeros((N,2));ba=np.zeros((N,2));ky=np.zeros((N,2));ld=np.zeros((N,2))
t=lambda d:np.arange(int(d*SR))/SR
flt=lambda x,f,k,o=2:sosfilt(butter(o,f,k,fs=SR,output='sos'),x)
hz=lambda n:440*2**((n-69)/12)
def put(b,at,x,g=1,p=0):
    i=int(at*SR)
    if i<0 or i>=N:return
    x=x[:N-i];b[i:i+len(x),0]+=x*g*np.sqrt((1-p)/2)*1.414;b[i:i+len(x),1]+=x*g*np.sqrt((1+p)/2)*1.414
def saw(f,d,det=(0,)):
    u=t(d);o=0
    for c in det:
        ph=(f*2**(c/1200)*u+R.rand())%1;dt=f/SR;x=2*ph-1
        m=ph<dt;y=ph[m]/dt;x[m]-=y+y-y*y-1;m=ph>1-dt;y=(ph[m]-1)/dt;x[m]-=y*y+y+y+1;o=o+x
    return o/len(det)
def fade(x,a=.004,r=.02):
    n=int(a*SR);m=min(int(r*SR),len(x));x=x.copy();x[:n]*=np.linspace(0,1,n);x[-m:]*=np.linspace(1,0,m);return x
u=t(.32);KICK=np.tanh(1.8*np.sin(2*np.pi*np.cumsum(48+150*np.exp(-u*34))/SR)*np.exp(-u*9))+.25*flt(R.randn(len(u)),3000,'high')*np.exp(-u*200)
def nz(d,lo,hi,k):x=R.randn(int(d*SR));return flt(x,[lo,hi],'band')*np.exp(-t(d)*k)
CL=sum(np.pad(nz(.25,900,4200,k),(int(o*SR),2000-int(o*SR)))for o,k in((0,90),(.011,80),(.022,22)))
SN=nz(.2,1500,9000,22)+.7*np.sin(2*np.pi*190*t(.2))*np.exp(-t(.2)*28)
HC=nz(.06,7500,16000,70);HO=nz(.22,7000,16000,14);SH=nz(.07,4500,11000,45);CR=nz(2.6,3500,16000,1.9)
CB=lambda f:flt(np.sign(np.sin(2*np.pi*f*t(.18)))+np.sign(np.sin(2*np.pi*f*1.48*t(.18))),[500,5000],'band')*np.exp(-t(.18)*22)
def tom(f):u=t(.3);return np.sin(2*np.pi*np.cumsum(f*(1+.6*np.exp(-u*25)))/SR)*np.exp(-u*11)
def bass(n,d):
    f=hz(n);x=saw(f,d)*.7+np.sin(2*np.pi*f*t(d))*.9;e=np.exp(-t(d)*7);lo=flt(x,320,'low');hi=flt(x,1500,'low');return fade(np.tanh(1.5*(lo+(hi-lo)*e)),.003,.02)
def pno(n,d):
    f=hz(n);u=t(d);return fade(sum(np.sin(2*np.pi*f*h*u*(1+.0003*h*h))*np.exp(-u*(3+h*1.6))/h**1.1 for h in range(1,8)),.002,.05)
def brass(n,d):
    f=hz(n);x=saw(f,d,(-9,0,8));u=t(d);a=np.clip(u/.03,0,1);lo=flt(x,900,'low');hi=flt(x,4200,'low');return fade(lo+(hi-lo)*a*np.exp(-u*2.2),.008,.05)
def whis(n,d):
    u=t(d);f=hz(n)*(1+.012*np.sin(2*np.pi*5.5*u)*np.clip(u/.25,0,1)-.06*np.exp(-u*45));return fade(np.sin(2*np.pi*np.cumsum(f)/SR)+.04*flt(R.randn(len(u)),[1500,5000],'band'),.02,.05)
def pizz(n,d=.3):
    f=hz(n);u=t(d);return fade(sum(np.sin(2*np.pi*f*h*u)*np.exp(-u*(11+5*h))/h for h in range(1,6)),.002,.03)
CH=[(53,(65,69,72,76)),(55,(67,71,74,77)),(52,(67,71,74,76)),(57,(64,69,72,76))]  # F G Em Am
CH2=[(53,(65,69,72,76)),(55,(67,71,74,77)),(48,(64,67,72,76)),(48,(64,67,70,76))] # F G C C7
HOOK=[[(0,84),(.75,84),(1.5,81),(2,84),(3,86)],[(0,86),(.75,86),(1.5,83),(2,86),(3,88)],[(0,88),(.5,86),(1,83),(1.5,79),(2.5,83),(3,86)],[(0,84),(1,81),(1.5,84),(2,88),(3,91)]]
HOOK2=[[(0,84),(.75,84),(1.5,81),(2,84),(3,86)],[(0,86),(.75,86),(1.5,83),(2,86),(3,88)],[(0,91),(.75,88),(1.5,84),(2,88),(2.5,91),(3,93)],[(0,91),(.5,88),(1,86),(1.5,84)]]
def groove(at,k,lead,full=True,fill=False):
    r,c=(CH2 if (k//4)%2 else CH)[k%4]
    for b in range(4):
        put(dr,at+b*B,KICK,.95)
        if b%2:put(dr,at+b*B,CL,.42);put(dr,at+b*B,SN,.30)
        for s in range(4):put(dr,at+(b+s/4)*B,SH,.10 if s%2 else .16,.35)
        put(dr,at+(b+.5)*B,HO,.22,-.2);put(dr,at+b*B,HC,.12,-.2)
    if fill:
        for i,f in enumerate((210,210,170,170,130,130,95,95)):put(dr,at+(2+i*.25)*B,tom(f),.5,-.5+i*.14)
    for p,n,d in((0,0,.4),(.75,0,.2),(1,12,.2),(1.5,0,.3),(2,0,.4),(2.5,12,.2),(2.75,0,.2),(3,7,.3),(3.5,12,.25)):put(ba,at+p*B,bass(r-12+n,d*BAR/2+.03),.31)
    for p in(.5,1.5,1.75,2.5,3.5)if full else(.5,2.5):
        for i,n in enumerate(c):put(ky,at+p*B,pno(n,.35),.12,-.5+i*.33)
    if lead:
        h=(HOOK2 if (k//4)%2 else HOOK)[k%4]
        for i,(p,n) in enumerate(h):
            d=((h[i+1][0] if i+1<len(h) else 4)-p)*B*.85;d=min(d,.75)
            if lead==1:put(ld,at+p*B,brass(n-12,d),.20,-.15);put(ld,at+p*B,brass(n-24,d),.13,.2)
            if lead==2:put(ld,at+p*B,whis(n,d),.15,.1);put(ld,at+p*B,pno(n-12,d),.14,-.2)
# sneaky opening: pizzicato, finger snaps
o=[45,None,52,None,48,None,52,51,45,None,52,None,50,49,48,47]
for b in range(4):
    if b<2 or True:
        for s in range(8):
            n=o[(b%2)*8+s]
            if n and b*BAR+s*B/2<6.65:
                if abs(b*BAR+s*B/2-4.35)<.36:continue
                put(ky,b*BAR+s*B/2,pizz(n),.30,-.2);put(ky,b*BAR+s*B/2,pizz(n+12),.12,.2)
        for q in(1,3):
            if b*BAR+q*B<6.6:put(dr,b*BAR+q*B,nz(.09,1800,5200,60),.30,.3)
for i,(p,n) in enumerate(((1,76),(1.5,75),(2,76),(3,72),(5,76),(5.5,75),(6,76),(7,69))):put(ld,p*B+.0,whis(n+12,.3),.05,.3)
# drums build from the grin on, riser
for i in range(6):put(dr,6.5625+i*B,KICK,.55+.05*i)
for i in range(16):
    a=7.5+i*B/4;put(dr,a,SN,.08+.022*i,.0)
d=9.375-6.6;x=R.randn(int(d*SR));u=t(d);ris=sum(flt(x,[f,f*1.6],'band')*np.exp(-((u/d*5-i)**2)) for i,f in enumerate((500,900,1700,3200,6000,9000)));put(ld,6.6,ris*(u/d)**2,.35)
for i,n in enumerate((57,60,64,69,72,76)):put(ld,8.4375+i*B/4*1.0,brass(n,.2),.12)
# bars 5..29
D=9.375
for k in range(21):groove(D+k*BAR,k,1 if k<7 else 2 if k<11 else 0 if k<13 else 1 if k<17 else 2,k>1 or True,k in(6,10,14,18))
for k in(0,1,7,11,13,15,19):put(dr,D+k*BAR,CR,.30,.2)
# bar 26-29: the lonely Conqueror. a slow little waltz-like piano line, no drums
a=48.75
for i,(r,c) in enumerate(((57,(60,64,69)),(53,(57,60,65)),(50,(57,62,65)))):
    s=a+i*BAR; 
    if s<54.0:
        for n in c:put(ky,s,pno(n,1.8),.16,0)
        put(ky,s,pno(r-12,1.8),.22)
for p,n in((0,76),(1,72),(2,69),(4,72),(5,69),(6,65),(8,69),(8.5,71),(9,72)):put(ld,a+p*B,pno(n,1.6),.24,.1);put(ld,a+p*B,pno(n+12,1.4),.06,.1)
for i in range(8):put(dr,53.4375+i*B/4,SN,.06+.03*i)
E=54.375
for k in range(5):groove(E+k*BAR,k+4 if k<4 else 0,1,True,k in(1,))if k<4 else None
put(dr,E,CR,.32);put(dr,E+2*BAR,CR,.34)
Z=E+4*BAR # 61.875 last chord
for n in(48,60,64,67,72,76,79,84):put(ld,Z,brass(n,1.5)*np.exp(-t(1.5)*1.5),.10,(n%5-2)*.2);put(ky,Z,pno(n,2),.12)
put(ba,Z,bass(36,.9),.5);put(dr,Z,KICK,1);put(dr,Z,CL,.4);put(dr,Z,CR,.45)
# sidechain, room, sum
sc=np.ones(N)
def duck(a):
    i=int(a*SR);m=int(.22*SR);sc[i:i+m]=np.minimum(sc[i:i+m],.45+.55*(np.arange(m)/m)**.7)
for b in range(int(48.75/B)):
    if b*B>=9.37:duck(b*B)
for b in range(16):duck(E+b*B)
ir=R.randn(int(.9*SR),2)*np.exp(-np.arange(int(.9*SR))/SR*7)[:,None];ir=np.stack([flt(ir[:,c],[400,6000],'band')for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=lambda b,g:np.stack([fftconvolve(b[:,c],ir[:,c])[:N]for c in(0,1)],1)*g
m=dr*.95+wet(dr,.06)+ba*sc[:,None]+(ky+wet(ky,.22)+ld+wet(ld,.28))*sc[:,None]**.6
np.save('music.npy',m.astype('f4'));print(np.abs(m).max(),[round(float(np.sqrt((m[int(a*SR):int(b*SR)]**2).mean())),3)for a,b in((0,4),(7,9),(10,20),(24,30),(40,48),(49,53),(55,61))])
import wave
y=np.tanh(m*.75);w=wave.open('music.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*.9*32767).astype('<i2').tobytes())
