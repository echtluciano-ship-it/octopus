import sys,json,csv,sqlite3,hashlib
from pathlib import Path
from datetime import date,datetime
from collections import Counter
APP=Path(__file__).resolve().parents[2];sys.path.insert(0,str(APP));OUT=Path(__file__).parent
from sync_checks import reconcile_database
from billing_freshness import download_google_sheet_xlsx
from openpyxl import load_workbook
def save(n,x): (OUT/n).write_text(json.dumps(x,ensure_ascii=False,indent=2,default=str),encoding='utf8')
inv=json.loads((OUT/'inventory.json').read_text());state=json.loads((APP/'data/incremental_update_state.json').read_text())
reg={r['drive_id']:r for r in csv.DictReader((APP/'source_documents.csv').open(encoding='utf-8-sig'))}
docs=[]
for folder,v in inv.items():
 for f in v['files']:
  old=state['documents'].get(f['id']);r=reg.get(f['id']);f.update(scope=folder,registry=r,baseline=old)
  f['delta']='new' if not old else 'modified' if (int(f['size'] or 0)!=int(old.get('size_bytes') or 0) or (old.get('modified_time') and f['modified_time']!=old['modified_time'])) else 'metadata_missing' if not old.get('modified_time') else 'unchanged'
  f['classification']=r['status'] if r else 'VALIDACION_PAGOS' if folder.startswith('q') else 'REVISION_UNCLASSIFIED'
  docs.append(f)
save('document-audit.json',docs)
reviews=[r for r in reg.values() if r['status']=='REVISION'];save('reviews.json',reviews)
with sqlite3.connect(APP/'octopus.db') as c:
 report=reconcile_database(c,date(2026,11,30));save('before-metrics.json',report)
 c.row_factory=sqlite3.Row
 save('review-operations.json',[dict(r) for r in c.execute("select * from rentability_operations where status='REVISION'")])
save('summary.json',{'counts':dict(Counter(f['classification'] for f in docs)),'delta':dict(Counter(f['delta'] for f in docs)),'reviews':len(reviews)})
print(json.dumps({'counts':dict(Counter(f['classification'] for f in docs)),'delta':dict(Counter(f['delta'] for f in docs)),'new_modified':[{k:f[k] for k in ['id','title','scope','delta']} for f in docs if f['delta'] in ['new','modified']],'reviews':reviews,'november':{k:v for k,v in report['months']['2026-11'].items() if 'ranking' not in k}},ensure_ascii=False))
live=download_google_sheet_xlsx('13LybCGEaAD6e6cn9VTdoXD3N_-kbBjeV');(OUT/'billing-live.xlsx').write_bytes(live)
def rows(p):
 w=load_workbook(p,read_only=True,data_only=True);r=Counter(tuple(str(x) if x is not None else '' for x in row) for row in w.worksheets[0].iter_rows(values_only=True) if any(x is not None for x in row));w.close();return r
a=rows(APP/'data/FACTURACION OCTOPUS.xlsx');b=rows(OUT/'billing-live.xlsx')
diff={'old_hash':hashlib.sha256((APP/'data/FACTURACION OCTOPUS.xlsx').read_bytes()).hexdigest(),'new_hash':hashlib.sha256(live).hexdigest(),'removed':list((a-b).elements()),'added':list((b-a).elements())};save('billing-diff.json',diff);print('billing',diff['old_hash'],diff['new_hash'],'removed',len(diff['removed']),'added',len(diff['added']))
