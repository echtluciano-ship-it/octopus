import sys,json,csv,sqlite3,hashlib
from pathlib import Path
from collections import Counter
OUT=Path(__file__).resolve().parent;APP=next((p for p in OUT.parents if (p/'data_loader.py').is_file()),OUT.parents[1]/'app_octopus');sys.path.insert(0,str(APP))
import data_loader as dl
def save(n,x):(OUT/n).write_text(json.dumps(x,ensure_ascii=False,indent=2,default=str),encoding='utf8')
reg={r['drive_id']:r for r in csv.DictReader((APP/'source_documents.csv').open(encoding='utf-8-sig'))}
docs=json.loads((OUT/'document-audit.json').read_text(encoding='utf8'));ids={f['id'] for f in docs}
issues=[];duplicates=[]
for f in docs:
 r=reg.get(f['id'],{})
 if r.get('status')=='DUPLICADO':
  target=reg.get(r['duplicate_of'],{});reason=r['duplicate_reason'];matched=bool(target) and ((reason=='SAME_SHA256' and r['sha256']==target['sha256'] and r['sha256']) or (reason=='IDENTICAL_DECODED_PIXELS' and r['visual_sha256']==target['visual_sha256'] and r['visual_sha256']))
  duplicates.append({'drive_id':f['id'],'duplicate_of':r['duplicate_of'],'reason':reason,'verified':bool(matched)})
  if not matched:issues.append({'type':'DUPLICATE_UNPROVEN','id':f['id']})
dl.ALIAS_BY_KEY=dl.load_alias_map()
mem=sqlite3.connect(':memory:');dl.reset_schema(mem);dl.seed_aliases(mem);dl.load_billing(mem)
with sqlite3.connect(f'file:{APP / "octopus.db"}?mode=ro',uri=True) as c:
 c.row_factory=sqlite3.Row
 cols=[r[1] for r in c.execute('pragma table_info(billing_operations)') if r[1] not in ['id','source']]
 q='select '+','.join(cols)+" from billing_operations where month='2026-12'"
 expected=Counter(tuple(r) for r in mem.execute(q));actual=Counter(tuple(r) for r in c.execute(q))
 billing={'source_md5':hashlib.md5((APP/'data/FACTURACION OCTOPUS.xlsx').read_bytes()).hexdigest(),'source_rows':sum(expected.values()),'database_rows':sum(actual.values()),'missing':list((expected-actual).elements()),'unexpected':list((actual-expected).elements())}
 mem.row_factory=sqlite3.Row
 billing['source_issues']=[dict(r) for r in mem.execute('select * from data_quality_issues')]
 save('billing-reconciliation.json',billing)
 valid=[dict(r) for r in c.execute("select * from rentability_operations where month='2026-12' and status like 'OK%' and billed_amount>0 and octopus_profit is not null")]
 outside=[]
 for r in valid:
  if not r['source_drive_id'] or r['source_drive_id'] not in reg:issues.append({'type':'MISSING_SOURCE_IDENTITY','operation':r})
  elif r['source_drive_id'] not in ids:outside.append({'operation':r,'registry':reg[r['source_drive_id']]})
 save('outside-folder-sources.json',outside)
 support=[dict(r) for r in c.execute("select original_client_name,channel,operation_date,billed_amount,octopus_profit,source_drive_id,reference,note from rentability_operations where month='2026-12' and (client_key like '%ASHI%' or client_key like '%ALIMENTO%' or client_key like '%TEYLEM%' or client_key like '%FORAIN%' or client_key like '%LOGISTICAL%' or client_key like '%EQUIS%' or status='REVISION')")]
 save('review-crossmatch-operations.json',support)
 save('duplicate-checks.json',duplicates);save('integrity-issues.json',issues)
 print(json.dumps({'billing':{k:v for k,v in billing.items() if k!='source_issues'},'billing_quality_issues':billing['source_issues'],'duplicates':len(duplicates),'duplicate_failures':sum(not r['verified'] for r in duplicates),'identity_issues':issues,'outside_sources':outside,'review_crossmatches':support},ensure_ascii=False,indent=2))
