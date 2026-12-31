# make.py OUTDIR [CIADIR] : builds the UniStore for Universal-Updater from apps.json and icons/.
# Raise "revision" in apps.json with every change, or consoles won't fetch the new list.
# Then: tex3ds --atlas -f rgba8888 -z auto -o OUT/mulletmodder.t3x OUT/i/*.png
import json,sys,os,shutil,time,urllib.request
O=sys.argv[1]; H=os.path.dirname(os.path.abspath(__file__)); R='https://raw.githubusercontent.com/MulletModder/'
d=json.load(open(H+'/apps.json')); os.makedirs(O+'/i',exist_ok=True); C=[]
def head(u):
    r=urllib.request.urlopen(urllib.request.Request(u,method='HEAD'),timeout=30); return int(r.headers['Content-Length'])
def human(n): return f'{round(n/1024)} KiB' if n<1<<20 else f'{round(n/(1<<20))} MiB'
for i,a in enumerate(d['apps']):
    shutil.copy(f"{H}/icons/{a['file'][:-4]}.png",f'{O}/i/{i:02d}.png'); f='/'+a['file']
    C.append({'info':{'title':a['title'],'author':a['author'],'description':a['description'],'category':a['category'],'console':['3DS'],'color':a['color'],
      'icon_index':i,'sheet_index':0,'version':a['version'],'title_ids':[a['uid']],'installed_files':[],'license':a['license'],'llm_generation':'yes','stars':0,
      'last_updated':a['updated']+' (UTC)','preinstall_message':a.get('before',''),'releasenotes':a['notes'],'screenshots':[{'description':t,'url':u} for t,u in a['shots']],'wiki':'https://github.com/MulletModder/'+a['repo']},
      a['file']:{'size':human(head(a['url'])),'script':[{'type':'downloadFile','file':a['url'],'output':f},{'type':'installCia','file':f},{'type':'deleteFile','file':f}]}})
B=R+'PALSports/main/unistore/'
json.dump({'storeInfo':{'title':'MulletModder','author':'MulletModder','description':'PAL Sports, Counter Force and more homebrew for the Nintendo 3DS.','version':3,'revision':d['revision'],
 'file':'mulletmodder.unistore','url':B+'mulletmodder.unistore','infoURL':'https://github.com/MulletModder/PALSports','sheet':['mulletmodder.t3x'],'sheetURL':[B+'mulletmodder.t3x'],'bg_index':-1,'bg_sheet':-1},
 'storeContent':C},open(O+'/mulletmodder.unistore','w'),indent=1)
