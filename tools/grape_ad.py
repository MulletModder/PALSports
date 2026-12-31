# The Grape Escape ad: the person's own picture without the editor's round markers and text cursor. Output: tools/art/grape_ad.png
import numpy as np
from PIL import Image
a=np.asarray(Image.open('tools/art/grape_src.png').convert('RGB')).astype(float); H,W=a.shape[:2]; yy,xx=np.mgrid[0:H,0:W]
def heal(a,m,n=3000): # fills the marked spots smoothly from what is around them
    y0,y1,x0,x1=yy[m].min()-2,yy[m].max()+3,xx[m].min()-2,xx[m].max()+3; b=a[y0:y1,x0:x1].copy(); k=m[y0:y1,x0:x1]; b[k]=b[~k].mean(0)
    for _ in range(n): s=(np.roll(b,1,0)+np.roll(b,-1,0)+np.roll(b,1,1)+np.roll(b,-1,1))/4; b[k]=s[k]
    a[y0:y1,x0:x1]=b
for cx,cy,r in ((321.2,138,23),(102.3,411.2,23)): heal(a,np.hypot(xx-cx,yy-cy)<r)
heal(a,np.hypot(xx-200.2,yy-179.8)<27) # the left lens, then its glint again, like the one in the right lens
bar=a[172:190,303:307].mean((0,1)); a[167:192,212:220]=bar
a[318:328,630:639]=255
Image.fromarray(np.clip(a,0,255).astype('u1')).crop((7,7,859,486)).save('tools/art/grape_ad.png')
