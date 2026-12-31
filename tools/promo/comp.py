import sys,subprocess,numpy as np,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D=sys.argv[1];OUTD=sys.argv[2];ONLY=sys.argv[3].split(',');STEP=int(sys.argv[4]) if len(sys.argv)>4 else 1 # STEP>1: only pictures
W,H=1920,1080;FPS=60;B=.46875
ORD=[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,24,19,20,21,22,23]+list(range(25,42))
dur={l.split()[0]:float(l.split()[1]) for l in open('/tmp/pv/clips.txt')}
T0={};t=0
for i in ORD:c=f'c{i:02d}';T0[c]=t;t+=dur[c]
TOTAL=t
F=lambda s:ImageFont.truetype('/root/ps/tools/art/LuckiestGuy.ttf',s)
def RU(s,w=700):
    f=ImageFont.truetype('/root/ps/tools/Rubik.ttf',s)
    try:f.set_variation_by_axes([w])
    except Exception:pass
    return f
NAVY=(24,28,74);YEL=(255,214,64);WHT=(255,255,255)
def word(s,size,fill=WHT,out=NAVY,ow=None,shadow=True):
    f=F(size);ow=ow or max(4,size//11);b=f.getbbox(s,stroke_width=ow);im=Image.new('RGBA',(b[2]-b[0]+ow*2+12,b[3]-b[1]+ow*2+16),(0,0,0,0));d=ImageDraw.Draw(im);x,y=-b[0]+ow,-b[1]+ow
    if shadow:d.text((x+6,y+9),s,font=f,fill=(*out,255),stroke_width=ow,stroke_fill=(*out,255))
    d.text((x,y),s,font=f,fill=fill,stroke_width=ow,stroke_fill=out);return im
def plate(s,col,size=104):
    w=word(s,size,WHT,NAVY);p=46;im=Image.new('RGBA',(w.width+p*2+80,w.height+34),(0,0,0,0));d=ImageDraw.Draw(im);h=im.height;k=36
    d.polygon([(k+10,12),(im.width-2,12),(im.width-2-k,h-1),(10,h-1)],fill=(*NAVY,255));d.polygon([(k,0),(im.width-14,0),(im.width-14-k,h-14),(0,h-14)],fill=(*col,255));im.alpha_composite(w,(p+22,8));return im
def stack(rows,gap=-6,align=0):
    w=max(r.width for r in rows);h=sum(r.height for r in rows)+gap*(len(rows)-1);im=Image.new('RGBA',(w,h),(0,0,0,0));y=0
    for r in rows:im.alpha_composite(r,((w-r.width)//2 if align==0 else 0,y));y+=r.height+gap
    return im
def bubble(s,size=74):
    f=RU(size);b=f.getbbox(s);im=Image.new('RGBA',(b[2]+110,b[3]+110),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle((6,6,im.width-7,im.height-46),36,fill=WHT,outline=NAVY,width=7);x=im.width//2-40
    d.polygon([(x,im.height-54),(x+66,im.height-54),(x-6,im.height-4)],fill=WHT,outline=NAVY);d.line([(x,im.height-52),(x-6,im.height-4),(x+66,im.height-52)],fill=NAVY,width=7);d.rectangle((x+5,im.height-60,x+60,im.height-50),fill=WHT);d.text((54,24),s,font=f,fill=NAVY);return im
logo=Image.open('/tmp/pv/logo.png').convert('RGBA');LG=logo.resize((1080,round(logo.height*1080/logo.width)),Image.LANCZOS)
back=lambda u:1+2.7*(u-1)**3+1.7*(u-1)**2 if u<1 else 1
EL=[] # start,end,image,(cx,cy),kind
def el(a,b,im,pos,kind='pop'):EL.append((a,b,im,pos,kind))
S={'c06':('TENNIS',(52,120,232)),'c08':('BASEBALL',(214,66,60)),'c10':('BOWLING',(142,72,204)),'c12':('GOLF',(44,160,84)),'c14':('BOXING',(226,74,52)),'c16':('BASKETBALL',(236,134,38))}
for c,(s,k) in S.items():el(T0[c]+.03,T0[c]+1.80,plate(s,k,124),(90,900),'slide')
C={'c17':('POKER',(178,42,66)),'c18':('BEER PONG',(236,134,38)),'c19':('POOL',(28,140,104)),'c20':('DARTS',(214,66,60)),'c21':('PING PONG',(52,120,232)),'c22':('AIR HOCKEY',(30,160,190)),'c23':('CHESS',(70,130,80))}
for c,(s,k) in C.items():el(T0[c]+.02,T0[c]+(1.82 if c=='c18' else .90),plate(s,k,112),(90,915),'slide')
el(T0['c17']+.05,T0['c17']+1.84,word('AND 7 CLUB HOUSE GAMES',92,YEL),(960,110))
el(T0['c05']+.0,T0['c05']+1.85,LG.resize((900,round(LG.height*900/1080)),Image.LANCZOS),(960,250),'beat')
el(T0['c25']+.1,T0['c25']+3.65,word("WHAT'S MR X HIDING?",112,YEL),(960,985))
el(T0['c26']+.05,T0['c26']+3.68,word('MAKE ANY PAL YOU LIKE',122,YEL),(960,985))
el(T0['c27']+.05,T0['c27']+7.4,word('EVERYBODY MAKES AN ENTRANCE',104,YEL),(960,985))
el(T0['c35']+.05,T0['c35']+1.8,word('BRING YOUR OWN MUSIC AND VIDEOS',92,YEL),(960,985))
el(T0['c36']+.05,T0['c36']+1.8,word('PLAY A FRIEND ONLINE',122,YEL),(960,985))
el(T0['c38']+.55,T0['c38']+1.85,bubble('Can I play too?'),(1390,215))
el(T0['c40']+.55,T0['c40']+3.6,word('EVERYBODY PLAYS!',140,YEL),(960,975))
e=T0['c41']
def endband():
    im=Image.new('RGBA',(W,300),(0,0,0,0));d=ImageDraw.Draw(im);d.polygon([(0,34),(W,0),(W,300),(0,300)],fill=(*NAVY,255));d.polygon([(0,20),(W,-14),(W,0),(0,34)],fill=(*YEL,255))
    a=word('FREE HOMEBREW FOR THE NINTENDO 3DS',66,WHT,NAVY,shadow=False);im.alpha_composite(a,(80,66));f=RU(38);d.text((92,150),'Scan the code in FBI, or find it at github.com/MulletModder/PALSports',font=f,fill=YEL);d.text((92,212),'Needs a 3DS with custom firmware. Scenes from the game, drawn on a PC in high resolution.',font=RU(28,500),fill=(190,198,232));d.text((92,248),'A fan-made game. Not made or approved by Nintendo.',font=RU(28,500),fill=(190,198,232));return im
el(e+.25,99,endband(),(0,780),'up')
q=Image.open('/root/pr/docs/install-qr.png').convert('RGB').resize((330,330),Image.LANCZOS);Q=Image.new('RGBA',(362,362),(0,0,0,0));ImageDraw.Draw(Q).rounded_rectangle((0,0,361,361),28,fill=WHT,outline=NAVY,width=8);Q.paste(q,(16,16))
el(e+.75,99,Q,(1700,218))
el(e+.02,99,LG.resize((820,round(LG.height*820/1080)),Image.LANCZOS),(960,205),'beat')
SW=[T0[c] for c in('c17','c25','c26','c27','c35','c41')];SC=[(255,214,64),(240,84,70),(52,150,240),(24,28,74)]
PUNCH=[T0[c] for c in T0 if 9<T0[c]<48 or c in('c40','c41')]
def over(im,t):
    for a,b,g,(x,y),k in EL:
        if not a<=t<b:continue
        u=(t-a);v=(b-t);al=1
        if k in('pop','beat'):
            s=max(.05,back(min(1,u/.20)));s*=min(1,v/.10) if b<90 else 1
            if k=='beat':s*=1+.045*math.exp(-((t/B)%1)*5)
            s*=1+.012*u if b<90 and k=='pop' else 1
            r=2.0*math.sin(u*3)*math.exp(-u*2) if k=='pop' else 0
            G=g.resize((max(1,int(g.width*s)),max(1,int(g.height*s))),Image.BICUBIC)
            if abs(r)>.15:G=G.rotate(r,Image.BICUBIC,expand=True)
            p=(int(x-G.width/2),int(y-G.height/2))
        elif k=='slide':
            o=(1-back(min(1,u/.17)))*(-1)*(g.width+x) if u<.17 else 0;o-=(1-min(1,v/.09))*(g.width+x);G=g;p=(int(x+o),int(y-g.height/2))
        else:G=g;q=min(1,u/.3);p=(x,int(y+(1-back(q))*320))
        L=im.crop((p[0],p[1],p[0]+G.width,p[1]+G.height)).convert('RGBA');L.alpha_composite(G);im.paste(L.convert('RGB'),p)
    for s in SW:
        u=(t-s+.17)/.40
        if 0<u<1:
            d=ImageDraw.Draw(im);z=u*u*(3-2*u);k=380;n=len(SC)
            for i,c in enumerate(SC):
                a=-k-900+z*(W+k+1000)*1.42-i*0+0;x0=a-i*230;d.polygon([(x0+k,0),(x0+k+236,0),(x0+236,H),(x0,H)],fill=c)
def run(c):
    a=T0[c];f0=round(a*FPS);f1=round((a+dur[c])*FPS);n=f1-f0
    P=subprocess.Popen(['ffmpeg','-v','error','-i',f'/tmp/pv/{D}/{c}.mp4','-vf',f'fps=60,scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    E=None if STEP>1 else subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-preset','fast','-crf','14','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-g','60',f'/tmp/pv/{OUTD}/{c}.mp4'],stdin=subprocess.PIPE)
    last=None
    for i in range(n):
        b=P.stdout.read(W*H*3);last=b if len(b)==W*H*3 else last
        if STEP>1 and i%STEP!=STEP//2:continue
        im=Image.frombytes('RGB',(W,H),last);t=(f0+i)/FPS
        for s in PUNCH:
            if 0<=t-s+1e-6<.2 and s<=t+1e-6:
                z=1+.07*(1-(t-s)/.2)**2;w,h=W/z,H/z;im=im.resize((W,H),Image.BILINEAR,box=((W-w)/2,(H-h)/2,(W+w)/2,(H+h)/2));break
        for s in (T0['c05'],T0['c40'],T0['c41']):
            if 0<=t-s<.12:im=Image.blend(im,Image.new('RGB',(W,H),WHT),.75*(1-(t-s)/.12))
        if t<.5:im=Image.blend(Image.new('RGB',(W,H)),im,t/.5)
        over(im,t)
        if t>TOTAL-.35:im=Image.blend(im,Image.new('RGB',(W,H)),min(1,(t-TOTAL+.35)/.33))
        if E:E.stdin.write(im.tobytes())
        else:(im if D=='big' else im.resize((480,270),Image.BILINEAR)).save(f'/tmp/pv/{OUTD}/{f0+i:05d}.png')
    P.stdout.close();P.wait()
    if E:E.stdin.close();E.wait()
if __name__=='__main__':
    if ONLY==['info']:print(TOTAL,{k:round(v,3) for k,v in T0.items()})
    for c in ONLY:
        if c in T0:run(c)
