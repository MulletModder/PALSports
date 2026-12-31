import numpy as np,wave,glob,sys
sys.argv=['x','lo','pic','none'];exec(open('/tmp/pv/comp.py').read().split('back=lambda')[0].split("logo=Image")[0])
SR=48000;m=np.load('music.npy').astype('f8');N=int(TOTAL*SR);m=m[:N]
fx=np.zeros((N+SR*4,2));cache={};k=0
for c,a in T0.items():
    vol=.55
    seen={}
    for l in open(f'lo/{c}.raw.snd'):
        t,n,v,p,r=l.split();t,v,p,r=map(float,(t,v,p,r))
        if n.startswith(('music','am_','disco')):continue
        if t>dur[c]+.02 or t-seen.get(n,-9)<.03:continue
        seen[n]=t
        if n not in cache:cache[n]=np.fromfile(f'/root/ps/romfs/{n}.pcm','<i2')/32768
        s=cache[n];L=int(len(s)/22050*SR/r);x=np.interp(np.arange(L)*22050*r/SR,np.arange(len(s)),s)
        if L>1.6*SR:x=x[:int(1.6*SR)]*np.linspace(1,0,int(1.6*SR))**.7
        i=int((a+t)*SR);g=v*vol*(1.2 if a<9.3 or 48.7<a<54.3 else 1.7 if 11<a<29.9 else 1);fx[i:i+len(x),0]+=x*g*np.sqrt((1-p)/2)*1.414;fx[i:i+len(x),1]+=x*g*np.sqrt((1+p)/2)*1.414;k+=1
wh=np.fromfile('/root/ps/romfs/whoosh.pcm','<i2')/32768;wh=np.interp(np.arange(int(len(wh)*SR/22050))*22050/SR,np.arange(len(wh)),wh)
for c in('c17','c25','c26','c27','c35','c41'):
    i=int((T0[c]-.17)*SR);fx[i:i+len(wh)]+=wh[:,None]*.5
fx=fx[:N];x=(m*.62+fx)*.78
e=np.ones(N);e[-int(.5*SR):]=np.linspace(1,0,int(.5*SR))**1.5;x*=e[:,None]
# look-ahead limiter
pk=np.abs(x).max(1);w=480;P=np.maximum.reduceat(pk,np.arange(0,N,w));G=np.minimum(1,.86/np.maximum(P,1e-6));G=np.minimum(np.minimum(G,np.roll(G,1)),np.roll(G,-1))
for i in range(1,len(G)):G[i]=min(G[i],G[i-1]+.02)
x*=np.interp(np.arange(N),np.arange(len(G))*w+w/2,G)[:,None];x=np.clip(x,-.95,.95)
w=wave.open('mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes());print(k,'sounds',G.min())
r=lambda q,a,b:round(float(np.sqrt((q[int(a*SR):int(b*SR)]**2).mean())),3)
for a,b in((0,4),(4,5),(5,9.3),(11,22),(23,30),(30,34),(38,45),(49,54),(55,58),(58,63)):print(a,b,'music',r(m*.62,a,b),'fx',r(fx,a,b))
