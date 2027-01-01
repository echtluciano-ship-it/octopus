import json,hashlib,csv,subprocess
from pathlib import Path
from datetime import datetime
OUT=Path(__file__).resolve().parent
APP=next((p for p in OUT.parents if (p/'data_loader.py').is_file()),OUT.parents[1]/'app_octopus')
old=json.loads((APP/'data/monthly_closures/2026-12.json').read_text(encoding='utf8'))
prior=json.loads((APP/'data/monthly_closures/runs/2026-12/2026-12-31/inventory.json').read_text(encoding='utf8'))
live=json.loads((OUT/'inventory.json').read_text(encoding='utf8'))
live['supplemental']=live.pop('outside')
fields=['id','title','mime_type','size','modified_time']
deltas=[]
for scope,group in live.items():
    prev={f['id']:f for f in prior[scope]['files']}
    now={f['id']:f for f in group['files']}
    for id in sorted(prev.keys()|now.keys()):
        if id not in prev or id not in now: deltas.append({'scope':scope,'id':id,'kind':'added' if id not in prev else 'removed'})
        elif any(prev[id].get(k)!=now[id].get(k) for k in fields): deltas.append({'scope':scope,'id':id,'kind':'modified','fields':{k:[prev[id].get(k),now[id].get(k)] for k in fields if prev[id].get(k)!=now[id].get(k)}})
hashes={n:hashlib.sha256((APP/n).read_bytes()).hexdigest() for n in old['sources']['sha256']}
hash_matches={n:h==old['sources']['sha256'][n] for n,h in hashes.items()}
billing=json.loads((OUT/'billing-metadata.json').read_text(encoding='utf8'))
billmatch=all(billing.get(k)==old['sources']['official_billing'].get(k) for k in fields+['md5_checksum'])
docs=[f for g in live.values() for f in g['files'] if f['mime_type']!='application/vnd.google-apps.folder']
reg={r['drive_id']:r for r in csv.DictReader((APP/'source_documents.csv').open(encoding='utf-8-sig'))}
from collections import Counter
statuses=Counter(reg[f['id']]['status'] if f['id'] in reg else 'UNCLASSIFIED' for f in docs)
summary={'period':'2026-12','status':'EN_REVISION','checked_at':datetime.now().astimezone().isoformat(),'prior_closure':str(APP/'data/monthly_closures/2026-12.json'),'start_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=APP,text=True).strip(),'documents':len(docs),'scope_counts':{s:len(g['files']) for s,g in live.items()},'inventory_deltas':deltas,'official_billing_unchanged':billmatch,'local_hashes':hashes,'local_hash_matches':hash_matches,'document_statuses':dict(statuses),'month':old['month'],'review_documents':old['review_validation'],'previous_checks':old['checks'] if 'checks' in old else None,'business_changes':False,'note':'Continuation of full same-day closure. Reuse unchanged source identities, classifications, tests and reconciliations; no duplicate financial processing.'}
(OUT/'recheck.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in summary.items() if k not in ['review_documents','previous_checks','local_hashes']},ensure_ascii=False,indent=2))
assert not deltas
assert billmatch and all(hash_matches.values())
assert len(docs)==503 and statuses['REVISION']==24 and 'UNCLASSIFIED' not in statuses
