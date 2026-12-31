# Draws every texture for PAL SPORTS from scratch. Output: raw RGBA with a small header.
import os
import numpy as np, struct, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R=np.random.RandomState(7); OUT=sys.argv[1]; F=sys.argv[2]
def font(s,w=700):
    f=ImageFont.truetype(F,s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
def save(n,im):
    im=im.convert('RGBA'); open(f'{OUT}/{n}.tex','wb').write(struct.pack('<HH',*im.size)+im.tobytes()); im.save(f'{OUT}/../build/{n}.png')
def noise(n,octs=4):
    a=np.zeros((n,n))
    for o in range(octs):
        k=4<<o; g=R.rand(k,k); g=np.pad(g,((0,1),(0,1)),mode='wrap')
        t=np.linspace(0,k,n,endpoint=False); i=t.astype(int); f=t-i; f=f*f*(3-2*f)
        r=g[i][:,i]*(1-f)[:,None]*(1-f)+g[i+1][:,i]*f[:,None]*(1-f)+g[i][:,i+1]*(1-f)[:,None]*f+g[i+1][:,i+1]*f[:,None]*f
        a+=r/(2**o)
    a-=a.min(); return a/a.max()
def base(c,amt,n=128):
    k=1+amt*(noise(n)-.5)*2+ (R.rand(n,n)-.5)*amt*.5
    return Image.fromarray(np.clip(np.array(c)[None,None]*k[...,None],0,255).astype('uint8'))
# --- the PAL sheets: camo, faces, eyebrows, beards, font
n=sum(np.roll(noise(64,3),(k*17,k*29),(0,1))*(1 if k%2 else .7) for k in range(3)); q=np.quantile(n,(.3,.55,.82)); g=np.full((64,64),232.); g[n<q[1]]=184; g[n<q[0]]=132; g[n>q[2]]=255
save('camo',Image.fromarray(np.repeat(g[...,None],3,2).astype('uint8')))
# soft round blob for smoke, shadows and flashes
y,x=np.mgrid[0:64,0:64]; r=np.hypot(x-31.5,y-31.5)/31.5; a=np.clip(1-r,0,1); a=a*a*(3-2*a)
b=np.full((64,64,4),255,'uint8'); b[...,3]=(a*255).astype('uint8'); save('blob',Image.fromarray(b))
# FACES 512x256. top: 8 eye styles (128x64); below: 8 mouths (64x64)
Q=4; im=Image.new('RGBA',(512*Q,512*Q),(0,0,0,0)); d=ImageDraw.Draw(im)
INK=(44,34,48,255); W=(255,255,255,255)
def E(cx,cy,rx,ry,**k): d.ellipse([(cx-rx)*Q,(cy-ry)*Q,(cx+rx)*Q,(cy+ry)*Q],**k)
def A(cx,cy,rx,ry,s,e,w,f=INK): d.arc([(cx-rx)*Q,(cy-ry)*Q,(cx+rx)*Q,(cy+ry)*Q],s,e,fill=f,width=int(w*Q))
def L(p,w,f=INK): d.line([(a*Q,b*Q) for a,b in p],fill=f,width=int(w*Q),joint='curve')
def P(p,f): d.polygon([(a*Q,b*Q) for a,b in p],fill=f)
# eyes: plain black circles only. Styles differ in size, spacing and brows. (x is squeezed so they are round on the head)
BLK=(18,16,20,255)
#      radius gap  brow: inner outer height width (None = no brow)
EY=[(12,25,(1,2,24,8.5)),(10,23,(0,3,23,8)),(14.5,27,(0,2,27,8.5)),(12,26,(5,-4,25,11)),(11,29,(-3,4,24,8.5)),(13.5,24,(0,1,25,6.5)),(11.5,26,(0,0,24,13)),(14,26,(0,2,27,8)),(13.5,24,(0,1,25,8.5))]
for i,(r,g,b) in enumerate(EY):
    ox,oy=(i%4)*128,(i//4)*64
    for s in (-1,1):
        cx,cy=ox+64+s*g,oy+42
        if i in (5,7,8): # the three styles with whites: wide and low, never round
            w,h=16,9.5; top=[(cx+w*math.cos(t),cy-h*math.sin(t)) for t in np.linspace(math.pi,0,17)]; bot=[(cx+w*math.cos(t),cy+h*.72*math.sin(t)) for t in np.linspace(0,math.pi,17)]
            if i==5: P([(x,y+6.5) for x,y in bot]+[(cx-w,cy-1),(cx+w,cy-1)],(70,48,56,150)) # dark underneath
            P(top+bot,W); E(cx-s*1,cy-1,7.2,8.2,fill=BLK)
            L(top,6.5 if i==7 else 4,BLK)
            if i==8: L(bot,2,BLK) # same eye, no bags
            if i==5: L(bot,2,BLK)
            if i==7:
                L([(cx+s*13,cy-5),(cx+s*21,cy-11)],3.5,BLK); L([(cx+s*15,cy-1),(cx+s*22,cy-5)],3.5,BLK); L([(cx+s*8,cy-9),(cx+s*13,cy-15)],3,BLK)
        else: # the wide eye's lid and pupil, without the white, the lashes and the color
            k=r/12.2; w,h=16.5*k,9.8*k; E(cx-s*.8,cy+.3,8.6*k,10.2*k,fill=BLK); top=[(cx+w*math.cos(t),cy-h*math.sin(t)) for t in np.linspace(math.pi,0,17)]
            d.polygon([(x*Q,y*Q) for x,y in top[::1]]+[((cx+w)*Q,(cy-h-6)*Q),((cx-w)*Q,(cy-h-6)*Q)],fill=(0,0,0,0)); L(top,6.6,BLK)
        if 0: L([(cx-s*14,cy-b[2]+b[0]),(cx,cy-b[2]+(b[0]+b[1])/2-1.5),(cx+s*14,cy-b[2]+b[1])],b[3])
# seven more pairs of eyes for blinking and expressions: closed, happy, wink, squeezed, wide, crossed out, sleepy
for i in range(9,16):
    ox,oy=(i%4)*128,(i//4)*64
    for s in (-1,1):
        cx,cy=ox+64+s*25,oy+42
        if i==9 or (i==11 and s>0): A(cx,cy-7,16,13,12,168,6,BLK); [L([(cx+s*a,cy+b),(cx+s*(a+4),cy+b+5)],3.4,BLK) for a,b in ((10,.5),(5,4.5))]
        elif i==10: A(cx,cy+7,13,14,200,340,5,BLK)
        elif i==11: E(cx,cy,10.5,12,fill=BLK)
        elif i==12: L([(cx+s*11,cy-10),(cx-s*8,cy),(cx+s*11,cy+10)],5,BLK)
        elif i==13: E(cx,cy-1,14.5,17,fill=BLK)
        elif i==14: L([(cx-10,cy-10),(cx+10,cy+10)],5,BLK); L([(cx-10,cy+10),(cx+10,cy-10)],5,BLK)
        elif i==15: d.pieslice([(cx-10.5)*Q,(cy-12)*Q,(cx+10.5)*Q,(cy+12)*Q],0,180,fill=BLK); L([(cx-14,cy),(cx+14,cy)],4.5,BLK)
IN=(16,12,16,255)
# three rows of the same 8 mouths: plain, creases at the mouth corners, cheek lines further out
ENDS=[(-12.7,-2.5,12.7,-2.5),(-16,-5,16,-5),(-13.8,0,13.8,0),(-14,-5,14,-5),(-8.7,3.5,11.6,-3),(-17,-5,17,-5),(-13,1,13,1),(-12,3,12,3)]
for n in range(24):
    i=n%8; row=n//8; cx,cy=i*64+32,(256,320,448)[row]+30
    if row==1:
        x0,y0,x1,y1=ENDS[i]
        hh=8
        if i in (1,3,5): y0-=3; y1-=3; hh=5.5 # open mouths get shorter creases
        d.arc([(cx+x0-10)*Q,(cy+y0-hh)*Q,(cx+x0+1)*Q,(cy+y0+hh)*Q],-68,68,fill=INK,width=int(3.5*Q)); d.arc([(cx+x1-1)*Q,(cy+y1-hh)*Q,(cx+x1+10)*Q,(cy+y1+hh)*Q],112,248,fill=INK,width=int(3.5*Q))
    if row==2:
        for s in (-1,1): d.arc([(cx+s*21-6)*Q,(cy-14)*Q,(cx+s*21+6)*Q,(cy+8)*Q],-65 if s>0 else 115,65 if s>0 else 245,fill=INK,width=3*Q)
    if i==0: A(cx,cy-8,14,13,25,155,4)
    def bowl(r,f,o=None,w=0): d.pieslice([(cx-r)*Q,(cy-6-r)*Q,(cx+r)*Q,(cy-6+r)*Q],0,180,fill=f,outline=o,width=int(w*Q))
    if i==1: # open, with the top teeth as one plain white band
        bowl(16,IN); d.rounded_rectangle([(cx-10)*Q,(cy-4)*Q,(cx+10)*Q,(cy+1)*Q],radius=2*Q,fill=W); bowl(16,None,INK,3)
    if i==2: A(cx,cy-20,24,24,55,125,4)
    if i==3: bowl(14,IN,INK,3)
    if i==4: A(cx-4,cy-10,18,14,30,105,4)
    if i==5: # a grin: one white shape with black all round it
        bowl(17,IN,INK,3); d.pieslice([(cx-10)*Q,(cy-13)*Q,(cx+10)*Q,(cy+7)*Q],0,180,fill=W)
    if i==6: L([(cx-13,cy+1),(cx+13,cy+1)],4)
    if i==7: A(cx,cy+22,24,22,240,300,4)
# noses: open pen lines, so the face colour shows through
N=(70,44,46,235)
for i in range(8):
    cx,cy=i*64+32,384+32
    if i==0: A(cx,cy,9,9,15,165,4,N)
    if i==1: A(cx,cy-3,13,11,30,150,4,N)
    if i==2: L([(cx+2,cy-15),(cx-9,cy+7),(cx+5,cy+9)],4,N)
    if i==3: L([(cx-3,cy-9),(cx+7,cy+6),(cx-5,cy+8)],4,N)
    if i==4: L([(cx-9,cy+3),(cx,cy+9),(cx+9,cy+3)],4,N)
    if i==5: A(cx,cy+2,5.5,6,10,170,4,N)
    if i==6: L([(cx-6,cy-14),(cx-7,cy+4)],4,N); A(cx,cy+3,7,7,0,180,4,N); L([(cx+7,cy+4),(cx+6,cy-2)],4,N)
    if i==7: L([(cx,cy-13),(cx,cy+7),(cx+8,cy+8)],4,N)
# second face sheet, all white so the game can colour it: iris rings (white eyes only), eyebrows, then frowning mouths in ink
ir=Image.new('RGBA',(512*Q,512*Q),(255,255,255,0)); keep,d=d,ImageDraw.Draw(ir)
for i in (5,7,8):
    ox,oy=(i%4)*128,(i//4)*64; g=EY[i][1]
    for s in (-1,1):
        cx,cy=ox+64+s*g-s,oy+41; r=8.2; k=.87
        for q,f in ((.74,W),(.42,(255,255,255,0))): d.ellipse([(cx-r*q*k)*Q,(cy-r*q)*Q,(cx+r*q*k)*Q,(cy+r*q)*Q],fill=f)
BR=[(1,2,9),(0,5,8),(0,0,14),(6,-4,11),(-4,5,8.5),(1,2,5),(8,-5,15)] # inner, outer, width; the eighth style is no eyebrows
for i,(a_,b_,w) in enumerate(BR):
    ox,oy=(i%4)*128,192+(i//4)*64
    for s in (-1,1): cx,cy=ox+64+s*25,oy+18; L([(cx-s*14,cy+a_),(cx,cy+(a_+b_)/2-(3 if i==1 else 1.5)),(cx+s*14,cy+b_)],w,W)
FE=[(-14.5,7,14.5,7),(-18,7.5,18,7.5),(-14,8,14,8),(-10.7,4,15.6,1.5)]
for n in range(12):
    i=n%4; row=n//4; c=n; cx,cy=(c%8)*64+32,320+(c//8)*64+30
    if row==1:
        x0,y0,x1,y1=FE[i]
        d.arc([(cx+x0-10)*Q,(cy+y0-7)*Q,(cx+x0+1)*Q,(cy+y0+7)*Q],-68,68,fill=INK,width=int(3.5*Q)); d.arc([(cx+x1-1)*Q,(cy+y1-7)*Q,(cx+x1+10)*Q,(cy+y1+7)*Q],112,248,fill=INK,width=int(3.5*Q))
    if row==2:
        for s in (-1,1): d.arc([(cx+s*23-6)*Q,(cy-10)*Q,(cx+s*23+6)*Q,(cy+14)*Q],-65 if s>0 else 115,65 if s>0 else 245,fill=INK,width=3*Q)
    if i==0: A(cx,cy+14,16,16,205,335,4.5)
    if i==1: A(cx,cy+18,22,18,215,325,5)
    if i==2: d.pieslice([(cx-14)*Q,(cy-6)*Q,(cx+14)*Q,(cy+22)*Q],180,360,fill=IN,outline=INK,width=3*Q); d.rounded_rectangle([(cx-8)*Q,(cy+1)*Q,(cx+8)*Q,(cy+5)*Q],radius=2*Q,fill=W)
    if i==3: A(cx+4,cy+12,18,14,215,310,4.5)
# round open mouths for talking, and more expressions: cells 12 to 23
TG=(214,92,96,255)
for n in range(12,24):
    cx,cy=(n%8)*64+32,320+(n//8)*64+30
    if n==12: E(cx,cy,7,7,fill=IN)
    if n==13: E(cx,cy,11,11,fill=IN)
    if n==14: E(cx,cy+2,15,15.5,fill=IN); d.chord([(cx-10)*Q,(cy+5)*Q,(cx+10)*Q,(cy+25)*Q],205,335,fill=TG)
    if n==15: E(cx,cy,15,8.5,fill=IN)
    if n==16: E(cx,cy+3,10.5,17,fill=IN)
    if n==17: d.pieslice([(cx-15)*Q,(cy-20)*Q,(cx+15)*Q,(cy+10)*Q],0,180,fill=IN); d.rounded_rectangle([(cx-7)*Q,(cy+2)*Q,(cx+7)*Q,(cy+19)*Q],radius=7*Q,fill=TG); L([(cx,cy+5),(cx,cy+13)],1.8,(170,60,70,255))
    if n==18: d.rounded_rectangle([(cx-16)*Q,(cy-8)*Q,(cx+16)*Q,(cy+8)*Q],radius=7*Q,fill=IN); d.rounded_rectangle([(cx-12)*Q,(cy-4.5)*Q,(cx+12)*Q,(cy+4.5)*Q],radius=4*Q,fill=W)
    if n==19: A(cx-2,cy-14,22,18,25,95,5); A(cx+17,cy-7,5,7,150,330,3)
    if n==20: E(cx,cy,5.5,6.5,fill=(196,76,92,255)); E(cx,cy,2,2.6,fill=IN)
    if n==21: L([(cx-15+i,cy+3.4*math.sin(i*.63)) for i in range(31)],4.5)
    if n==22: d.pieslice([(cx-19)*Q,(cy-28)*Q,(cx+19)*Q,(cy+20)*Q],0,180,fill=IN); d.chord([(cx-10)*Q,(cy+7)*Q,(cx+10)*Q,(cy+27)*Q],200,340,fill=TG)
    if n==23: A(cx,cy+16,10,15,215,325,6)
# a blink as a flat line: cell 1
for s in (-1,1): d.rounded_rectangle([(192+s*25-15)*Q,(42-3)*Q,(192+s*25+15)*Q,(42+3)*Q],3*Q,fill=W)
# one blind eye, all white, over the right eye of the ninth style: cell (3,4); the scar that goes with it: cell (3,0); crooked teeth: x 256
cx,cy=384+64+EY[8][1]-1,256+41
d.ellipse([(cx-8.6)*Q,(cy-9.8)*Q,(cx+8.6)*Q,(cy+9.8)*Q],fill=W); d.ellipse([(cx-7.0)*Q,(cy-8.0)*Q,(cx+7.0)*Q,(cy+8.0)*Q],fill=(206,214,222,255)); d.ellipse([(cx-5.6)*Q,(cy-6.5)*Q,(cx+5.6)*Q,(cy+6.5)*Q],fill=(244,247,250,255)); d.ellipse([(cx-2.4)*Q,(cy-2.8)*Q,(cx+2.4)*Q,(cy+2.8)*Q],fill=(222,228,234,255))
cx,cy=384+64+EY[8][1],36; SC=(150,58,58,255)
for a_,b_ in (((13,-34),(6,-13)),((-2,12),(-9,27))): L([(cx+a_[0],cy+a_[1]),(cx+b_[0],cy+b_[1])],5.6,SC)
for x_,y_ in ((11,-28),(8,-20),(-5,20)): L([(cx+x_-5.5,cy+y_-1.5),(cx+x_+5.5,cy+y_+1.5)],3.0,SC)
cx,cy=288,30
d.rounded_rectangle([(cx-19)*Q,(cy-8)*Q,(cx+19)*Q,(cy+12)*Q],radius=8*Q,fill=IN)
for x_,y_,w_,h_,t_ in ((-13,-7,7,9,-.20),(-5,-7,8,12,.16),(4,-7,6,7,-.10),(12,-7,7,11,.26),(-9,11,7,-8,.22),(0,11,6,-6,-.25),(8,11,7,-9,.12)): d.polygon([((cx+x_-w_/2)*Q,(cy+y_)*Q),((cx+x_+w_/2)*Q,(cy+y_)*Q),((cx+x_+w_*.40+h_*t_)*Q,(cy+y_+h_)*Q),((cx+x_-w_*.40+h_*t_)*Q,(cy+y_+h_*.9)*Q)],fill=(250,238,196,255))
# lids: white shapes that the game gives the color of the skin
for s in (-1,1): d.ellipse([(64+s*25-17)*Q,(42-13)*Q,(64+s*25+17)*Q,(42+13)*Q],fill=W)
# lips: grey shapes that take the color of the lipstick, in the free cells right of the ninth eye; the sixth cell is teeth
def lips(k,ox,oy=128):
    cx,cy=ox+32,oy+32; N=40
    w,up,lo,bow,cur,gap,sk={0:(18.5,8.2,10.6,3.4,0,0,0),1:(21,6.8,9.4,2.6,6.5,0,0),2:(12.5,9.4,10.8,4.0,-1.5,0,0),3:(21,5.6,8.4,2.2,7.5,8.5,0),4:(19,6.8,9.4,2.6,3.0,0,5.0)}[k]
    X=[-w+2*w*i/N for i in range(N+1)]; mid=lambda x:-cur*(x/w)**2+cur*.35-sk*(x/w)
    top=[(cx+x,cy+mid(x)-up*(1-abs(x/w)**2.2)+bow*math.exp(-(x/(w*.20))**2)) for x in X]; bot=[(cx+x,cy+mid(x)+gap*(1-(x/w)**2)+lo*(1-abs(x/w)**2.4)) for x in X]
    d.polygon([(x*Q,y*Q) for x,y in top+bot[::-1]],fill=(255,255,255,255)); d.line([(x*Q,y*Q) for x,y in top+bot[::-1]+top[:1]],fill=(150,150,150,255),width=int(1.4*Q),joint='curve')
    m0=[(cx+x*.94,cy+mid(x)) for x in X]; m1=[(cx+x*.94,cy+mid(x)+gap*(1-(x/w)**2)) for x in X]
    if gap:
        d.polygon([(x*Q,y*Q) for x,y in m0+m1[::-1]],fill=(16,10,14,255)); ox2=448; d.polygon([((x-ox+ox2)*Q,y*Q) for x,y in m0[6:-6]+[(a,b+min(4.2,max(0,c-b-1))) for (a,b),(_,c) in list(zip(m0,m1))[6:-6]][::-1]],fill=W)
    else: L(m0,2.6,(70,60,66,255))
    if k!=3: d.ellipse([(cx-w*.42)*Q,(cy+mid(0)+gap+lo*.38)*Q,(cx-w*.02)*Q,(cy+mid(0)+gap+lo*.62)*Q],fill=(255,255,255,255))
    a_=[(cx-w*.5,cy+mid(-w*.5)+gap+lo*.52),(cx+w*.5,cy+mid(w*.5)+gap+lo*.52)]
for k in range(5): lips(k,128+64*k)
d=keep; ir=ir.resize((512,512),Image.LANCZOS); a=np.array(ir); m=a[...,3]==0; a[m]=(255,255,255,0); a[320:][m[320:]]=(16,12,16,0); save('iris',Image.fromarray(a))
# facial hair: 8 cells of 128 x 128 laid over the lower face. t is the angle round the head, p the angle up it
def beard():
    n=512; yy,xx=np.mgrid[0:n,0:n]; t=np.abs((xx+.5)/n*2-1)*1.5; p=.15-(yy+.5)/n*1.4; I=np.interp
    hole=(t/.37)**2+((p+.575)/.175)**2<1; cheek=I(t,(0,.3,.5,.85,1.08,1.2),(-.31,-.33,-.42,-.42,-.12,.14)); full=(t<1.33)&(p<cheek)&~hole
    mous=(t<.42)&(p<-.30-.22*t*t)&(p>-.425-.20*t)&(t>.012); ring=((t/.47)**2+((p+.70)/.40)**2<1)&(p<-.33)&~hole
    strap=(t<1.33)&(p<I(t,(0,.5,.9,1.1,1.2),(-.86,-.80,-.55,-.15,.14)))&(p>I(t,(0,.6,1.0,1.33),(-1.25,-1.15,-1.0,-.75)))
    bar=mous|((t>.33)&(t<.45)&(p<-.35)&(p>-.80+.5*np.abs(t-.39))); soul=(t<.09)&(p<-.76)&(p>-1.0+t)
    hair=.80+.20*noise(512,6); at=np.zeros((256,512,4),'uint8'); at[...,:3]=255
    for i,(m,al) in enumerate(((full,.34),(mous,1),(bar,1),(mous|ring,1),(strap,1),(full,1),(mous|soul,1),((t<.37)&(p<-.312-.20*t*t)&(p>-.418-.17*t),1))):
        c=np.zeros((n,n,4)); c[...,:3]=(hair*255)[...,None]; c[...,3]=m*255*al*(1 if al==1 else .6+.8*(R.rand(n,n)>.45))
        q=np.array(Image.fromarray(np.clip(c,0,255).astype('uint8')).resize((128,128),Image.LANCZOS)); q[:1,:,3]=q[-1:,:,3]=q[:,:1,3]=q[:,-1:,3]=0; at[(i//4)*128:(i//4)*128+128,(i%4)*128:(i%4)*128+128]=q
    return Image.fromarray(at)
save('beard',beard())
im=im.resize((512,512),Image.LANCZOS); a=np.array(im); m=a[...,3]==0; a[m]=(44,34,48,0); save('faces',Image.fromarray(a))
# font atlas: two sizes, chars 32..126, plus metrics
at=Image.new('L',(512,256)); d=ImageDraw.Draw(at); met=[]; x=y=1
for size,wt in ((14,600),(28,800)):
    f=font(size,wt); h=int(size*1.3)
    for c in range(32,127):
        w=max(1,math.ceil(f.getlength(chr(c))))
        if x+w+3>511: x=1; y+=h+2
        d.text((x+1,y),chr(c),font=f,fill=255); met.append((x,y,w+2,h,f.getlength(chr(c)))); x+=w+4
    x=1; y+=h+2
assert y<=252,y
d.rectangle((500,248,511,255),fill=255)
a=np.full((256,512,4),255,'uint8'); a[...,3]=np.array(at); save('font',Image.fromarray(a))
open(f'{OUT}/font.met','wb').write(b''.join(struct.pack('<HHHHf',*m) for m in met))

# the letters on the cap that comes with the overalls: 10 x 4 cells, white, so that they take the color of the cap
im=Image.new('RGBA',(512,256),(255,255,255,0)); d=ImageDraw.Draw(im); f=font(62,900)
for i,ch in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!?'):
    b=d.textbbox((0,0),ch,font=f); d.text(((i%10+.5)*51.2-(b[0]+b[2])/2,(i//10+.5)*64-(b[1]+b[3])/2),ch,font=f,fill=(255,255,255,255))
q_=np.asarray(im).copy(); q_[...,:3]=255; save('letters',Image.fromarray(q_))
