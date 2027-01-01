import json,shutil,subprocess,hashlib
from pathlib import Path
from datetime import datetime
OUT=Path(__file__).resolve().parent
APP=next((p for p in OUT.parents if (p/'data_loader.py').is_file()),OUT.parents[1]/'app_octopus')
PREV=APP/'data/monthly_closures/runs/2026-12/2026-12-31'
DEST=APP/'data/monthly_closures/runs/2026-12/2026-12-31T2300'
DEST.mkdir(parents=True,exist_ok=True)
def read(p): return json.loads(p.read_text(encoding='utf8'))
def save(p,x): p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
r=read(OUT/'recheck.json')
ui=read(OUT/'render-observed.json')
ranks=read(PREV/'rankings.json')
checks=[]
for observed,local in zip(ui['billing'],ranks['billing'][:20]):
    ok=observed==[local['client_name'],round(local['facturacion'])]
    checks.append({'kind':'billing','client':observed[0],'match':ok})
for observed,local in zip(ui['rentability'],ranks['rentability'][:20]):
    ok=observed==[local['client_name'],round(local['rentabilidad']*100,2),round(local['facturacion_validada']),round(local['ganancia_octopus'])]
    checks.append({'kind':'rentability','client':observed[0],'match':ok})
assert len(checks)==40 and all(c['match'] for c in checks)
for key in ['billing_total','validated_net','profit','valid_operations']:
    assert ui['indicators'][key]==round(r['month'][key])
assert ui['indicators']['profitability_percent']==round(r['month']['profitability']*100,2)
assert ui['indicators']['published_clients']==118
r['render']={'status':'OK','new_deploy_required':False,'observed':ui,'ranking_checks':checks}
r['controls']={'status':'OK','same_day_suite':'29 passed in 3.08s; inherited unchanged code/data baseline','same_day_verify_sync':'24 months,118 clients; inherited unchanged baseline','suite_evidence':'../2026-12-31/pytest.log','sync_evidence':'../2026-12-31/verify-sync.log','inventory_comparison':'503 exact identities/title/size/mime/modified_time unchanged','billing_live_metadata_md5_match':True,'local_financial_hashes_match':True,'source_downloads':0,'new_operations':0,'unclassified':0,'retested':False,'reason':'No code, data or source changes since full same-day audit.'}
r['publication']={'github':'evidence publication pending','production':'SIN CAMBIOS, verified live','commit_message':'Registra recontrol cierre diciembre 23h sin cambios [skip render]','skip_deploy_reference':'https://render.com/docs/deploys#skipping-an-auto-deploy'}
r['completed_at']=datetime.now().astimezone().isoformat()
r['limitations']=['24 REVIEW unchanged, prevent CERRADO.','Cutoff before local midnight; later uploads not certified.','Monthly scoped recheck; global incremental watermark unchanged.']
save(OUT/'recheck.json',r)
oldreport=(PREV/'informe-cierre.md').read_text(encoding='utf8')
details=oldreport.split('## Validaciones necesarias por archivo',1)[1].split('## Evidencia y limites',1)[0]
details=details.replace('Canal confirmado;', 'Falta confirmar el canal;').replace('Alias canonico confirmado;', 'Falta confirmar el alias canonico;').replace('Alias confirmado;', 'Falta confirmar el alias;').replace('Ano confirmado:', 'Falta confirmar el ano:')
head=f"""# Cierre OCTOPUS — Diciembre 2026 — recontrol de las 23:00

**EN_REVISION**. Corte: {r['checked_at']}. Continuacion del cierre completo de las 20:14; no se reauditan contenidos cuya identidad y metadatos siguen iguales.

Archivos detectados en Drive: 503
Archivos ya conocidos/sin cambios: 503
Archivos nuevos: 0
Archivos modificados: 0
Duplicados confirmados: 25 (sin nuevos duplicados)
Operaciones incorporadas: 0
Operaciones validas de diciembre: 89
Excluidos/no procesar: 1
Casos REVIEW: 24 del alcance (21 en carpetas de diciembre; 26 globales)
Meses/clientes afectados por cambios: ninguno; objetivo diciembre 2026, 118 clientes publicados
Facturacion Historica cambio: NO
GitHub actualizado: evidencia pendiente de publicacion; datos sin cambios
Render actualizado y verificado: SIN CAMBIOS, verificado OK
Tiempo total: ver registro completed_at; inicio 2026-12-31T23:00:00-03:00

| Indicador | Valor |
|---|---:|
| Facturacion total | $3.389.271.997,21 |
| Facturacion con rentabilidad | $4.139.308.068,00 |
| Ganancia Octopus | $244.550.806,00 |
| Rentabilidad global | 5,9080% |

Clasificacion: 174 documentos de operaciones validas +25 duplicados +1 NO_PROCESAR +279 respaldos/instrucciones +24 REVIEW =503. Los 174 documentos abarcan noviembre, diciembre, enero y los complementarios; las operaciones validas de diciembre son89. Ninguno sin clasificar.

Diferencias nuevas: ninguna. Se mantienen las discrepancias documentales abajo. La facturacion historica y la base de rentabilidad corresponden a universos/fechas distintos; no se fuerza su igualdad.

Controles OK: 503 identidades/metadatos sin cambios; hash de base, operaciones, registro, alias y XLSX identicos al cierre anterior; metadatos y MD5 oficiales de facturacion coinciden. Se conserva evidencia de29 pruebas aprobadas y verify_sync24meses/118clientes de hoy sobre el mismo codigo y datos. No se repiten pruebas ni descargas sin cambios. Render comprobado ahora: cuatro indicadores,89operaciones,118clientes y40filas Top20 coincidentes; ficha ACMED observada sin diferencias. Despliegue Live7ed20742ec7826f0c89abe4f6524c4be70441159.

## Validaciones necesarias por archivo
"""
tail="""
## Evidencia y limites

Evidencia propia: recheck.json, inventory.json, billing-metadata.json y render-observed.json. La auditoria completa anterior y sus hashes/decisiones siguen en ../2026-12-31. No se cambiaron reglas, importes, alias ni operaciones. No se movieron archivos ni permisos. Se preserva el watermark global.

Corte anterior a medianoche: no certifica cargas posteriores. Resolver las24validaciones detalladas antes de declarar CERRADO. Dos pares comparten decision, como se indica arriba.
"""
(OUT/'informe-cierre.md').write_text(head+details+tail,encoding='utf8')
for n in ['recheck.json','inventory.json','billing-metadata.json','render-observed.json','informe-cierre.md','recheck.py','finalize.py']:
    if (OUT/n).resolve() != (DEST/n).resolve(): shutil.copy2(OUT/n,DEST/n)
closure=read(APP/'data/monthly_closures/2026-12.json')
closure['latest_recheck']={'checked_at':r['checked_at'],'completed_at':r['completed_at'],'status':'EN_REVISION','documents':503,'new':0,'modified':0,'review':24,'financial_changes':False,'render':'OK, unchanged production verified','evidence':'runs/2026-12/2026-12-31T2300/recheck.json','report':'runs/2026-12/2026-12-31T2300/informe-cierre.md'}
save(APP/'data/monthly_closures/2026-12.json',closure)
print(json.dumps({'render_rows_matched':len(checks),'status':'EN_REVISION','evidence':str(DEST),'completed_at':r['completed_at']},ensure_ascii=False))
