# Textures for the courts, fields and menus of PAL SPORTS, all drawn here. Usage: tex_env.py romfs font
import os
import numpy as np, struct, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R=np.random.RandomState(11); OUT,F=sys.argv[1:3]
def font(s,w=800):
    f=ImageFont.truetype(F,s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
def save(n,im):
    im=im.convert('RGBA'); open(f'{OUT}/{n}.tex','wb').write(struct.pack('<HH',*im.size)+im.tobytes()); im.save(f'build/{n}.png')
def noise(n,octs=4,k0=4):
    a=np.zeros((n,n))
    for o in range(octs):
        k=k0<<o; g=R.rand(k,k); g=np.pad(g,((0,1),(0,1)),mode='wrap'); t=np.linspace(0,k,n,endpoint=False); i=t.astype(int); f=t-i; f=f*f*(3-2*f)
        a+=(g[i][:,i]*(1-f)[:,None]*(1-f)+g[i+1][:,i]*f[:,None]*(1-f)+g[i][:,i+1]*(1-f)[:,None]*f+g[i+1][:,i+1]*f[:,None]*f)/(2**o)
    a-=a.min(); return a/a.max()
def base(c,amt,n=128,g=.5):
    k=1+amt*(noise(n)-.5)*2+(R.rand(n,n)-.5)*amt*g; return Image.fromarray(np.clip(np.array(c)[None,None]*k[...,None],0,255).astype('uint8'))
save('white',Image.new('RGB',(16,16),(255,255,255)))
# grass is light so that a tint can make it any green; the stripes come from the scene
def turf(n,blades,seed,ground,lo,hi,ln=(7,15)): # blades of grass, drawn big and shrunk, that repeat without a seam
    r=np.random.RandomState(seed); z=3; im=Image.fromarray(np.clip(np.array(ground)[None,None]*(1+.10*(noise(n*z//4)-.5)*2)[...,None],0,255).astype('uint8')).resize((n*z,n*z),Image.BICUBIC); d=ImageDraw.Draw(im)
    for i in range(blades):
        x,y=r.randint(0,n*z,2); l=r.uniform(*ln)*z*.5; a=r.uniform(-.55,.55); t=(i/blades)**.8; v=lo+(hi-lo)*np.clip(t+r.uniform(-.22,.22),0,1); c=(int(v*.97),int(v),int(v*.80)); w=r.uniform(1.1,2.0)*z*.5; dx,dy=np.sin(a)*l,-np.cos(a)*l
        for ox in (-n*z,0,n*z):
            for oy in (-n*z,0,n*z):
                if -40<x+ox<n*z+40 and -60<y+oy<n*z+60: d.polygon([(x+ox-w,y+oy),(x+ox+w,y+oy),(x+ox+dx,y+oy+dy)],fill=c)
    return im.resize((n,n),Image.LANCZOS)
save('grass',turf(256,5200,4,(186,194,164),168,255)); 
g=np.asarray(turf(128,1100,9,(128,128,128),70,215,(8,17)).convert('L')).astype(float); o_=np.zeros((128,128,4),'uint8'); o_[...,:3]=np.where((g>g.mean())[...,None],(236,255,170),(14,54,22)); o_[...,3]=np.clip(np.abs(g-g.mean())*2.6,0,150); save('blades',Image.fromarray(o_))
x_=np.abs((np.arange(64)+.5)/64-.5)*4; o_=np.full((64,64,4),255,'uint8'); o_[...,3]=(np.clip((1.04-x_)/.08,0,1)*255).astype('uint8')[None]; save('line',Image.fromarray(o_))
save('dirt',base((236,226,212),.07,g=1.2)); save('court',base((240,240,240),.025,g=1.5)); save('canvas',base((238,238,242),.03,g=1))
im=base((206,208,212),.06); d=ImageDraw.Draw(im); [d.line((0,y,127,y),fill=(176,178,184),width=2) for y in (0,64)]; [d.line((x,0,x,127),fill=(176,178,184),width=2) for x in (0,64)]; save('concrete',im)
def wood(cols,planks,joints,name):
    im=Image.new('RGB',(128,128)); d=ImageDraw.Draw(im); w=128//planks
    for i in range(planks):
        c=cols[i%len(cols)]; s=R.randint(-7,8); d.rectangle((i*w,0,i*w+w-1,127),fill=tuple(v+s for v in c))
        for k in range(5): x=i*w+R.randint(1,w-1); y=R.randint(0,90); d.line((x,y,x+R.randint(-1,2),y+R.randint(20,60)),fill=tuple(v+s-9 for v in c))
        d.line((i*w,0,i*w,127),fill=tuple(v-26 for v in c))
        for y in joints(i): d.line((i*w,y,i*w+w-1,y),fill=tuple(v-30 for v in c))
    save(name,im)
wood([(232,190,132),(226,182,122),(238,198,142)],8,lambda i:[],'lane'); wood([(222,168,104),(214,158,94),(230,178,114),(218,164,100)],8,lambda i:[(i*47)%128,(i*47+64)%128],'parquet')
# faces of the crowd: 15 cells of 64 x 64 that the vertex colors tint with a skin, the last cell stays white for bodies and hair
Q=4; im=Image.new('RGB',(256*Q,256*Q),(255,255,255)); d=ImageDraw.Draw(im); K=(30,22,24); MT=(26,20,22); NS=(176,150,140)
#      eyes: o dot, ^ happy, - closed, w wide, z sleepy | brows: n none, f flat, a angry, u up | mouth | extra
FC=['o f smile .','o u grin .','o a flat .','^ u grin .','w u oh .','^ f shout .','o a frown .','o u shout glasses','z f smirk .','^ n grin glasses','w u shout .','o f flat beard','o f smile mustache','- f gentle .','o f smile shades']
for i,row in enumerate(FC):
    ey,bw,mo,ex=row.split(); ox,oy=(i%4)*64*Q,(i//4)*64*Q; e=lambda x,y,rx,ry,c=K:d.ellipse((ox+(x-rx)*Q,oy+(y-ry)*Q,ox+(x+rx)*Q,oy+(y+ry)*Q),fill=c); cv=lambda x,y,w,h,a0,a1,t,c=K:d.arc((ox+(x-w)*Q,oy+(y-h)*Q,ox+(x+w)*Q,oy+(y+h)*Q),a0,a1,fill=c,width=int(t*Q)); ln=lambda x0,y0,x1,y1,t,c=K:d.line((ox+x0*Q,oy+y0*Q,ox+x1*Q,oy+y1*Q),fill=c,width=int(t*Q))
    if ex=='beard': d.pieslice((ox+12*Q,oy+26*Q,ox+52*Q,oy+64*Q),0,180,fill=(96,72,66)); e(32,47,9,6,(255,255,255))
    for q in (-1,1):
        x=32+q*12
        if ey=='^': cv(x,29,6.5,7.5,195,345,3.6)
        elif ey=='-': cv(x,23,6.2,6,20,160,3.2)
        elif ey=='w': e(x,26,6.4,7.4); e(x,26,4.4,5.4,(255,255,255)); e(x,27,2.8,3.4)
        elif ey=='z': e(x,28,5.0,4.2); ln(x-6.5,24.4,x+6.5,24.4,3)
        else: e(x,26,4.7,6.3)
        y=13
        if bw=='f': ln(x-6,y+1,x+6,y+1,3.0)
        if bw=='a': ln(x-q*6,y+4,x+q*6,y-1,3.4)
        if bw=='u': cv(x,y+4,7,6,205,335,3.0)
        if ex=='glasses': cv(x,26,9.5,9.5,0,360,2.4,(60,60,76))
        if ex=='shades': d.rounded_rectangle((ox+(x-10)*Q,oy+18*Q,ox+(x+10)*Q,oy+33*Q),5*Q,fill=(36,36,48))
    if ex in ('glasses','shades'): ln(29,24,35,24,2.4,(60,60,76))
    cv(32,33,4.2,4.4,20,160,2.6,NS)
    if mo=='smile': cv(32,39,9.5,9,25,155,3.2)
    if mo=='gentle': cv(32,42,6,5,20,160,3)
    if mo=='smirk': cv(35,41,7,6,10,130,3.2)
    if mo=='grin': d.pieslice((ox+20*Q,oy+30*Q,ox+44*Q,oy+56*Q),0,180,fill=MT); d.rectangle((ox+22*Q,oy+43*Q,ox+42*Q,oy+46*Q),fill=(255,255,255))
    if mo=='flat': ln(26,46,38,46,3.2)
    if mo=='frown': cv(32,53,8.5,8,210,330,3.2)
    if mo=='oh': e(32,48,4.6,5.8,MT)
    if mo=='shout': e(32,48,8.4,8.6,MT); ln(27,44.6,37,44.6,2.6,(255,255,255))
    if ex=='mustache': d.pieslice((ox+20*Q,oy+38*Q,ox+44*Q,oy+50*Q),180,360,fill=(70,52,46))
save('crowd',im.resize((256,256),Image.LANCZOS))
# advertising boards for things that do not exist
im=Image.new('RGB',(256,512)); d=ImageDraw.Draw(im)
for i,(t,bg,fg,s) in enumerate((('PAL COLA',(214,52,52),(255,255,255),40),('BIG TOE SHOES',(36,84,180),(255,220,80),30),('SOCKS!  SOCKS!',(250,196,52),(40,40,60),31),('PICKLE BANK',(40,150,96),(255,255,255),34))):
    d.rectangle((0,i*64,255,i*64+63),fill=bg); d.rectangle((0,i*64,255,i*64+3),fill=(255,255,255)); d.rectangle((0,i*64+60,255,i*64+63),fill=(255,255,255)); d.text((128,i*64+32),t,font=font(s,900),fill=fg,anchor='mm')
K=Image.open('tools/art/kernel_ad.png').convert('RGB') # the Kernel: a strip (row 4) and the whole picture (the lowest quarter)
def words(x0,y0,x1,y1): return K.crop((x0,y0,x1,y1))
st=Image.new('RGB',(1024,256)); st.paste(K.crop((0,0,1020,640)).resize((408,256),Image.LANCZOS),(0,0)); ch=K.crop((880,0,1180,640)).resize((120,256),Image.LANCZOS)
for x in range(4): st.paste(K.crop((980,0,1344,364)).resize((256,256),Image.LANCZOS),(360+x*256,0)) if x<3 else 0
st.paste(K.crop((0,0,980,640)).resize((392,256),Image.LANCZOS),(0,0)); sd=ImageDraw.Draw(st); f_=ImageFont.truetype('tools/Rubik.ttf',72)
try: f_.set_variation_by_axes([900])
except Exception: pass
sd.multiline_text((704,128),"IT'S\nCLUCKIN' GOOD!",font=f_,fill=(214,60,64),stroke_width=9,stroke_fill=(255,255,255),anchor='mm',align='center',spacing=-6)
im.paste(st.resize((256,64),Image.LANCZOS),(0,256))
# Grape Escape: the lettering of the picture, set straight, for a strip (row 5) and for the visor; and the whole picture in a texture of its own
G=Image.open('tools/art/grape_ad.png').convert('RGB'); GB=G.resize((G.width*3,G.height*3),Image.LANCZOS); A_=-14.6; RT=GB.rotate(A_,resample=Image.BICUBIC,expand=True,fillcolor=(255,255,255))
def rpt(x,y): c,s=math.cos(math.radians(A_)),math.sin(math.radians(A_)); x,y=x*3-GB.width/2,y*3-GB.height/2; return x*c+y*s+RT.width/2,-x*s+y*c+RT.height/2
def cut(corners): # a straight box around a part of the picture, everything but the white ground
    P=[rpt(*p) for p in corners]; b=RT.crop((int(min(p[0] for p in P)),int(min(p[1] for p in P)),int(max(p[0] for p in P)),int(max(p[1] for p in P)))); m=b.convert('RGB'); 
    for q in ((0,0),(b.width-1,0),(0,b.height-1),(b.width-1,b.height-1)): ImageDraw.floodfill(m,q,(0,255,0),thresh=40)
    t=np.array(m).astype(int); al=~((t[...,0]<30)&(t[...,1]>225)&(t[...,2]<30)); return Image.fromarray(np.dstack((np.array(b),al*255)).astype('uint8'),'RGBA')
def clean(z): t=np.array(z).astype(int); bad=(t[...,2]<t[...,0]-10); t[...,3]=np.where(np.array(Image.fromarray((bad*255).astype('uint8')).filter(ImageFilter.MaxFilter(9)))>0,0,t[...,3]); z=Image.fromarray(t.astype('uint8'),'RGBA'); return z.crop(z.getbbox())
word=clean(cut(((268,250),(822,96),(822,215),(292,330)))); # the face covers a corner of the G: it is drawn again underneath, with the colors of the rest
pd=10; w2=Image.new('RGBA',(word.width+pd,word.height),(0,0,0,0)); ys,xs=np.mgrid[0:word.height,0:word.width+pd].astype(float); q=np.array(word);
el=lambda rx,ry: np.clip((1-np.hypot((xs-112)/rx,(ys-136)/ry))*rx+.5,0,1)*(xs<118); g_=ys/word.height; fill=np.stack([np.interp(g_,(0,1),v) for v in ((212,172),(164,98),(232,208))],-1); o_=el(110,136); i_=el(95,120)[...,None]
u_=np.array((156,58,192.))*(1-i_)+fill*i_; w2=Image.fromarray(np.dstack((u_,o_*255)).astype('uint8'),'RGBA'); w2.alpha_composite(word,(pd,0)); word=w2
cool=cut(((340,150),(700,56),(700,118),(352,200))); word.save('/tmp/ga/word.png'); cool.save('/tmp/ga/cool.png')
def halo(z,w,col=(255,255,255)): a_=Image.new('L',(z.width+4*w,z.height+4*w),0); a_.paste(z.getchannel('A'),(2*w,2*w)); a2=a_.filter(ImageFilter.MaxFilter(2*w+1)); o_=Image.new('RGBA',a_.size,col+(0,)); o_.putalpha(a2); o_.alpha_composite(z,(2*w,2*w)); return o_
gs=Image.new('RGB',(1024,256),(255,255,255)); gd=ImageDraw.Draw(gs)
for x in range(16):
    for y in range(4):
        if (x+y)%2: gd.rectangle((x*64,y*64,x*64+63,y*64+63),fill=(156,58,192))
gd.polygon([(210,0),(1010,0),(960,256),(160,256)],fill=(255,255,255)); gs.paste(G.crop((40,12,352,302)).resize((275,256),Image.LANCZOS),(0,0)); gd.polygon([(274,0),(290,0),(290,256),(274,256)],fill=(255,255,255)); q=np.array(gs); z=q[185:,195:290].astype(int); z[(z[...,2]>z[...,1]+14)&(z[...,2]>=z[...,0]-4)]=255; q[185:,195:290]=z; gs=Image.fromarray(q); gd=ImageDraw.Draw(gs)
z=word.resize((680,int(word.height*680/word.width)),Image.LANCZOS); gs.paste(z,(284,236-z.height),z); z=cool.resize((400,int(cool.height*400/cool.width)),Image.LANCZOS); gs.paste(z,(420,34),z)
im.paste(gs.resize((256,64),Image.LANCZOS),(0,320))
# Dragon Drool (tools/drool_ad.py): the same three things, strip in row 6
DA=Image.open('tools/art/drool_ad.png').convert('RGB'); dw=Image.open('tools/art/drool_word.png').convert('RGBA'); dc=Image.open('tools/art/drool_cool.png').convert('RGBA')
ds=Image.new('RGB',(1024,256),(255,255,255)); dd=ImageDraw.Draw(ds)
for x in range(16):
    for y in range(4):
        if (x+y)%2: dd.rectangle((x*64,y*64,x*64+63,y*64+63),fill=(226,74,34))
dd.polygon([(210,0),(1010,0),(960,256),(160,256)],fill=(255,255,255)); ds.paste(DA.crop((30,20,530,486)).resize((275,256),Image.LANCZOS),(0,0))
z=dw.resize((690,int(dw.height*690/dw.width)),Image.LANCZOS); ds.paste(z,(286,240-z.height),z); z=dc.resize((430,int(dc.height*430/dc.width)),Image.LANCZOS); ds.paste(z,(420,34),z)
im.paste(ds.resize((256,64),Image.LANCZOS),(0,384)); im.save('/tmp/ads.png'); save('ads',im)
# posters and the two logos for the hats: 0 Grape Escape, 128 and 192 the logos, 256 Dragon Drool, 384 the Kernel
gt=Image.new('RGBA',(256,512),(255,255,255,0))
for P_,y in ((G,0),(DA,256),(K,384)): gt.paste(P_.resize((256,128),Image.LANCZOS),(0,y))
for w_,y in ((word,160),(dw,224)):
    z=halo(w_,14); f_=min(250/z.width,62/z.height); z=z.resize((int(z.width*f_),int(z.height*f_)),Image.LANCZOS); gt.alpha_composite(z,(128-z.width//2,y-z.height//2))
gt.save('/tmp/ga/gt.png'); save('grape',gt)
# net mesh with holes
a=np.zeros((64,64,4),'uint8'); a[...,:3]=255; a[:,:,3]=0
for k in range(0,64,8): a[k:k+2,:,3]=205; a[:,k:k+2,3]=205
save('net',Image.fromarray(a))
# basketball: warm leather with dark seams
im=base((226,112,44),.08,128); im=im.resize((128,64)); d=ImageDraw.Draw(im); K=(46,28,22)
for x in (0,64,127): d.line((x,0,x,63),fill=K,width=2)
d.line((0,32,127,32),fill=K,width=2)
for c in (32,96): d.line([(c+20*math.cos(t)*1.0,32+26*math.sin(t)) for t in np.linspace(0,2*math.pi,40)],fill=K,width=2)
save('bball',im)
# uniforms: 16 cells of 64 x 128, white with alpha. The front of the shirt is the middle of a cell, the back is its edges
A=np.zeros((512,512,4),'uint8'); A[...,:3]=255
def cell(k,fn):
    m=Image.new('L',(64*Q,128*Q),0); fn(ImageDraw.Draw(m)); m=np.array(m.resize((128,128),Image.LANCZOS)); y,x=(k//4)*128,(k%4)*128; A[y:y+128,x:x+128,3]=m
r=lambda d,x0,y0,x1,y1,f=255:d.rectangle((x0*Q,y0*Q,x1*Q,y1*Q),fill=f)
pg=lambda d,P,f=255:d.polygon([(p*Q,q*Q) for p,q in P],fill=f)
el=lambda d,cx,cy,rx,ry,f=255:d.ellipse(((cx-rx)*Q,(cy-ry)*Q,(cx+rx)*Q,(cy+ry)*Q),fill=f)
def st(d,cx,cy,rx,ry,f=255): pg(d,[(cx+(rx if i%2==0 else rx*.42)*math.sin(i*math.pi/5),cy-(ry if i%2==0 else ry*.42)*math.cos(i*math.pi/5)) for i in range(10)],f)
def tennis1(d): r(d,0,0,64,11); r(d,30,11,34,36); r(d,0,50,64,64); r(d,0,69,64,73)
def tennis2(d): [pg(d,[(x,0),(x+7,0),(x+7+12,60),(x+12,60)]) for x in (-14,50)]; [pg(d,[(x,0),(x-7,0),(x-19,60),(x-12,60)]) for x in (78,14)]; r(d,0,112,64,128); r(d,0,0,64,7)
def base1(d): [r(d,x*6.4+2,0,x*6.4+3.3,128) for x in range(10)]; r(d,30.5,0,33.5,128); r(d,0,0,64,6); [el(d,32,y,2.4,3.6,0) for y in (24,48,72,96)]
def base2(d): pg(d,[(-2,0),(66,0),(66,40),(52,20),(32,34),(12,20),(-2,40)]); st(d,32,70,9,20); r(d,0,118,64,128); [st(d,x,74,7,16) for x in (0,64)]
def bowl1(d): r(d,8,0,20,128); r(d,44,0,56,128); r(d,20,0,44,8); r(d,31,8,33,128); [r(d,x,8,x+1,60) for x in (0,63)]
def pin(d,cx,cy,k,f=255): el(d,cx,cy-23*k,3.4*k,7*k,f); r(d,cx-2.1*k,cy-20*k,cx+2.1*k,cy-6*k,f); el(d,cx,cy+8*k,6*k,17*k,f)
def bowl2(d): r(d,0,0,64,9); [pin(d,x,64,1.15) for x in (0,64)]; pin(d,24,66,.8); pin(d,40,66,.8); r(d,0,112,64,117); r(d,0,121,64,128)
def golf1(d):
    for x in range(-1,6):
        for y in range(-1,5):
            if (x+y)%2==0: cx,cy=x*12.8,y*30+20; pg(d,[(cx,cy-28),(cx+11,cy),(cx,cy+28),(cx-11,cy)])
    pg(d,[(20,0),(44,0),(32,40)],0); r(d,0,118,64,128)
def golf2(d): r(d,0,0,64,12); r(d,30,12,34,40); [r(d,0,y,64,y+3) for y in range(52,120,9)]
def box1(d): r(d,0,62,64,128); r(d,0,62,64,76,0); r(d,0,64,64,74); [r(d,x,80,x+4,128,0) for x in (12,48)]
def box2(d): pg(d,[(18,0),(27,0),(33,128),(28,128)]); pg(d,[(46,0),(37,0),(31,128),(36,128)]); r(d,0,66,64,80); r(d,0,120,64,128); [st(d,x,34,12,24) for x in (0,64)]
def bask1(d): r(d,9,0,15,128); r(d,49,0,55,128); r(d,0,0,64,5); d.text((32*Q,56*Q),'7',font=font(56*Q,900),fill=255,anchor='mm'); [d.text((x*Q,56*Q),'7',font=font(60*Q,900),fill=255,anchor='mm') for x in (0,64)]; r(d,0,120,64,128)
def bask2(d): [pg(d,[(x,34),(x+32,60),(x+32,92),(x,66)]) for x in (0,)]; pg(d,[(64,34),(32,60),(32,92),(64,66)]); r(d,0,112,64,117); r(d,0,121,64,128); r(d,0,0,64,6)
def hood(d): r(d,0,0,64,14); [r(d,x,14,x+1.6,44) for x in (27,36)]; pg(d,[(18,78),(46,78),(52,112),(12,112)]); r(d,0,119,64,128)
def tux(d): pg(d,[(22,0),(42,0),(32,72)]); pg(d,[(25,7),(25,21),(32,14)],0); pg(d,[(39,7),(39,21),(32,14)],0); [el(d,32,y,1.3,3) for y in (84,100)]
for k,f in enumerate((tennis1,tennis2,base1,base2,bowl1,bowl2,golf1,golf2,box1,box2,bask1,bask2,hood,tux,lambda d:[r(d,0,y,64,y+13) for y in (14,42,70,98)],lambda d:[el(d,x*16+(8 if y%2 else 0),y*17+8,3.4,6) for x in range(5) for y in range(8)])): cell(k,f)
save('jersey',Image.fromarray(A))
# suits from the prize machine: 8 cells of 128 x 256 in full color, the front in the middle of a cell
SU=Image.new('RGBA',(512,512))
def suit(k,bg,fn):
    m=Image.new('RGBA',(64*8,128*8),bg+(255,)); global Q; q0=Q; Q=8; fn(ImageDraw.Draw(m)); Q=q0; SU.paste(m.resize((128,256),Image.LANCZOS),((k%4)*128,(k//4)*256))
C=lambda a,b,c:(a,b,c,255); BK,WH,GO=C(26,24,30),C(248,248,250),C(246,196,66)
def s_gold(d): pg(d,[(23,0),(41,0),(32,66)],WH); pg(d,[(23,0),(14,0),(17,34),(32,72)],C(255,226,120)); pg(d,[(41,0),(50,0),(47,34),(32,72)],C(255,226,120)); pg(d,[(24,5),(24,18),(32,11)],BK); pg(d,[(40,5),(40,18),(32,11)],BK); [el(d,32,y,1.4,2.6,C(120,80,20)) for y in (82,98)]; [el(d,(x*13)%64,(x*29)%128,.9,1.7,C(255,244,190)) for x in range(40)]; r(d,17,74,24,77,C(200,40,60)); r(d,0,122,64,128,C(204,150,40))
def s_bone(d):
    r(d,30,6,34,112,WH); [ (d.arc(((32-w)*Q,(y-9)*Q,(32+w)*Q,(y+9)*Q),200,340,fill=WH,width=int(3.2*Q)),d.arc(((32-w)*Q,(y-9)*Q,(32+w)*Q,(y+9)*Q),20,60,fill=WH,width=int(2.4*Q)),d.arc(((32-w)*Q,(y-9)*Q,(32+w)*Q,(y+9)*Q),120,160,fill=WH,width=int(2.4*Q))) for y,w in ((24,14),(37,16),(50,16),(63,14))]; el(d,25,104,8,11,WH); el(d,39,104,8,11,WH); el(d,25,105,3.4,5.5,BK); el(d,39,105,3.4,5.5,BK); r(d,20,8,44,11,WH); [r(d,x,10,x+2,90,WH) for x in (0,62)]; [r(d,x,y,x+6,y+3,WH) for y in range(16,90,10) for x in (0,58)]
def s_astro(d): r(d,0,0,64,9,C(150,160,176)); r(d,20,30,44,62,C(196,204,216)); [r(d,x,34,x+5,41,c) for x,c in ((22,C(230,60,60)),(29,C(70,150,240)),(36,C(90,200,110)))]; r(d,23,46,41,57,C(40,50,70)); [r(d,25+i*4,54-h,27.5+i*4,55,C(110,240,170)) for i,h in enumerate((4,7,3,6))]; r(d,0,84,64,92,C(120,130,150)); r(d,28,82,36,94,C(220,226,236)); [r(d,x,14,x+3,84,C(236,120,50)) for x in (10,51)]; r(d,0,112,64,115,C(70,120,220)); r(d,0,20,5,60,C(170,180,196)); r(d,59,20,64,60,C(170,180,196))
def s_hero(d): pg(d,[(18,20),(46,20),(50,34),(32,62),(14,34)],GO); pg(d,[(21,24),(43,24),(46,34),(32,56),(18,34)],C(214,40,50)); st(d,32,36,8,14,GO); r(d,0,86,64,94,GO); r(d,27,84,37,96,C(255,236,150)); r(d,0,94,64,128,C(214,40,50)); r(d,0,0,64,7,C(214,40,50)); [r(d,x,0,x+7,128,C(196,30,42)) for x in (0,57)]
def s_nana(d): [r(d,x,0,x+1.6,128,C(214,160,30)) for x in (8,24,40,56)]; r(d,0,0,64,10,C(110,140,50)); [el(d,(i*17+5)%64,24+(i*31)%92,1.3,3.6,C(130,84,34)) for i in range(16)]; r(d,0,118,64,128,C(96,62,30))
def s_disco(d): [r(d,x*4,y*8,x*4+3.2,y*8+6.6,(C(255,120,210),C(150,90,250),C(90,200,255),C(255,214,110))[(x*7+y*3+x*y)%4]) for x in range(16) for y in range(16)]; pg(d,[(18,0),(46,0),(32,52)],(255,255,255,0)); pg(d,[(18,0),(9,0),(12,26),(32,58)],WH); pg(d,[(46,0),(55,0),(52,26),(32,58)],WH); el(d,32,34,4,7,GO); r(d,0,92,64,100,WH); el(d,32,96,5,7,GO)
def s_knight(d): [d.arc(((x*4-2+(y%2)*2)*Q,(y*5-4)*Q,(x*4+2+(y%2)*2)*Q,(y*5+4)*Q),0,180,fill=C(96,104,120),width=int(1*Q)) for x in range(17) for y in range(27)]; pg(d,[(14,12),(50,12),(54,122),(10,122)],WH); r(d,28,20,36,112,C(206,36,48)); r(d,15,44,49,56,C(206,36,48)); r(d,0,82,64,89,C(120,74,40)); el(d,32,85.5,4,6,GO)
def s_dog(d): r(d,0,0,64,6,C(214,150,80))
for k,(bg,fn) in enumerate((((236,176,52),s_gold),((26,24,30),s_bone),((236,240,246),s_astro),((40,90,210),s_hero),((252,214,60),s_nana),((250,250,250),s_disco),((170,178,192),s_knight),((240,190,116),s_dog))): suit(k,bg,fn)
save('suits',SU)
# logo: the person's own picture, cut out of its green background. 512 x 256, the logo is the top 512 x 86
from PIL import ImageFilter as IF
im=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'logo_src.png')).convert('RGB').crop((112,234,1252,432)); a=np.asarray(im).astype(float); r_,g_=a[...,0],a[...,1]
bg=((g_>238)&(g_-r_>62)); m=Image.fromarray(((~bg)*255).astype('uint8')).filter(IF.MedianFilter(5)); m=np.asarray(m)>127
from collections import deque # only keep big pieces: specks of the background go
lab=np.zeros(m.shape,int); k=0
for y0,x0 in zip(*np.nonzero(m)):
    if lab[y0,x0]: continue
    k+=1; q_=deque([(y0,x0)]); lab[y0,x0]=k; pts=[]
    while q_:
        y,x=q_.popleft(); pts.append((y,x))
        for yy,xx in ((y+1,x),(y-1,x),(y,x+1),(y,x-1)):
            if 0<=yy<m.shape[0] and 0<=xx<m.shape[1] and m[yy,xx] and not lab[yy,xx]: lab[yy,xx]=k; q_.append((yy,xx))
    if len(pts)<3000: [m.__setitem__(p_,False) for p_ in pts]
er=np.asarray(Image.fromarray((m*255).astype('uint8')).filter(IF.MinFilter(3)))>127
rgb=a.copy(); known=er.copy()
for _ in range(7): # spread the outline's color outward so no green shows at the edge
    s_=np.zeros_like(rgb); c_=np.zeros(m.shape)
    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)): kk=np.roll(known,(dy,dx),(0,1)); s_+=np.roll(rgb,(dy,dx),(0,1))*kk[...,None]; c_+=kk
    n_=(~known)&(c_>0); rgb[n_]=(s_[n_].T/c_[n_]).T; known|=n_
w_,h_=512,86; big=Image.fromarray(np.dstack([np.clip(rgb,0,255),m*255.]).astype('uint8'),'RGBA'); al=big.split()[3].filter(IF.GaussianBlur(.8)); big.putalpha(al)
hh=int(round(h_-2)); ww=int(round(big.width*hh/big.height)); ww=min(ww,508); hh=int(round(big.height*ww/big.width)); lg=big.resize((ww,hh),Image.LANCZOS)
out=Image.new('RGBA',(512,256),(87,186,243,0)); out.paste(lg,((512-ww)//2,(h_-hh)//2)); q_=np.asarray(out).copy(); q_[q_[...,3]==0]=(87,186,243,0); save('logo',Image.fromarray(q_)); big.save('build/logo_full.png'); print('logo',ww,hh)
