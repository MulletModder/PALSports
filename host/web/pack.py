import struct,gzip,base64
R='romfs/';o=b''
for n in ['white.tex','faces.tex','blob.tex','iris.tex','beard.tex','jersey.tex','suits.tex','net.tex','camo.tex','bball.tex','letters.tex','grape.tex','models.bin']:
    d=open(R+n,'rb').read(); d+=b'\0'*(-len(d)%4); o+=n.encode().ljust(24,b'\0')+struct.pack('<i',len(d))+d
z=base64.b64encode(gzip.compress(o,9)).decode()
p=open('host/web/page.html').read(); logo=base64.b64encode(open('build/logo_full.png','rb').read()).decode()
core=open('build/palcore.js').read().replace('</script','<\\/script')
p=p.replace('@@DIALOG@@',open('romfs/dialogue.txt').read().replace('</','<\\/')).replace('@@CORE@@',core).replace('@@DATA@@',z).replace('@@LOGO@@',logo)
open('build/pal-maker.html','w').write(p); print(len(p)//1024,'KB, data',len(z)//1024,'KB')
