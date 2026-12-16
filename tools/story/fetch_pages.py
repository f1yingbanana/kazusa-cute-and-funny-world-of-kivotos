import json, sys, time, os, urllib.request, urllib.parse
API='https://bluearchive.wiki/w/api.php'
root=sys.argv[1]
P=json.load(open(os.path.join(root,'_pages.json')))
titles=[p['title'] for p in P]
def path(t):
    safe=t.replace(':','_').replace('?','_').replace('*','_').replace('"','_')
    return os.path.join(root,'pages',*safe.split('/'))+'.wiki'
todo=[t for t in titles if not os.path.exists(path(t))]
print('todo',len(todo),flush=True)
def post(params):
    params['format']='json'
    data=urllib.parse.urlencode(params).encode()
    req=urllib.request.Request(API,data=data,headers={'User-Agent':'wiki-reader/1.0'})
    for i in range(6):
        try: return json.load(urllib.request.urlopen(req,timeout=120))
        except Exception as e:
            print('retry',e,flush=True); time.sleep(3+i*5)
    return None
fail=[]
for i in range(0,len(todo),50):
    batch=todo[i:i+50]
    d=post({'action':'query','prop':'revisions','rvprop':'content','rvslots':'main','titles':'|'.join(batch)})
    if not d: fail+=batch; continue
    got=0
    for pg in d.get('query',{}).get('pages',{}).values():
        try: txt=pg['revisions'][0]['slots']['main']['*']
        except Exception: fail.append(pg.get('title')); continue
        f=path(pg['title']); os.makedirs(os.path.dirname(f),exist_ok=True)
        open(f,'w').write(txt); got+=1
    print(i,got,flush=True)
    time.sleep(0.5)
json.dump(fail,open(os.path.join(root,'_failed.json'),'w'),ensure_ascii=False)
print('done fail',len(fail),flush=True)
