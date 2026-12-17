from pathlib import Path
from copy import deepcopy
import json,hashlib
from lxml import etree as E
from opensiddur.importer.scan.authoring import normalized_xml
from opensiddur.importer.heidenheim_1965.realizations import prepare_documents
from opensiddur.importer.heidenheim_1965.canonical_corrections import apply_bound_corrections
from opensiddur.importer.heidenheim_1965.units import unit_document
from opensiddur.importer.heidenheim_1965.identities import normalize_text_references
from opensiddur.importer.marmorstein_rosh_hashanah_1.build import VOLUME
from opensiddur.importer.marmorstein_rosh_hashanah_1 import PROJECTS as FIRST
from opensiddur.importer.marmorstein_rosh_hashanah_2.morning_shared import stage_documents
from opensiddur.importer.marmorstein_yom_kippur_eve.closing import resolved_data,closing_documents
from opensiddur.importer.marmorstein_yom_kippur_eve.build import normalize_document_names
from opensiddur.importer.marmorstein_yom_kippur_eve import PROJECTS as EVE
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master/sources');P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');rows=[]
def test(path,root):
 normalize_text_references(root);raw=normalized_xml(root).encode();actual=E.fromstring(raw);expected=E.parse(str(P/path)).getroot();a=hashlib.sha256(E.tostring(actual,method='c14n')).hexdigest();b=hashlib.sha256(E.tostring(expected,method='c14n')).hexdigest();rows.append({'path':str(path),'generated_c14n_sha256':a,'committed_candidate_c14n_sha256':b,'equal':a==b})
 if a!=b:
  d=C/'yigdal_producer_difference';d.mkdir(exist_ok=True);(d/(path.parent.name+'_'+path.name)).write_bytes(raw)
d=json.loads((S/'marmorstein_rosh_hashanah_1/readings.json').read_text());unit=next(u for u in d['units']if u['stem']=='yigdal');context,_=prepare_documents(unit,d)
generated=[(P/project/'yigdal.xml',unit_document(context,lang,VOLUME))for lang,project in FIRST.items()];corrections=json.loads((S/'marmorstein_rosh_hashanah_1/corrections.json').read_text())['corrections'];apply_bound_corrections(generated,d,[r for r in corrections if r['file']in{str(path.relative_to(P))for path,_ in generated}],VOLUME)
for path,root in generated:test(path.relative_to(P),root)
docs,_=stage_documents(S/'marmorstein_rosh_hashanah_2')
for path,root in docs:
 if Path(path).name in ['yigdal.xml','morning_yigdal.xml']:test(Path(path),root)
d=resolved_data(S/'marmorstein_yom_kippur_eve')
for lang,project in EVE.items():
 index=E.parse(str(P/project/'index.xml')).getroot();maariv=E.parse(str(P/project/'maariv.xml')).getroot();docs=closing_documents(index,lang,d,maariv)
 for path,root in normalize_document_names([(Path(project)/key,value)for key,value in docs.items()if key=='evening_closing_yigdal.xml']):test(path,root)
out={'status':'PASS'if all(r['equal']for r in rows)else'FAIL','documents':rows,'limits':'Targeted genuine producerstage with current reviewedinputs; no fullbook regeneration claim for prior volumes.'};(C/'yigdal_producers_v2.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
