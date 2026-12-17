from pathlib import Path
import json,hashlib,shutil
import yaml
from lxml import etree
B=Path(__file__).parent;F=B/'review_candidate_A';F.mkdir(exist_ok=True);R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');actual=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master');P=F/'staged/project';P.mkdir(parents=True,exist_ok=True)
projects=['prayerbook_for_the_day_of_atonement-heidenheim-1965-he','prayerbook_for_the_day_of_atonement-marmorstein-1965-en']
for x in (B/'staged/project').iterdir():
 out=P/x.name
 if x.name in projects:
  if out.exists():raise ValueError('Frozen candidate already exists')
  shutil.copytree(x,out)
 elif not out.exists():out.symlink_to(x.resolve(),target_is_directory=True)
for name in ['recipe_draft.json','source_pages_resolved.json','draft_render_validation.json','human_source_correction_hapiyyut.json','human_source_answer_11.json','final_metz_order_review.json','source_derivation_ledger.json','paratext_application_draft.json']:
 shutil.copyfile(B/name,F/name)
settings=F/'frozen_settings'/projects[0];settings.mkdir(parents=True,exist_ok=True)
for file in(actual/'settings'/projects[0]).glob('*.yaml'):
 cfg=yaml.safe_load(file.read_text(encoding='utf-8'));cfg.setdefault('declarations',{}).setdefault('opensiddur:rite',{})['metz']=False
 (settings/file.name).write_text(yaml.safe_dump(cfg,allow_unicode=True,sort_keys=False),encoding='utf-8')
manifest=[]
for project in projects:
 for p in sorted((P/project).glob('*.xml')):manifest.append({'path':str(p.relative_to(P)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
baseline=json.loads((B/'accepted261_xml_manifest.json').read_text(encoding='utf-8'))['files'];now={x['path']:x['sha256']for x in manifest};changed=[x['path']for x in baseline if now.get(x['path'])!=x['sha256']]
assert set(changed)=={p+'/morning_prayers_service.xml'for p in projects},changed
record={'status':'frozen_review_candidate_not_accepted','source_sha256':hashlib.sha256((F/'source_pages_resolved.json').read_bytes()).hexdigest(),'recipe_sha256':hashlib.sha256((F/'recipe_draft.json').read_bytes()).hexdigest(),'files':manifest,'xml_file_count':len(manifest),'unchanged_baseline_files':len(baseline)-len(changed),'reviewed_spine_appends':changed,'settings':[{ 'path':str(p.relative_to(F)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}for p in settings.glob('*.yaml')],'processor_files':[{ 'path':str(p.relative_to(R)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}for p in[R/'opensiddur/importer/marmorstein_yom_kippur_day/shacharit_close.py',R/'opensiddur/importer/marmorstein_yom_kippur_day/build.py',R/'opensiddur/tests/importer/test_marmorstein_yom_kippur_day_shacharit_close.py']]}
(F/'manifest.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Frozen',len(manifest),'XML; unchanged prior files',len(baseline)-len(changed))
