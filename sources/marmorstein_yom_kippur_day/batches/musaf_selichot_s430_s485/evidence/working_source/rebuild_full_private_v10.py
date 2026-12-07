from pathlib import Path
import hashlib,json,shutil
from opensiddur.importer.marmorstein_yom_kippur_day import BOOK,PROJECTS
from opensiddur.importer.marmorstein_yom_kippur_day.musaf_selichot import BATCH
from opensiddur.importer.marmorstein_yom_kippur_day.build import main
B=Path(__file__).parent;F=B/'full_private_rebuild_v10';F.mkdir(exist_ok=True);S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master/sources');P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');source=F/'sources'/BOOK;source.mkdir(parents=True,exist_ok=True)
for p in(S/BOOK).iterdir():
 if p.name=='batches':continue
 if not(source/p.name).exists():(source/p.name).symlink_to(p,target_is_directory=p.is_dir())
(source/'batches').mkdir(exist_ok=True)
for p in(S/BOOK/'batches').iterdir():
 if p.name==Path(BATCH).name:continue
 if not(source/'batches'/p.name).exists():(source/'batches'/p.name).symlink_to(p,target_is_directory=True)
batch=source/BATCH;batch.mkdir(exist_ok=True);raw=(B/'recipe_candidate_v9.json').read_bytes();recipe=json.loads(raw);digest=hashlib.sha256(raw).hexdigest();(batch/'resolved.json').write_bytes(raw);(batch/'encoding_recipe.json').write_text(json.dumps(dict(recipe,resolved_sha256=digest),ensure_ascii=False,indent=2)+'\n',encoding='utf-8');(batch/'source_approval.json').write_text(json.dumps({'status':'approved_source_only','working_readings_sha256':digest,'frozen_source_sha256':hashlib.sha256((B/'source_pages_working_v4.json').read_bytes()).hexdigest(),'scope':'PRIVATE integration preflight only; allsourcewords independentlyclosed. No finalencoding or presentation acceptance or production promotion claimed.'},indent=2)+'\n',encoding='utf-8')
original={};dest=F/'project';dest.mkdir(exist_ok=True)
for project in PROJECTS.values():
 if(dest/project).exists():raise ValueError('Private destination already exists')
 shutil.copytree(P/project,dest/project)
 for p in(dest/project).glob('*.xml'):original[str(p.relative_to(dest))]=hashlib.sha256(p.read_bytes()).hexdigest()
(F/'originals.json').write_text(json.dumps(original,indent=2)+'\n',encoding='utf-8');main(['--source-root',str(F/'sources'),'--project-directory',str(dest)])
expected=json.loads((B/'private_candidate_v10/validation.json').read_text(encoding='utf-8'))['results'];mismatches=[q['path']for q in expected if hashlib.sha256((dest/q['path']).read_bytes()).hexdigest()!=q['sha256']];allowed={p+'/musaf_continuation_service.xml'for p in PROJECTS.values()};changed=[name for name,sha in original.items()if name not in allowed and hashlib.sha256((dest/name).read_bytes()).hexdigest()!=sha];new=set(str(p.relative_to(dest))for proj in PROJECTS.values()for p in(dest/proj).glob('*.xml'))-set(original);assert new=={q['path']for q in expected}
# Exact predecessor service is the only accepted-data amendment.
from lxml import etree
from opensiddur.importer.marmorstein_yom_kippur_day.musaf_selichot import append_to_continuation
from opensiddur.importer.scan.authoring import normalized_xml
from opensiddur.importer.marmorstein_yom_kippur_eve.build import normalize_document_names
for rel in allowed:
 expected_prior=append_to_continuation(etree.parse(str(P/rel)).getroot(),'he'if'heidenheim'in rel else'en');rendered=normalize_document_names([(dest/rel,expected_prior)])[0][1];assert(dest/rel).read_text(encoding='utf-8')==normalized_xml(rendered)
report={'status':'pass'if not mismatches and not changed else'fail','recipe_sha256':digest,'new_candidate_mismatches':mismatches,'earlier_unapproved_changes':changed,'earlier_xml':len(original),'earlier_unchanged_xml':len(original)-len(allowed),'approved_predecessor_append_files':sorted(allowed),'new_xml':len(new),'final_xml':len(original)+len(new),'release_submodule_pointers_untouched':True,'production_modified':False};(F/'equivalence.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(report,flush=True);assert not mismatches and not changed
