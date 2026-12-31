# The Dragon Drool ad, in the style of the Grape Escape one: checks, a slanted white field, big letters, and Blaze.
# python3 tools/drool_ad.py pal.bin SIZE (from build/host adpal Blaze and build/ras) -> tools/art/drool_ad.png, drool_word.png, drool_cool.png
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
N=int(sys.argv[2]); d=np.fromfile(sys.argv[1],np.float32)[:N*N*4]; rgb,a=d[:N*N*3].reshape(N,N,3),d[N*N*3:].reshape(N,N); P=Image.fromarray((np.dstack((rgb/np.maximum(a,1e-3)[...,None],a)).clip(0,1)*255).astype('u1'),'RGBA'); P=P.crop(P.getbbox())
Q=3; W,H=852*Q,479*Q; im=Image.new('RGB',(W,H),(255,255,255)); D=ImageDraw.Draw(im); c=64*Q; O_=(226,74,34)
for y in range(-1,9):
    for x in range(-1,15):
        if (x+y)%2: D.rectangle((x*c-8*Q,y*c+5*Q,x*c+c-8*Q-1,y*c+c+5*Q-1),fill=O_)
D.polygon([(0,178*Q),(720*Q,0),(W,0),(W,268*Q),(0,470*Q)],fill=(255,255,255)); D.line([(0,178*Q),(720*Q,0)],fill=(40,10,6),width=Q); D.line([(0,470*Q),(W,268*Q)],fill=(40,10,6),width=Q)
F=lambda s:ImageFont.truetype('tools/art/LuckiestGuy.ttf',s)
def letters(t,size,stroke,wob): # one by one, each a bit off, like letters cut out by hand
    R=np.random.RandomState(3); f=F(size); z=Image.new('L',(int(f.getlength(t)*1.1)+size,size*2),0); m=z.copy(); x=size//2
    for ch in t:
        g=Image.new('L',(size*2,size*2),0); ImageDraw.Draw(g).text((size//2,size//2),ch,font=f,fill=255); g=g.rotate(R.uniform(-wob,wob),resample=Image.BICUBIC,center=(size,size)); dy=int(R.uniform(-1,1)*size*.03); z.paste(255,(x-size//2,dy),g); x+=int(f.getlength(ch)*1.0+stroke*.55)
    o=np.array(z.filter(ImageFilter.GaussianBlur(stroke*.55))) if stroke else np.array(z); o=np.clip((o.astype(float)-14)*6,0,255) if stroke else o.astype(float); return np.array(z).astype(float),o
def word(t,size,stroke,top,bot,line):
    z,o=letters(t,size,stroke,2.5); h,w=z.shape; ys=np.where(z.max(1)>0)[0]; g=np.clip((np.arange(h)-ys[0])/(ys[-1]-ys[0]),0,1)[:,None,None]; side=np.linspace(.0,.35,w)[None,:,None]; g=np.clip(g-side+.12,0,1); fill=np.array(top)*(1-g)+np.array(bot)*g; k=(z/255.)[...,None]
    r=Image.fromarray(np.dstack((np.array(line)*(1-k)+fill*k,np.maximum(z,o))).clip(0,255).astype('u1'),'RGBA'); return r.crop(r.getbbox())
big=word('DRAGON DROOL',104*Q,34,(255,222,96),(240,112,36),(178,26,20)); small=word('TURN IT UP WITH',58*Q,0,(40,10,6),(40,10,6),(40,10,6))
big.save('tools/art/drool_word.png'); small.save('tools/art/drool_cool.png')
def put(z,cx,cy,w): z=z.resize((int(w*Q),int(z.height*w*Q/z.width)),Image.LANCZOS).rotate(14.6,expand=True,resample=Image.BICUBIC); im.paste(z,(int(cx*Q-z.width/2),int(cy*Q-z.height/2)),z)
put(big,562,218,556); put(small,520,130,365)
s=H*1.22/P.height; P=P.resize((int(P.width*s),int(P.height*s)),Image.LANCZOS); im.paste(P,(int(18*Q),int(12*Q)),P)
im.resize((1704,958),Image.LANCZOS).save('tools/art/drool_ad.png')
