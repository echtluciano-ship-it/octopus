import sys,json,csv,sqlite3,hashlib,subprocess
from pathlib import Path
from datetime import date,datetime
from collections import Counter
OUT=Path(__file__).resolve().parent
APP=next((p for p in OUT.parents if (p/'data_loader.py').is_file()),OUT.parents[1]/'app_octopus')
sys.path.insert(0,str(APP))
from sync_checks import reconcile_database
import metrics
import pandas as pd
def save(n,x): (OUT/n).write_text(json.dumps(x,ensure_ascii=False,indent=2,default=str),encoding='utf8')
inv=json.loads((OUT/'inventory.json').read_text())
state=json.loads((APP/'data/incremental_update_state.json').read_text())
registry=list(csv.DictReader((APP/'source_documents.csv').open(encoding='utf-8-sig')))
reg={r['drive_id']:r for r in registry}
docs=[]
for folder,v in inv.items():
 for raw in v['files']:
  if raw['mime_type']=='application/vnd.google-apps.folder': continue
  f=dict(raw);old=state['documents'].get(f['id']);r=reg.get(f['id'])
  f.update(scope=folder,registry=r,baseline=old)
  f['delta']='new' if not old else 'modified' if (int(f['size'] or 0)!=int(old.get('size_bytes') or 0) or (old.get('modified_time') and f['modified_time']!=old['modified_time'])) else 'metadata_missing' if not old.get('modified_time') else 'unchanged'
  f['classification']=r['status'] if r else 'VALIDACION_PAGOS_INVENTARIO' if folder.startswith('pay') else 'REVISION_UNCLASSIFIED'
  docs.append(f)
save('document-audit.json',docs)
reviews=[r for r in registry if r['status']=='REVISION'];save('reviews-all.json',reviews)
with sqlite3.connect(f'file:{APP / "octopus.db"}?mode=ro',uri=True) as c:
 report=reconcile_database(c,date(2026,12,31));save('metrics.json',report)
 c.row_factory=sqlite3.Row
 ops=[dict(r) for r in c.execute("select * from rentability_operations where month='2026-12' or status='REVISION'")];save('operations.json',ops)
 def read(q,params=()):return pd.read_sql_query(q,c,params=params)
 save('rankings.json',{'billing':metrics.billing_ranking('2026-12',-1,date(2026,12,31),read).to_dict('records'),'rentability':metrics.rentability_ranking('2026-12',-1,date(2026,12,31),read).to_dict('records')})
 save('client-channel-totals.json',[dict(r) for r in c.execute("select * from monthly_metrics where month='2026-12'")])
 save('client-last-operations.json',[dict(r) for r in c.execute("select client_key,channel,max(operation_date) last_operation,count(*) operations,sum(billed_amount) net,sum(octopus_profit) profit from rentability_operations where status like 'OK%' and billed_amount>0 and octopus_profit is not null group by client_key,channel")])
 save('billing-rows.json',[dict(r) for r in c.execute("select * from billing_operations where month='2026-12'")])
 summary={'start_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=APP,text=True).strip(),'scan_watermark':state.get('last_successful_scan'),'counts':dict(Counter(f['classification'] for f in docs)),'delta':dict(Counter(f['delta'] for f in docs)),'folder_counts':{k:len(v['files']) for k,v in inv.items()},'reviews_all':len(reviews),'month_metrics':{k:v for k,v in report['months']['2026-12'].items() if 'ranking' not in k},'published_clients':report['published_clients'],'month_states':dict(Counter(x['status'] for x in ops if x['month']=='2026-12')),'source_hashes':{n:hashlib.sha256((APP/n).read_bytes()).hexdigest() for n in ['octopus.db','manual_rentability_operations.csv','source_documents.csv','client_aliases.csv','data/FACTURACION OCTOPUS.xlsx']}}
save('summary.json',summary)
print(json.dumps(summary,ensure_ascii=False))
print('CANDIDATES',json.dumps([{k:f[k] for k in ['id','title','scope','delta','classification']} for f in docs if f['delta']!='unchanged'],ensure_ascii=False))
print('REVIEWS',json.dumps(reviews,ensure_ascii=False))
