import sys,json,csv,sqlite3,hashlib,importlib.util
from pathlib import Path
from collections import Counter
OUT=Path(__file__).resolve().parent;APP=next((p for p in OUT.parents if (p/'data_loader.py').is_file()),OUT.parents[1]/'app_octopus');sys.path.insert(0,str(APP))
def read(n):return json.loads((OUT/n).read_text(encoding='utf8'))
def save(n,x):(OUT/n).write_text(json.dumps(x,ensure_ascii=False,indent=2,default=str),encoding='utf8')
docs=read('document-audit.json');checks=read('identity-checks.json')
local={'1IuF_iTQYRxRnrZPU-TtxdX-iU2ZqUCx3':OUT/'root-invoice.pdf','1nT-8efAPBrP1n7puiv71H52AJwKvJOOq':OUT/'payment-nov.jpg'}
for f in docs:
 if f['id'] in local:
  p=local[f['id']];assert p.stat().st_size==int(f['size']);assert hashlib.sha256(p.read_bytes()).hexdigest()==f['registry']['sha256'];f['identity_evidence']='LIVE_CONNECTOR_DOWNLOAD_SHA256'
for r in checks:
 f=next(f for f in docs if f['id']==r['id']);r['identity_evidence']=f['identity_evidence']
assert all(f['identity_evidence']!='NEEDS_CONTENT_VERIFICATION' for f in docs)
save('document-audit.json',docs);save('identity-checks.json',checks)
spec=importlib.util.spec_from_file_location('drive_delta',APP/'scripts/drive_delta.py');dd=importlib.util.module_from_spec(spec);spec.loader.exec_module(dd)
state=dd.read_json(APP/'data/incremental_update_state.json');watermark=state['last_successful_scan'];sources=json.loads((APP/'drive_sources.json').read_text(encoding='utf8'))['folders']['cuadros'];snapshot={'files':[]}
for f in docs:
 r=f['registry'];folder=r['folder_id'];period=r['folder_period'];source='pagos' if f['scope'].startswith('pay') else 'pendientes'
 snapshot['files'].append({'drive_id':f['id'],'name':f['title'],'mime_type':f['mime_type'],'size_bytes':int(f['size']),'modified_time':f['modified_time'],'folder_id':folder,'folder_period':period,'source_type':source,'url':f['url']})
save('verified-snapshot.json',snapshot)
state=dd.commit_snapshot(state,snapshot);assert state['last_successful_scan']==watermark
(APP/'data/incremental_update_state.json').write_text(json.dumps(state,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
with sqlite3.connect(APP/'octopus.db') as c,sqlite3.connect(OUT/'before/octopus.db') as old:
 c.row_factory=sqlite3.Row
 unchanged={}
 for t in ['billing_operations','rentability_operations','monthly_metrics','clients']:
  a=[tuple(r) for r in c.execute('select * from '+t)];b=old.execute('select * from '+t).fetchall();unchanged[t]=a==b;assert a==b,t
 nonpositive=[dict(r) for r in c.execute("select client_name,invoice_number,net_amount,total_amount,is_credit_note from billing_operations where month='2026-12' and (net_amount is null or net_amount<=0)")]
 save('financial-invariants.json',{'tables_unchanged':unchanged,'excluded_from_positive_billing_indicator':nonpositive,'watermark_preserved':watermark,'explanation':'Facturacion usa netos positivos por reglas existentes; cuatro notas de credito permanecen en la base y fuera del indicador. No se cambiaron reglas ni datos economicos.'})
print('CLASSIFICATIONS',Counter(f['classification'] for f in docs))
print('DECEMBER_FOLDERS',Counter(f['classification'] for f in docs if f['scope'] in ['pendDec','payDec']))
print('REVIEWS',json.dumps([{'id':f['id'],'name':f['title'],'scope':f['scope']} for f in docs if f['classification']=='REVISION'],ensure_ascii=False))
print('NONPOSITIVE',json.dumps(nonpositive,ensure_ascii=False))
