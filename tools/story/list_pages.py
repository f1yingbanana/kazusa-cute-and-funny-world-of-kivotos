import json, sys, time, urllib.request, urllib.parse
API='https://bluearchive.wiki/w/api.php'
out=sys.argv[1]
def get(params):
    params['format']='json'
    url=API+'?'+urllib.parse.urlencode(params)
    req=urllib.request.Request(url, headers={'User-Agent':'wiki-reader/1.0'})
    for i in range(5):
        try:
            return json.load(urllib.request.urlopen(req, timeout=60))
        except Exception as e:
            time.sleep(2+i*3)
    raise SystemExit('failed '+url)
pages=[]
cont={}
while True:
    p={'action':'query','generator':'allpages','gapnamespace':'0','gapfilterredir':'nonredirects','gaplimit':'500','prop':'info|categories','cllimit':'max','clshow':'!hidden'}
    p.update(cont)
    d=get(p)
    for pg in d.get('query',{}).get('pages',{}).values():
        pages.append(pg)
    if 'continue' in d:
        cont=d['continue']
    else:
        break
    time.sleep(0.3)
# merge duplicates (categories continue)
m={}
for pg in pages:
    e=m.setdefault(pg['title'],{'title':pg['title'],'len':pg.get('length',0),'cats':[]})
    e['len']=max(e['len'],pg.get('length',0))
    for c in pg.get('categories',[]):
        n=c['title'].replace('Category:','')
        if n not in e['cats']: e['cats'].append(n)
json.dump(sorted(m.values(),key=lambda x:x['title']),open(out,'w'),ensure_ascii=False,indent=0)
print(len(m))
