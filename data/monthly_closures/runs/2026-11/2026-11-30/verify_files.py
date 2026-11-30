import sys,json,hashlib,concurrent.futures,urllib.request
from pathlib import Path
OUT=Path(__file__).parent;APP=OUT.parents[1]
docs=json.loads((OUT/'document-audit.json').read_text(encoding='utf8'))
(OUT/'downloads').mkdir(exist_ok=True)
def check(f):
 r={'id':f['id'],'name':f['title']};p=OUT/'downloads'/(f['id']+Path(f['title']).suffix)
 try:
  if not p.exists():
   req=urllib.request.Request('https://drive.google.com/uc?export=download&id='+f['id'],headers={'User-Agent':'Mozilla/5.0'})
   with urllib.request.urlopen(req,timeout=35) as res:data=res.read()
   if len(data)!=int(f['size']):raise ValueError('download size mismatch '+str(len(data)))
   p.write_bytes(data)
  h=hashlib.sha256(p.read_bytes()).hexdigest();old=(f.get('registry') or {}).get('sha256');r.update(sha256=h,expected=old,match=h==old if old else None,path=str(p))
 except Exception as e:r['error']=str(e)
 return r
targets=[f for f in docs if f['delta']!='unchanged']
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
 results=[]
 for r in ex.map(check,targets):
  results.append(r)
  (OUT/'hash-checks.json').write_text(json.dumps(results,indent=2),encoding='utf8')
  if len(results)%40==0:print('checked',len(results),flush=True)
print('total',len(results),'match',sum(r.get('match') is True for r in results),'different',sum(r.get('match') is False for r in results),'errors',sum('error' in r for r in results),flush=True)
