from pathlib import Path
import json,hashlib,sys
from opensiddur.importer.marmorstein_yom_kippur_day.musaf_continuation import documentary_views
from opensiddur.importer.marmorstein_yom_kippur_day.continuation import validate_documentary_recipe
from opensiddur.importer.marmorstein_yom_kippur_day import PROJECTS
from opensiddur.importer.scan.authoring import normalized_xml,apply_corrections
from opensiddur.importer.marmorstein_yom_kippur_day.musaf_continuation import documentary_rows
from opensiddur.importer.marmorstein_yom_kippur_day.musaf_selichot import SERVICE_URN,service_document,source_witness
from opensiddur.importer.util.validation import validate
B=Path(__file__).parent;f=Path(sys.argv[1]) if len(sys.argv)>1 else B/'recipe_canonical_draft.json';r=json.loads(f.read_text());D=B/(sys.argv[2] if len(sys.argv)>2 else 'integrated_semantic_draft')/'project';D.mkdir(parents=True,exist_ok=True);results=[];sources={}
for u in r['units']:
 for lang in u['languages']:
  p=D/PROJECTS[lang]/(u['stem']+'.xml');p.parent.mkdir(parents=True,exist_ok=True)
  try:
   root=source_witness(u,lang);key=PROJECTS[lang]+'/'+u['stem']+'.xml';apply_corrections({key:root},[c for c in r.get('corrections',[])if c['file']==key]);data=normalized_xml(root).encode();p.write_bytes(data);ok,err=validate(p);assert ok,err;sources[(lang,u['stem'])]=root;results.append({'path':str(p.relative_to(D)),'sha256':hashlib.sha256(data).hexdigest(),'schema':'passed'})
  except Exception as e:results.append({'path':str(p.relative_to(D)),'schema':'failed','error':str(e)})
checks={}
if all(x['schema']=='passed'for x in results):
 try:validate_documentary_recipe(r,sources);checks['recipe']='passed'
 except Exception as e:checks['recipe']=str(e)
 try:
  row_documents,rows,service_recipe,records=documentary_rows(*documentary_views(r,sources),D,service_urn=SERVICE_URN);validate_documentary_recipe(service_recipe,{**sources,**rows});checks['documentary_rows']='passed'
  (D.parent/'row_membership.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
  for path,root in row_documents:
   data=normalized_xml(root).encode();path.write_bytes(data);ok,err=validate(path);assert ok,err;results.append({'path':str(path.relative_to(D)),'sha256':hashlib.sha256(data).hexdigest(),'schema':'passed'})
 except Exception as e:checks['documentary_rows']=str(e);service_recipe=r
 for lang in PROJECTS:
  p=D/PROJECTS[lang]/'musaf_selichot_service.xml'
  try:
   root=service_document(service_recipe,lang);data=normalized_xml(root).encode();p.write_bytes(data);ok,err=validate(p);assert ok,err;results.append({'path':str(p.relative_to(D)),'sha256':hashlib.sha256(data).hexdigest(),'schema':'passed'})
  except Exception as e:results.append({'path':str(p.relative_to(D)),'schema':'failed','error':str(e)})
report={'status':'private_semantic_draft_not_accepted','recipe_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'results':results,'checks':checks,'remaining':['independent final encoding review','final validation and conditional QA','final PDF/HTML builds and independent review']};(D.parent/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(len(results),'XML files;',sum(v['schema']=='passed'for v in results),'passed');print(json.dumps([v for v in results if v['schema']!='passed'],ensure_ascii=False,indent=2));print(checks)
