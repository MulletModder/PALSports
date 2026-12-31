# The Kernel's poster: the person's own picture with a clean bucket and a drumstick. Output: tools/art/kernel_ad.png
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
Q=2; src=Image.open('tools/art/kernel_src.png').convert('RGB'); src=src.crop((4,0,2563,1304)); W,H=src.size; R=np.random.RandomState(4)
a=np.asarray(src).astype(float); OX,OY=196,700 # window corner in the picture
# 1. take the old bucket away: the coat, the checks and the red shirt front are painted again behind the new one
coat=a[1290,380:740].copy()
for x0,x1,k in ((262,430,728),(676,846,366)): a[846:868,x0:x1]=a[846:868,x0+k:x1+k] # loose lines under the hair
def lay(img,draw,blur=0,box=None):
    m=Image.new('L',(W,H),0); draw(ImageDraw.Draw(m)); return m.filter(ImageFilter.GaussianBlur(blur)) if blur else m
# background checks left of the coat, sampled from the matching cells one period to the right (the pattern repeats every 2 cells)
P=int(round((1355-991)/1.0)) # two cells
for y0,y1,x0,x1 in ((920,1245,262,440),):
    b=a[y0:y1,x0+2*P:x1+2*P]
    a[y0:y1,x0:x1]=b
yy,xx=np.mgrid[0:H,0:W].astype(float)
edgeL=np.interp(yy[:,0],(845,930,1000,1100,1200,1303),(432,410,394,377,362,352)); edgeR=np.interp(yy[:,0],(845,930,1000,1100,1200,1303),(660,682,698,716,730,745))
shoulder=(yy>845)&(xx>=edgeL[:,None])&(xx<680)&(yy>905)
u=(xx-edgeL[:,None])/(edgeR-edgeL)[:,None]; g=np.interp(u,(0,.08,.35,.6,1),(236,240,232,222,186)); c=np.stack([g,g,g+2],-1)
w_=shoulder*np.clip((672-xx)/90,0,1)*np.clip((yy-905)/40,0,1)*1.; w_=np.where((xx<470)&(yy>905),shoulder*np.clip((yy-905)/14,0,1),w_); a=a*(1-w_[...,None])+c*w_[...,None]
v=Image.new('L',(W,H),0); dv=ImageDraw.Draw(v); dv.polygon([(466,868),(556,848),(642,868),(642,900),(634,960),(618,1020),(596,1080),(572,1120),(556,1142),(538,1112),(512,1062),(490,1000),(474,940)],fill=255)
dv.ellipse((523,1186,588,1220),fill=255); v=np.asarray(v.filter(ImageFilter.GaussianBlur(1.6)))/255.; v*=(yy>903)&(xx<680)
s=np.interp(xx,(460,640),(1.03,.93))[...,None]*np.array((211,50,54.)); a=a*(1-v[...,None])+s*v[...,None]
im=Image.fromarray(np.clip(a,0,255).astype('u1'))
# 2. the new bucket, tilted a little, standing in the hand
def comp(im,col,m): return Image.fromarray(np.clip(np.asarray(im)*(1-m[...,None])+col*m[...,None],0,255).astype('u1'))
cx,top,bot,rt,rb=425.,1003.,1212.,148.,116.; sq=.17; tilt=-.05
X=(xx-cx)*np.cos(tilt)+(yy-1100)*np.sin(tilt); Y=-(xx-cx)*np.sin(tilt)+(yy-1100)*np.cos(tilt)+1100
def soft(q): return np.clip(q+.5,0,1)
r=np.interp(Y,(top,bot),(rt,rb)); n=np.clip(X/r,-1,1); curve=np.sqrt(np.clip(1-n*n,0,1))
yt,yb=top+curve*rt*sq*.55,bot+curve*rb*sq*.85
body=soft(r-np.abs(X))*soft(Y-yt)*soft(yb-Y)
sh=np.asarray(Image.fromarray((body*255).astype('u1')).filter(ImageFilter.GaussianBlur(16)))/255.; sh=np.roll(sh,(14,16),(0,1)); inside=(xx>edgeL[:,None]).astype(float); im=comp(im,np.array((96,92,112.)),sh*.34*inside)
ang=np.arcsin(n); stripe=np.abs(((ang+.18)/.52+.5)%2-.5)<.5 # broad red stripes that follow the curve
light=np.interp(n,(-1,-.72,-.35,.3,.8,1),(.80,.98,1.05,.97,.80,.70))*np.interp(Y,(top,bot),(1.02,.93)); under=np.clip((Y-yt)/16,0,1)*.13+.87
col=np.where(stripe[...,None],np.array((214,44,50.)),np.array((244,244,247.)))*(light*under)[...,None]; im=comp(im,col,body)
# rim, inside and chicken
ell=lambda rx,ry,cy:soft((1-np.hypot(X/rx,(Y-cy)/ry))*ry)
im=comp(im,np.array((250,250,252.))*np.interp(n,(-1,-.3,1),(.90,1.0,.82))[...,None],ell(rt+7,(rt+7)*sq,top+4)); im=comp(im,np.array((120,72,48.)),ell(rt-3,(rt-3)*sq,top+1))
old=np.asarray(src).astype(float); chick=old[925:1003,290:572]; m=((chick[...,0]-chick[...,2]>55)&(chick[...,0]>60)&(chick[...,1]>chick[...,2]+12)&(chick[...,0]-chick[...,1]<118)&~((chick[...,0]>195)&(chick[...,1]<70))).astype('u1')*255
mm=np.asarray(Image.fromarray(m).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(.8)))/255.
def paste(im,p,q,x,y,s=1.,rot=0,k=1.):
    z=Image.fromarray(np.dstack([np.clip(p*k,0,255),q*255]).astype('u1'),'RGBA'); z=z.resize((int(z.width*s),int(z.height*s)),Image.LANCZOS).rotate(rot,expand=True,resample=Image.BICUBIC); e=im.convert('RGBA'); e.alpha_composite(z,(int(x),int(y))); return e.convert('RGB')
im=paste(im,chick,mm,272,928,1.06,2,.80); im=paste(im,chick[:,::-1],mm[:,::-1],284,934,.98,-3,.92); im=paste(im,chick,mm,272,938,.92,4)
f=ell(rt+7,(rt+7)*sq,top+4)*(1-ell(rt-3,(rt-3)*sq,top+1))*(Y>top+3); im=comp(im,np.array((250,250,252.))*np.interp(n,(-1,-.3,1),(.92,1.0,.82))[...,None],f)
lip=body*np.clip(1-np.abs(Y-yt-13)/3,0,1)*.22; im=comp(im,np.array((120,110,120.)),lip)
# 3. the hands in front again, each with its shadow
def hand(im,cx,cy,r,cut): # from the untouched picture
    m=Image.new('L',(W,H),0); k=11; ImageDraw.Draw(m).polygon([(cx+r*np.cos(2*np.pi*(i+.25)/k*1.0-np.pi/2+cut),cy+r*np.sin(2*np.pi*(i+.25)/k-np.pi/2+cut)) for i in range(k)],fill=255); return np.asarray(m.filter(ImageFilter.GaussianBlur(.8)))/255.
hL=hand(im,345,1154,74.5,.0); hs=np.asarray(Image.fromarray((hL*255).astype('u1')).filter(ImageFilter.GaussianBlur(11)))/255.; im=comp(im,np.array((70,20,30.)),np.roll(hs,(7,10),(0,1))*.42*body)
gr=np.clip((yy-1080)/148,0,1); skin=np.stack([np.interp(gr,(0,.25,.6,1),q) for q in ((240,226,176,130),(193,178,137,102),(148,135,103,76))],-1); im=comp(im,skin,hL)
# 4. the drumstick: bone, then crumbs with the photo's own colors
def drum(im,px,py,L,ang):
    A=(xx-px)*np.cos(ang)+(yy-py)*np.sin(ang); B=-(xx-px)*np.sin(ang)+(yy-py)*np.cos(ang) # A runs from the hand up to the thick end
    bone=np.maximum(soft(11-np.abs(B)-0*A)*soft(A+128)*soft(40-A),np.maximum(soft(15-np.hypot(A+130,B-10)),soft(15-np.hypot(A+130,B+10)))); im=comp(im,np.array((250,240,218.))*np.interp(B,(-14,14),(1.0,.78))[...,None],bone)
    z=np.zeros((64,128)); nz=0
    for o,w in ((6,.55),(12,.6),(26,.45),(70,.2)): q=np.asarray(Image.fromarray((R.rand(H//(1304//o)+2,W//(1304//o)+2)*255).astype('u1')).resize((W,H),Image.BICUBIC))/255.; nz=nz+(q-.5)*w
    rad=np.interp(A,(0,18,60,110,150,185,200),(17,21,40,60,60,38,10))+nz*17; e=np.interp(A,(0,200),(0,200)); mk=soft(rad-np.abs(B))*soft(A+3+nz*9)*soft(197+nz*10-A)
    t=B/np.maximum(rad,1); l=np.sqrt(np.clip(1-t*t,0,1))*.55+.45-.30*t+nz*1.25; gold=np.stack([np.interp(l,(0,.35,.7,1.05,1.35),q) for q in ((82,140,196,232,250),(36,72,122,164,206),(14,26,48,82,134))],-1); return comp(im,gold,mk),mk
hR=hand(im,926,812,73.5,.14); im,mk=drum(im,934,762,1,-np.pi/2+.32)
grip=np.asarray(src).astype(float); im=comp(im,grip,hR)
im.save('tools/art/kernel_ad.png'); im.crop((0,0,1100,1304)).resize((844,1000)).save('/tmp/k.png')
