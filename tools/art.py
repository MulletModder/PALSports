# HOME Menu picture, icon and sound from the logo
import numpy as np, wave
from PIL import Image, ImageFilter
L=Image.open('tools/logo_src.png').convert('RGB'); bg=L.crop((40,440,680,720)); full=L.crop((100,150,1266,733))
full.resize((256,128),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1,60,2)).convert('RGBA').save('cia/banner.png')
# the icon: both words above each other, cut out of their background by color distance
def cut(box):
    im=L.crop(box); a=np.asarray(im).astype(float); r=a[...,0]; g=a[...,1]; b=a[...,2]
    bgm=(g>225)&(r<160)&(g-r>85)&(g>b+4); from collections import deque
    h,w=bgm.shape; seen=np.zeros((h,w),bool); q=deque([(y,x) for y in range(h) for x in (0,w-1) if bgm[y,x]]+[(y,x) for x in range(w) for y in (0,h-1) if bgm[y,x]])
    for y,x in q: seen[y,x]=True
    while q:
        y,x=q.popleft()
        for v,u in ((y+1,x),(y-1,x),(y,x+1),(y,x-1)):
            if 0<=v<h and 0<=u<w and bgm[v,u] and not seen[v,u]: seen[v,u]=True; q.append((v,u))
    o=im.convert('RGBA'); o.putalpha(Image.fromarray(((~(seen|bgm))*255).astype('u1')).filter(ImageFilter.GaussianBlur(1))); return o
I=Image.open('tools/logo_src.png').convert('RGB').crop((300,440,570,710)).resize((192,192),Image.LANCZOS).convert('RGBA')
p=cut((112,236,474,430)).resize((156,84),Image.LANCZOS); s=cut((474,236,1250,430)).resize((190,72),Image.LANCZOS)
I.alpha_composite(p,(18,14)); I.alpha_composite(s,(1,104)); I.convert('RGB').resize((48,48),Image.LANCZOS).filter(ImageFilter.UnsharpMask(.8,70,2)).save('cia/icon48.png')
SR=22050; o=np.zeros(int(2.6*SR)); R=np.random.RandomState(3)
def put(at,x,v): i=int(at*SR); x=x[:len(o)-i]; o[i:i+len(x)]+=x*v
def bounce(f): u=np.arange(int(.12*SR))/SR; return np.sin(2*np.pi*(f*.55*u+f*.03*np.exp(-u*40)))*np.exp(-u*42)+R.randn(len(u))*np.exp(-u*300)*.25
def note(f,d): u=np.arange(int(d*SR))/SR; return sum(np.sin(2*np.pi*f*k*u)*a for k,a in ((1,1),(2,.4),(3,.22),(4,.1)))*np.minimum(1,u*200)*np.exp(-u*4.2)
for i,t in enumerate((0,.26,.46,.60)): put(t+.02,bounce(230),.9-.12*i)
for t,f in ((.74,523.25),(.88,659.25),(1.02,783.99),(1.18,1046.5)): put(t,note(f,1.2),.34)
for f in (523.25,659.25,783.99): put(1.18,note(f,1.4),.2)
o=np.tanh(o*1.1); o=o/abs(o).max()*.85; o[-2000:]*=np.linspace(1,0,2000)
f=wave.open('cia/banner.wav','wb'); f.setparams((1,2,SR,0,'NONE','')); f.writeframes((o*32767).astype('<i2').tobytes())
b=Image.new('RGB',(800,300)); b.paste(Image.open('cia/banner.png').resize((512,256),0).convert('RGB'),(10,20)); b.paste(Image.open('cia/icon48.png').resize((240,240),0),(540,20)); b.save('/tmp/o.png')
