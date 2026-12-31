# Stand-in for the public MQTT brokers, for tests. meet.py BIND_IP PORT. Prints how much each topic carried.
import socket,struct,sys,threading
ip,mp=sys.argv[1],int(sys.argv[2]); seen={}; subs=[]; lock=threading.Lock(); kept={}
hit=lambda f,t: f==t or (f.endswith(b'/+') and t.startswith(f[:-1]))
def rd(c,n):
    b=b''
    while len(b)<n:
        q=c.recv(n-len(b))
        if not q: raise EOFError
        b+=q
    return b
def give(t,m,keep):   # a message for everybody who listens; keep: an empty one clears the kept one
    p=struct.pack('>H',len(t))+t+m; r=b''; q=len(p)
    while 1:
        b=q&127; q>>=7; r+=bytes([b|(128 if q else 0)])
        if not q: break
    with lock: L=[s for s in subs if hit(s[0],t)]
    if keep:
        if m: kept[t]=b'\x31'+r+p
        else: kept.pop(t,None)
        print('kept',len(kept),flush=True)
    for _,o in L:
        try: o.sendall(b'\x30'+r+p)
        except OSError: pass
def client(c):
    will=None
    try:
        while 1:
            h=rd(c,1)[0]; l=k=0
            while 1:
                b=rd(c,1)[0]; l|=(b&127)<<k; k+=7
                if b<128: break
            p=rd(c,l); t=h>>4
            if t==1: assert p[:7]==b'\0\4MQTT\4'; c.sendall(b'\x20\2\0\0')
            if t==1 and p[7]&4:
                i=10; f=[]
                while i<len(p): n=struct.unpack('>H',p[i:i+2])[0]; f.append(p[i+2:i+2+n]); i+=2+n
                assert len(f)==3; will=(f[1],f[2],bool(p[7]&32))
            if t==8:
                n=struct.unpack('>H',p[2:4])[0]
                with lock: subs.append((p[4:4+n],c))
                print('sub',p[4:4+n].decode(),flush=True); c.sendall(b'\x90\3'+p[:2]+b'\0'); [c.sendall(m) for q,m in list(kept.items()) if hit(p[4:4+n],q)]
            if t==12: c.sendall(b'\xd0\0')
            if t==3:
                n=struct.unpack('>H',p[:2])[0]; v=seen.setdefault(p[2:2+n].decode()[-9:],[0,0]); v[0]+=1; v[1]+=l; v[0]%100==0 and print('pub',p[2:2+n].decode()[-9:],*v,flush=True)
                give(p[2:2+n],p[2+n:],h&1)
    except (EOFError,OSError): pass
    with lock: subs[:]=[s for s in subs if s[1] is not c]
    if will: print('will',will[0].decode(),flush=True); give(*will)
    c.close()
L=socket.socket(); L.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); L.bind((ip,mp)); L.listen(50)
while 1: c,_=L.accept(); threading.Thread(target=client,args=(c,),daemon=True).start()
