from pathlib import Path
from lxml import etree as E
import json,hashlib
from opensiddur.importer.marmorstein_yom_kippur_day import PROJECTS
from opensiddur.importer.marmorstein_yom_kippur_day.continuation import rendered_sources,service_document,normalize_document_names,append_sequence
from opensiddur.importer.scan.authoring import normalized_xml
from opensiddur.importer.marmorstein_yom_kippur_day.shacharit_close import source_witness,amend_documents,SERVICE_URN,SERVICE_STEM,PREVIOUS_SERVICE
F=Path('/tmp/yk-day/selichot_s262_next/review_candidate_F');Q=Path('/tmp/yk-day/musaf_s324_next/accepted323_renderer_check');Q.mkdir(exist_ok=True);r=json.loads((F/'recipe_draft.json').read_text());P=F/'staged/project';docs,sources=rendered_sources(r,P,source_witness)
for lang,p in PROJECTS.items():docs.append((P/p/(SERVICE_STEM+'.xml'),service_document(r,lang,service_urn=SERVICE_URN)))
baseline=Path('/tmp/yk-day/selichot_s262_next/accepted261_master_inputs')
for lang,p in PROJECTS.items():
 docs.append((P/p/'morning_prayers_service.xml',append_sequence(E.parse(str(baseline/p/'morning_prayers_service.xml')).getroot(),lang,service_urn=SERVICE_URN,after=PREVIOUS_SERVICE)))
docs=normalize_document_names(amend_documents(docs,r,P));results=[]
for path,root in docs:
 expected=path.read_bytes();actual=normalized_xml(root).encode('UTF-8')
 row={'path':str(path.relative_to(P)),'byte_exact':actual==expected,'expected_sha256':hashlib.sha256(expected).hexdigest(),'actual_sha256':hashlib.sha256(actual).hexdigest()};results.append(row)
 if actual!=expected:
  (Q/(path.parent.name+'_'+path.name)).write_bytes(actual)
report={'status':'pass'if all(x['byte_exact']for x in results)else'changes_required','documents':len(results),'mismatches':[x for x in results if not x['byte_exact']],'results':results};(Q/'production_renderer_equivalence.json').write_text(json.dumps(report,indent=2)+'\n');print(report['status'],report['documents'],len(report['mismatches']));print([x['path']for x in report['mismatches']])
