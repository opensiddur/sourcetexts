from pathlib import Path
import json,hashlib,subprocess
S=Path('/home/efeins/.codex/worktrees/marmorstein-day-two-sources/master/sources/marmorstein_rosh_hashanah_2');B=S/'batches/pesuqei_close_s64_s81'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
old=json.loads((S/'pages.json').read_text(encoding='utf-8'));before=sha(S/'pages.json');corrections=json.loads((S/'page_corrections.json').read_text(encoding='utf-8'));pages=json.loads((B/'working/adjudicated_pages.json').read_text(encoding='utf-8'))['pages']
for page in pages:
 scan=page['scan'];facing=None if scan>=80 else scan if scan%2==0 else scan-2
 # Corrections are keyed by zero-based leaf; the paired scan's leaf is scan or scan-2.
 evidence={'reader':'Primary, blind independent and source-closure readers; human adjudications where recorded','method':'Complete scan and layout review, pesuqei_close_s64_s81','scan_page':scan,'source_review':'batches/pesuqei_close_s64_s81/human_source_closure.json','scope':'Verified printed label, language and physical facing layout'}
 if scan>=80:evidence['columns']={'left':'en','right':'he'}
 corrections[str(scan-1)]={'printed_page':str(page['printed_page']),'language':page['language'],'facing_leaf':facing,'evidence':evidence}
write(S/'page_corrections.json',corrections)
subprocess.run(['/home/efeins/.codex/worktrees/marmorstein-day-two-processor/master/.venv/bin/python','-m','opensiddur.importer.marmorstein_rosh_hashanah_2.download','--regenerate','--source-root',str(S.parent)],check=True,cwd='/home/efeins/.codex/worktrees/marmorstein-day-two-processor/master')
new=json.loads((S/'pages.json').read_text(encoding='utf-8'));oldmap={p['scan_page']:p for p in old['pages']};newmap={p['scan_page']:p for p in new['pages']};assert len(newmap)==385
for scan in range(1,386):
 if not 64<=scan<=81:assert oldmap[scan]==newmap[scan],scan
 else:
  row=newmap[scan];src=next(p for p in pages if p['scan']==scan);assert row['printed_page']==str(src['printed_page']);assert row['language']==src['language'];assert row['ia_leaf']==scan-1;assert row['facs']==oldmap[scan]['facs']
  if scan>=80:assert row['language']=='mul'and row['facing_scan_page']is None
  else:assert newmap[row['facing_scan_page']]['facing_scan_page']==scan
write(B/'qa/inventory_metadata_update.json',{'status':'metadata_only_update_pending_independent_check','before_pages_sha256':before,'after_pages_sha256':sha(S/'pages.json'),'corrections_sha256':sha(S/'page_corrections.json'),'changed_scans':list(range(64,82)),'unchanged_other367_scans':True,'facs_urls_unchanged':True,'source_prayer_and_project_and_export_artifacts_unchanged':True,'same_physical_bilingual_scans':[80,81],'source_metadata_used_for_exports':'Exact labels and language-specific fragments were already verified in the approved recipe and source image manifest; this only fills the global inventory.'})
print('Verified global metadata64–81 regenerated; other367 rows andallfacs URLs unchanged.')
