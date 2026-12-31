# Evidencia del cierre de diciembre 2026

Estado: **EN_REVISION**. El informe legible es `informe-cierre.md`; la evidencia principal es `closure.json` y `review-validation.json`.

El inventario contiene 503 documentos: 174 documentos de operaciones validas en todo el alcance, 25 duplicados, 1 no procesar, 279 respaldos/instrucciones y 24 REVIEW. Las operaciones validas de diciembre son 89; no confundirlas con los documentos de meses adyacentes. En las carpetas de diciembre hay 237 archivos y 21 REVIEW.

`identity-checks.json` es la clasificacion definitiva de identidad: 257 coincidencias con el baseline, 244 hashes de cierre previo con metadatos vivos sin cambios y 2 descargas oficiales verificadas. Los campos `delta` de `document-audit.json` y `summary.json` son el diagnostico preliminar anterior a normalizar/reconciliar metadatos; no equivalen a cambios de contenido. No se confirmaron modificaciones de contenido.

`billing-reconciliation.json` compara las 217 filas de diciembre de la fuente oficial y la base. `financial-invariants.json` prueba que todas las tablas economicas quedaron identicas y enumera las cuatro notas de credito que la regla vigente excluye del indicador positivo de 213 filas. `rankings.json` guarda los rankings completos; `render-comparison.json` compara los 40 lugares de ambos Top 20 publicados.

El commit de datos es `15ad34ff85765024aac12a8a10779f1f0c690759`. El commit posterior solo versiona evidencia. `render-deploy-core.txt` conserva el despliegue Live y el resultado del control completo de fuente viva ejecutado por Render. El inventario fue comprobado nuevamente sin cambios a las 23:11:43 UTC. No certifica cargas posteriores ni el cierre del dia a medianoche.

Para reproducir controles numericos, usar el codigo y la base del commit de datos, ejecutar `python -m pytest tests -q` y `python scripts/verify_sync.py --skip-live-billing --as-of 2026-12-31`. El ultimo comando verifica integridad/manifiesto y reconciliacion global; la identidad de la fuente al momento del cierre queda congelada en `billing-metadata.json` y los logs del build. Ejecutar con fuente viva sin `--skip-live-billing` puede detectar cambios legitimos posteriores.

`deep_check.py` puede ejecutarse desde esta carpeta sobre el checkout del commit auditado para reproducir la comparacion de fuente/base y la identidad de duplicados. Los demas scripts conservan el procedimiento de la ejecucion; `prepare_evidence.py` y `build_report.py` escriben estado/evidencia y no deben ejecutarse como controles de solo lectura. Los dos archivos originales descargados estan en `C:/Users/Luciano/OneDrive/Documentos/OCTOPUS/outputs/monthly_closure_2026-12/`; tambien pueden recuperarse por sus Drive ID y verificarse contra los SHA256 persistidos. No se incluyeron credenciales ni enlaces temporales de descarga.

Las decisiones humanas previas se respetaron. ASHI ya tiene cuadro validado: su REVIEW restante corresponde exclusivamente a la captura FC132 frente a FC131, no a la identidad del cliente ni a un cuadro faltante. Grupo L sigue esperando cuadros no confeccionados. Las revisiones historicas de LX julio y Ovniplast agosto permanecen fuera de este alcance y no se declararon resueltas.
