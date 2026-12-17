from pathlib import Path
import json,hashlib,sys,shutil
from lxml import etree
from opensiddur.importer.marmorstein_yom_kippur_day import PROJECTS
from opensiddur.importer.marmorstein_yom_kippur_day.musaf_selichot import append_to_continuation
from opensiddur.importer.marmorstein_yom_kippur_eve.build import normalize_document_names
from opensiddur.importer.scan.authoring import normalized_xml
B=Path(__file__).parent;version=sys.argv[1];I=B/('private_candidate_'+version);report=json.loads((I/'validation.json').read_text(encoding='utf-8'));assert all(v['schema']=='passed'for v in report['results'])and report['checks']=={'recipe':'passed','documentary_rows':'passed'};F=B/'presentation_candidate';P=F/'project';actual=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master');docs=[]
for result in report['results']:
 path=I/'project'/result['path'];assert hashlib.sha256(path.read_bytes()).hexdigest()==result['sha256'];docs.append((P/result['path'],etree.parse(str(path)).getroot()))
normalized=normalize_document_names(docs);outfiles=[]
for path,root in normalized:
 data=normalized_xml(root).encode('utf-8');path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data);outfiles.append({'path':str(path.relative_to(P)),'sha256':hashlib.sha256(data).hexdigest()})
for lang,project in PROJECTS.items():
 path=P/project/'musaf_continuation_service.xml';root=append_to_continuation(etree.parse(str(path)).getroot(),lang);path.write_text(normalized_xml(root),encoding='utf-8')
if not(F/'reference.db').exists():shutil.copyfile(B.parent/'musaf_s380_next/presentation_candidate/reference.db',F/'reference.db')
(F/'staging_receipt.json').write_text(json.dumps({'status':'private_unaccepted_presentation_candidate','version':version,'recipe_sha256':report['recipe_sha256'],'files':outfiles,'previous_service_amendments':['musaf_continuation_service.xml'],'accepted_prefix':429,'release_submodule_pointers_changed':False},ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Staged',len(outfiles),'new XML; acceptedpublicoutputs unchanged')
