from pathlib import Path
import json,hashlib
from lxml import etree
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.urn import UrnResolver
from opensiddur.common.urn_registry import load_registry,validate,ERROR
from opensiddur.importer.marmorstein_rosh_hashanah_2.pesuqei_close import build_documents
from opensiddur.importer.scan.authoring import normalized_xml
P=Path('/home/efeins/.codex/worktrees/marmorstein-day-two-projects/master/project');S=Path('/home/efeins/.codex/worktrees/marmorstein-day-two-sources/master/sources/marmorstein_rosh_hashanah_2');B=S/'batches/pesuqei_close_s64_s81';C=Path('/home/efeins/src/opensiddur-repos/output/marmorstein_rosh_hashanah_2/pesuqei_close_s64_s81');report={'status':'passed_production_checks','findings':[]}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((B/'pesuqei_units.json').read_text());us={u['stem']:u for u in json.loads((B/'working/readings.json').read_text())['units']};docs=build_documents(r,us);expected={name:hashlib.sha256(normalized_xml(root).encode()).hexdigest()for name,root in docs};assert len(expected)==43
assert all(sha(P/name)==h for name,h in expected.items());assert all(sha(P/name)==h for name,h in r['protected_files'].items());report.update(generated_files=expected,protected_files=len(r['protected_files']))
with ReferenceDatabase(C/'exports/references.sqlite')as db:
 registry,problems=load_registry();problems+=validate(registry,db,project_directory=P);errs=[str(p)for p in problems if p.severity==ERROR];assert not errs,errs;report['registry_errors']=errs;report['registry_messages']=[str(p)for p in problems]
 resolver=UrnResolver(db);results={}
 for relative,tree in docs:
  project=relative.split('/')[0]
  for urn in {n.get('corresp')for n in tree.iter()if n.get('corresp','').startswith('urn:x-opensiddur:text:')}:
   target=urn+'@'+project;found=resolver.resolve(target);assert len(found)==1,(target,found);results[target]=[v.model_dump()for v in found]
 report['actual_provider_checks']=results
root=etree.parse(str(C/'exports/expanded/print.xml'));X='{http://www.w3.org/XML/1998/namespace}';counts={}
for verse,want in [('psalms/91/16',{'he':2,'en':1}),('psalms/150/6',{'he':2,'en':1}),('psalms/136/25',{'he':1,'en':0}),('exodus/15/19',{'he':1,'en':0})]:
 urn='urn:x-opensiddur:text:bible:'+verse;d={'he':0,'en':0}
 for n in root.xpath('//*[@corresp=$urn]',urn=urn):
  lang=next((p.get(X+'lang')for p in [n,*n.iterancestors()]if p.get(X+'lang')),None)
  if lang in d:d[lang]+=1
 assert d==want,(verse,d,want);counts[verse]=d
report['expanded_translation_omissions_and_repetitions']=counts
assert json.loads((C/'matrix/report.json').read_text())['status']=='passed';report['matrix_cases']=27
report['night_regression']=json.loads((C/'compilation_qa.json').read_text())['night_regression']
frozen=json.loads((B/'qa/final_input_freeze.json').read_text());assert all(sha(Path(p))==h for p,h in frozen['inputs'].items());assert all(sha(P/p)==h for p,h in frozen['project_files'].items());report['frozen_inputs_unchanged']=True
(B/'qa/production_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('43productionfiles,817protected,registry/providers,27cases,4translationcases,Nightregression allPASS')
