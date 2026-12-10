from pathlib import Path
import sys,json,hashlib,shutil
from lxml import etree
B=Path(__file__).parent;sys.path.insert(0,str(B))
from opensiddur.importer.marmorstein_yom_kippur_day.shacharit_close import source_witness,service_document,amend_documents,SERVICE_URN,SERVICE_STEM,PREVIOUS_SERVICE
from opensiddur.importer.marmorstein_yom_kippur_day import PROJECTS
from opensiddur.importer.marmorstein_yom_kippur_day.continuation import rendered_sources,validate_documentary_recipe,validate_batch_isolation,validate_amended_batch_isolation,append_sequence
from opensiddur.importer.marmorstein_yom_kippur_eve.build import normalize_document_names
from opensiddur.importer.scan.authoring import normalized_xml
from opensiddur.importer.util.validation import validate
P=B/'staged/project';actual=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');P.mkdir(parents=True,exist_ok=True)
for project in actual.iterdir():
 if not project.is_dir():continue
 target=P/project.name
 if project.name not in PROJECTS.values():
  if not target.exists():target.symlink_to(project,target_is_directory=True)
 elif not target.exists():shutil.copytree(project,target)
recipe=json.loads((B/'recipe_draft.json').read_text(encoding='utf-8'))
def renderer(unit,lang):
 try:return source_witness(unit,lang)
 except Exception:
  print('FAILED SOURCE',unit['stem'],lang,flush=True);raise
docs,sources=rendered_sources(recipe,P,renderer)
validate_documentary_recipe(recipe,sources)
batch=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master/sources/marmorstein_yom_kippur_day/batches/shacharit_close_torah_s262_s323')
validate_batch_isolation(recipe,batch,P,sources)
for lang,project in PROJECTS.items():
 docs.append((P/project/(SERVICE_STEM+'.xml'),service_document(recipe,lang)))
 docs.append((P/project/'morning_prayers_service.xml',append_sequence(etree.parse(str(B/'accepted261_master_inputs'/project/'morning_prayers_service.xml')).getroot(),lang,service_urn=SERVICE_URN,after=PREVIOUS_SERVICE)))
docs=amend_documents(docs,recipe,P)
validate_amended_batch_isolation(recipe,batch,P,docs)
previous=json.loads((B/'draft_render_validation.json').read_text(encoding='utf-8'))
previous_valid={x['path']:x['sha256']for x in previous['files']}
errors=[];files=[];newly_validated=0;unchanged_validated=0
for path,root in normalize_document_names(docs):
 text=normalized_xml(root);relative=str(path.relative_to(P));digest=hashlib.sha256(text.encode()).hexdigest()
 if previous_valid.get(relative)==digest and path.read_text(encoding='utf-8')==text:
  ok,errs=True,[];unchanged_validated+=1
 else:ok,errs=validate(text);newly_validated+=1
 if not ok:errors.append({'path':str(path.relative_to(P)),'errors':errs});continue
 path.write_text(text,encoding='utf-8');files.append({'path':str(path.relative_to(P)),'sha256':hashlib.sha256(text.encode()).hexdigest()})
(B/'draft_render_validation.json').write_text(json.dumps({'status':'provisional_not_accepted','schema_errors':errors,'files':files,'newly_validated':newly_validated,'unchanged_previously_validated':unchanged_validated},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if errors:raise ValueError(str(errors)[:4000])
print('Provisional schema-valid XML',len(files),flush=True)
