import json,hashlib
from pathlib import Path
from datetime import datetime
from collections import Counter
OUT=Path(__file__).resolve().parent;APP=next((p for p in OUT.parents if (p/'data_loader.py').is_file()),OUT.parents[1]/'app_octopus')
def read(p):return json.loads(p.read_text(encoding='utf8'))
def dt(v):return datetime.fromisoformat(v.replace('Z','+00:00')) if v else None
oldinv=read(APP/'data/monthly_closures/runs/2026-11/2026-11-30/inventory.json')
old={f['id']:f for v in oldinv.values() for f in v['files']}
hashes={f['id']:f for f in read(APP/'data/monthly_closures/runs/2026-11/2026-11-30/hash-checks.json')}
docs=read(OUT/'document-audit.json');results=[]
for f in docs:
 b=f.get('baseline') or {};r=f.get('registry') or {};o=old.get(f['id'],{});h=hashes.get(f['id'],{})
 if dt(b.get('modified_time'))==dt(f['modified_time']) and int(b.get('size_bytes') or 0)==int(f['size']):
  evidence='CURRENT_BASELINE_EXACT_METADATA'
 elif dt(o.get('modified_time'))==dt(f['modified_time']) and int(o.get('size') or 0)==int(f['size']) and h.get('match') is True and h.get('sha256')==r.get('sha256'):
  evidence='PRIOR_CLOSURE_HASH_AND_UNCHANGED_LIVE_METADATA'
 else:evidence='NEEDS_CONTENT_VERIFICATION'
 f['identity_evidence']=evidence
 results.append({'id':f['id'],'name':f['title'],'scope':f['scope'],'identity_evidence':evidence,'sha256':r.get('sha256'),'modified_time':f['modified_time'],'size':f['size']})
(OUT/'identity-checks.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
(OUT/'document-audit.json').write_text(json.dumps(docs,ensure_ascii=False,indent=2),encoding='utf8')
print(Counter(r['identity_evidence'] for r in results))
print(json.dumps([r for r in results if r['identity_evidence']=='NEEDS_CONTENT_VERIFICATION'],ensure_ascii=False,indent=2))
