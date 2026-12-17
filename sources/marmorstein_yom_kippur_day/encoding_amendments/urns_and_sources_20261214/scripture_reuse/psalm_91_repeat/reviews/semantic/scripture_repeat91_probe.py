from pathlib import Path
from copy import deepcopy
from lxml import etree as E
import json,hashlib,re
O=Path('/tmp/next_scripture_audit_20261215/repeat91_probe');O.mkdir(exist_ok=True);P=O/'project';P.mkdir(exist_ok=True);actual=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master/sources/marmorstein_yom_kippur_day/batches/pesuqei_s26_s57');HE='prayerbook_for_the_day_of_atonement-heidenheim-1965-he';EN='prayerbook_for_the_day_of_atonement-marmorstein-1965-en';T='http://www.tei-c.org/ns/1.0';J='http://jewishliturgy.org/ns/jlptei/2';Q='http://jewishliturgy.org/ns/processing';ns={'t':T,'p':Q}
import opensiddur.common.constants as K
K.PROJECT_DIRECTORY=P;K.INDEX_DB_DIRECTORY=O/'db';K.INDEX_DB_DIRECTORY.mkdir(exist_ok=True)
from opensiddur.importer.marmorstein_yom_kippur_day.pesuqei import source_witness
from opensiddur.importer.scan.authoring import normalized_xml
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
from opensiddur.exporter.linear import LinearData
for proj in [HE,EN]:
 (P/proj).mkdir(exist_ok=True);(P/proj/'psalm_91.xml').write_bytes((actual/proj/'psalm_91.xml').read_bytes())
recipe=json.loads((S/'encoding_recipe.json').read_text());unit=deepcopy(next(u for u in recipe['units']if u['stem']=='psalm_91_repeat'));seg=unit['languages']['he'][0];seg['canonical']='urn:x-opensiddur:text:bible:psalms/91/16'
for key in ['corresp','source','reference_unit','chapter_corresp']:seg.pop(key,None)
new=source_witness(unit,'he');newxml=normalized_xml(new);(O/'proposed_repeat.xml').write_text(newxml);(O/'proposed_unit.json').write_text(json.dumps(unit,ensure_ascii=False,indent=2)+'\n');target=unit['urn']+'@'+HE;(P/'audit').mkdir(exist_ok=True)
root=E.Element('{'+T+'}div',nsmap={'tei':T,'j':J});root.set('{http://www.w3.org/XML/1998/namespace}lang','he');E.SubElement(root,'{'+J+'}transclude',target=target);(P/'audit/spine.xml').write_bytes(E.tostring(root))
def words(n):return' '.join(''.join(n.itertext()).split())
results=[]
with ReferenceDatabase(O/'db/ref.sqlite')as db:
 for proj in [HE,EN]:db.sync_file('psalm_91.xml',proj,P)
 for case,raw in [('before',(actual/HE/'psalm_91_repeat.xml').read_bytes()),('after',newxml.encode())]:
  (P/HE/'psalm_91_repeat.xml').write_bytes(raw);db.sync_file('psalm_91_repeat.xml',HE,P)
  for parallel in [False,True]:
   ld=LinearData(project_priority=[HE],parallel_projects=[EN]if parallel else[]);ld.xml_cache.base_path=P
   rs=ExternalCompilerProcessor('audit','spine.xml',linear_data=ld,reference_database=db).process();out=E.Element('result')
   for n in rs:out.append(n)
   ens=out.xpath('.//p:parallelItem[@role="parallel"]',namespaces=ns);prim=out.xpath('.//p:parallelItem[@role="primary"]',namespaces=ns);report={'case':case,'parallel':parallel,'compiled_text':words(out),'primary_items':[words(n)for n in prim],'parallel_items':[words(n)for n in ens],'unresolved_calls':len(out.xpath('.//j:transclude',namespaces={'j':J}))};results.append(report);(O/(case+('_parallel'if parallel else'_he')+'.xml')).write_bytes(E.tostring(out,pretty_print=True))
 # Real paired service scope: EN has no repeat occurrence.
 service='urn:x-opensiddur:text:siddur:audit/psalm91_sequence'
 for proj in [HE,EN]:
  rr=E.Element('{'+T+'}div',nsmap={'tei':T,'j':J},corresp=service);rr.set('{http://www.w3.org/XML/1998/namespace}lang','he'if proj==HE else'en')
  seq=['urn:x-opensiddur:text:bible:psalms/91/15',*([unit['urn']]if proj==HE else[]),'urn:x-opensiddur:text:bible:psalms/91/16']
  for u in seq:E.SubElement(rr,'{'+J+'}transclude',target=u+'@'+proj)
  (P/proj/'paired_service.xml').write_bytes(E.tostring(rr));db.sync_file('paired_service.xml',proj,P)
 root.find('{'+J+'}transclude').set('target',service+'@'+HE);(P/'audit/spine.xml').write_bytes(E.tostring(root))
 for case,raw in [('paired_before',(actual/HE/'psalm_91_repeat.xml').read_bytes()),('paired_after',newxml.encode())]:
  (P/HE/'psalm_91_repeat.xml').write_bytes(raw);db.sync_file('psalm_91_repeat.xml',HE,P);ld=LinearData(project_priority=[HE],parallel_projects=[EN]);ld.xml_cache.base_path=P;rs=ExternalCompilerProcessor('audit','spine.xml',linear_data=ld,reference_database=db).process();out=E.Element('result')
  for node in rs:out.append(node)
  ens=out.xpath('.//p:parallelItem[@role="parallel"]',namespaces=ns);prim=out.xpath('.//p:parallelItem[@role="primary"]',namespaces=ns)
  results.append({'case':case,'parallel':True,'primary_items':[words(n)for n in prim],'parallel_items':[words(n)for n in ens],'compiled_text':words(out),'unresolved_calls':len(out.xpath('.//j:transclude',namespaces={'j':J}))});(O/(case+'.xml')).write_bytes(E.tostring(out,pretty_print=True))
(O/'report.json').write_text(json.dumps({'scope':'Private isolated DB/raw actualcompiler probe, not fullbook orpresentationacceptance','results':results},ensure_ascii=False,indent=2)+'\n');print(json.dumps(results,ensure_ascii=False,indent=2))
