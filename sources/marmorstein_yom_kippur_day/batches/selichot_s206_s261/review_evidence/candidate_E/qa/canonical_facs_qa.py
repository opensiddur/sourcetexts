"""Explicit actual reuse proof for eight Exodus and two bounded Aseh phrase cases."""
from pathlib import Path
import json,tempfile,hashlib,re,unicodedata,logging
from lxml import etree as E
from copy import deepcopy
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.urn import UrnResolver
from opensiddur.exporter.settings import load_default_settings
from opensiddur.exporter.linear import LinearData,ErrorReading
from opensiddur.exporter.cache import XMLCache
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
logging.disable(logging.WARNING);Q=Path(__file__).parent;B=Q.parent;S=B/'staged/project';r=json.loads((B/'evidence/recipe_draft.json').read_text());T='{http://www.tei-c.org/ns/1.0}';ns={'t':T[1:-1]};norm=lambda s:re.sub(r'\s+([.,:;!?])',r'\1',re.sub(r'\s+',' ',unicodedata.normalize('NFKD',s)).strip());outcomes=[];errors=[]
with tempfile.TemporaryDirectory(prefix='E-ten-facs-private-') as temp:
 with ReferenceDatabase(Path(temp)/'private.sqlite') as db:
  projects={}
  for f in json.loads((B/'frozen_xml_manifest.json').read_text())['files']:
   project,name=f['path'].split('/',1);db.index_file(S/f['path'],project,name);projects['he' if project.endswith('-he') else 'en']=project
  resolver=UrnResolver(db);u=next(u for u in r['units'] if u['stem']=='vayaavor_printing_206')
  for lang,project in projects.items():
   qq=[q for seg in u['languages'][lang] for f in seg['fragments'] for q in f.get('quotations',[])];body=norm(next(q['text'] for q in qq if q['source_reference'].endswith('/34/6') and ('אֵל' in q['text'] if lang=='he' else 'merciful' in q['text'])));cut=body.index(norm('אֶֽרֶךְ' if lang=='he' else 'slow to anger'));v7=norm(next(q['text'] for q in qq if q['source_reference'].endswith('/34/7')));n=v7.index(norm('וְנַקֵּה' if lang=='he' else 'and purifies'));phrase=next(x for x in r['source_phrase_spans'] if x['language']==lang);page=['https://archive.org/download/mahzor-lyom-kipur-jenny-marmorstein-1965/page/n'+('205' if lang=='he' else '206')+'.jpg','105'];phrasepage=['https://archive.org/download/mahzor-lyom-kipur-jenny-marmorstein-1965/page/n'+('255' if lang=='he' else '256')+'.jpg','130']
   cases=[('urn:x-opensiddur:text:bible:exodus/34/6/b',body[cut:],page),('urn:x-opensiddur:text:bible:exodus/34/6/adonai_adonai',body[:cut].strip(),page),('urn:x-opensiddur:text:bible:exodus/34/7/notzer_chesed',v7[:n].strip(),page),('urn:x-opensiddur:text:bible:exodus/34/7/venakeh',v7[n:],page),(phrase['corresp'],norm(phrase['text']),phrasepage)]
   for target,want,wantpage in cases:
    maps=resolver.resolve(target+'@'+project);assert len(maps)==1;(m,)=maps;state=load_default_settings(project,m.file_name,linear_data=LinearData(xml_cache=XMLCache(S),error_reading=ErrorReading.PRINTED),project_directory=S);result=E.Element('out');result.extend(ExternalCompilerProcessor(project,m.file_name,m.element_path,m.end_element_path or m.element_path,include_tail_after_end=m.end_includes_tail,linear_data=state,reference_database=db).process());pages=[]
    for p in result.iter(T+'pb'):
     event=[p.get('facs'),p.get('n')]
     if not pages or pages[-1]!=event:pages.append(event)
    for node in result.xpath('.//t:note|.//t:fs|.//t:standOff',namespaces=ns):
     par=node.getparent();prev=node.getprevious();tail=node.tail or '';par.remove(node)
     if prev is None:par.text=(par.text or '')+tail
     else:prev.tail=(prev.tail or '')+tail
    actual=norm(''.join(result.itertext()));ok=actual==want and pages==[wantpage];row={'lang':lang,'identity':target,'file':m.file_name,'expected_words':want,'actual_words':actual,'expected_facs':[wantpage],'actual_facs':pages,'pass':ok};outcomes.append(row)
    if not ok:errors.append(row)
report={'status':'pass_all_ten_canonical_facs_cases' if not errors else 'changes_required','cases':outcomes,'errors':errors,'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'manifest_sha256':hashlib.sha256((B/'frozen_xml_manifest.json').read_bytes()).hexdigest(),'limits':'Actual direct extraction under public defaults, private DB. Counts consecutive page events once; no input changes.'};(Q/'canonical_facs_qa_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(report['status'],len(outcomes),len(errors))
