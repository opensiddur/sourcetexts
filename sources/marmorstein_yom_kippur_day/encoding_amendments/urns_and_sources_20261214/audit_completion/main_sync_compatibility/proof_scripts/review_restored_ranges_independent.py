from pathlib import Path
from lxml import etree as E
import json,hashlib,copy,logging,sys
R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');sys.path.insert(0,str(R))
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.urn import UrnResolver
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
from opensiddur.exporter.linear import LinearData
from opensiddur.exporter.cache import XMLCache
B=Path('/home/efeins/.cache/opensiddur/urn-review-20261214/audit_completion_20261215/main_sync_compatibility');O=B/'independent_executable';P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');Q=O/'project'
T='{http://www.tei-c.org/ns/1.0}';J='{http://jewishliturgy.org/ns/jlptei/2}';X='{http://www.w3.org/XML/1998/namespace}';N={'t':T[1:-1],'j':J[1:-1]};old='urn:x-opensiddur:text:siddur:yom_kippur/daytime/maariv';new=old.replace('/maariv','/arvit');norm=lambda s:' '.join(s.split());sha=lambda b:hashlib.sha256(b).hexdigest();h=lambda p:sha(p.read_bytes());logging.basicConfig(level=logging.ERROR)
dbs={k:ReferenceDatabase(O/(k+'.db'))for k in ['baseline','candidate']};bases={'baseline':P,'candidate':Q};res={k:UrnResolver(v)for k,v in dbs.items()};src=(B/'review_ranges_independent.py').read_text();exec(src[src.index('def state('):src.index('checks=[];errors=[];todo=[]')],globals());rep=json.loads((B/'candidate/report.json').read_text());checks=[]
for row in rep['retained_place_status_corrections']:
 u=row['after']['urn'];a=res['baseline'].resolve(u);b=res['candidate'].resolve(u);assert a and len(a)==len(b)
 am={(x.project,x.file_name,x.element_path):x for x in a};bm={(x.project,x.file_name,x.element_path):x for x in b};assert am.keys()==bm.keys()
 for key,x in am.items():
  y=bm[key];assert x.model_dump()==y.model_dump();owner=x.project;before=compile_map('baseline',x);after=compile_map('candidate',y);assert words(before)==words(after)and semantic(before)==semantic(after)and words(after)
  checks.append({'urn':u,'project':owner,'file_name':x.file_name,'before_mapping':x.model_dump(),'after_mapping':y.model_dump(),'words_equal':True,'semantics_equal':True,'text':words(after),'text_sha256':sha(words(after).encode())})
assert len(checks)==41,len(checks)
p=O/'restored_context_range_checks.json';p.write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n');d=json.loads((B/'executable_review.json').read_text());d.update(restored_context_unique_URNs=26,restored_context_actual_emission_ranges=41,restored_context_actual_compiles=82,restored_context_all_mapping_words_semantics_equal=True,restored_context_no_empty_content=True,actual_total_compiles=1168)
d['evidence_sha256'][str(p)]=h(p);d['evidence_sha256'][str(Path(__file__))]=h(Path(__file__));d['runtime_source_sha256']={str(R/f):h(R/f)for f in ['opensiddur/exporter/compiler.py','opensiddur/exporter/external_compiler.py','opensiddur/exporter/refdb.py','opensiddur/exporter/urn.py','opensiddur/exporter/cache.py','opensiddur/exporter/linear.py','opensiddur/importer/scan/amendments.py']};d['limits'][0]='All26registry restorations additionally compiled in both private databases:41actual emission scopes; no empty content or semantic changes.';(B/'executable_review.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');print('PASS restored41; total1168compiles; SHA',h(B/'executable_review.json'))
for db in dbs.values():db.close()
