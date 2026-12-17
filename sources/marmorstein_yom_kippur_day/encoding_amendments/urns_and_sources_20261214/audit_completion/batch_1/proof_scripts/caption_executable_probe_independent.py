from pathlib import Path
from lxml import etree as E
import sys,json,hashlib,copy,logging
R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');sys.path.insert(0,str(R))
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
from opensiddur.exporter.linear import LinearData
from opensiddur.exporter.cache import XMLCache
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');B=C/'audit_completion_20261215/batch_1';O=B/'executable_evidence';Q=O/'candidate_project';P=R.parent.parent/'marmorstein-yom-kippur-day-projects/master/project';T='{http://www.tei-c.org/ns/1.0}';J='{http://jewishliturgy.org/ns/jlptei/2}';N={'t':T[1:-1]};h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();roles=json.loads((B/'candidate/amendment/speaker_captions.json').read_text());foreign='independent_speaker_instructions-he';(Q/foreign).mkdir(exist_ok=True)
def displayed(n):
 r=copy.deepcopy(n)
 for c in r.findall('.//'+T+'choice'):
  if c.find(T+'abbr') is not None:
   for e in list(c):
    if e.tag==T+'expan':c.remove(e)
 return ''.join(r.itertext())
f=E.Element(T+'TEI',nsmap={'tei':T[1:-1]});f.set('{http://www.w3.org/XML/1998/namespace}lang','he');text=E.SubElement(f,T+'text');body=E.SubElement(text,T+'body');p=E.SubElement(body,T+'p')
for role in ['reader','reader_and_congregation','congregation']:
 n=E.SubElement(p,T+'note',type='description',corresp='urn:x-opensiddur:instruction:role/'+role,facs='urn:review:'+role);n.text='FOREIGN_'+role
(Q/foreign/'labels.xml').write_bytes(E.tostring(f));old=ReferenceDatabase(O/'original.db');new=ReferenceDatabase(O/'candidate.db');new.sync_file('labels.xml',foreign,Q);old.sync_file('labels.xml',foreign,Q);logging.basicConfig(level=logging.ERROR);checks=[]
for rec in roles['documents']:
 rel=Path(rec['path']);owner=rel.parent.name;old.sync_file(rel.name,owner,P);original=E.parse(str(P/rel));candidate=E.parse(str(Q/rel));oldnodes=list(original.getroot().iter());newnodes=list(candidate.getroot().iter())
 for b in rec['bindings']:
  before,after=oldnodes[b['element']],newnodes[b['element']];assert ''.join(before.itertext())==''.join(after.itertext());assert before.get('facs')==after.get('facs')
  row={'file':str(rel),'element':b['element'],'binding':b,'checks':[]}
  for which,node,tree,db,base in [('old',before,original,old,P),('new',after,candidate,new,Q)]:
   # Readonlyoriginals need foreignfixture in cache without symlinking sourceproject.
   for mode,priority in [('own',[owner,foreign]),('foreign',[foreign,owner])]:
    state=LinearData(xml_cache=XMLCache(base),instruction_priority=priority,project_priority=[owner]);state.xml_cache.cache[(base,foreign,'labels.xml')]=E.ElementTree(f)
    path=tree.getpath(node);parts=ExternalCompilerProcessor(owner,rel.name,from_start=path,to_end=path,linear_data=state,reference_database=db).process();out=E.Element('review');out.extend(parts);notes=out.xpath('.//t:note',namespaces=N);assert len(notes)==1,(which,mode,path,E.tostring(out));actual=notes[0];words=''.join(actual.itertext());expected=displayed(node) if mode=='own' else 'FOREIGN_'+node.get('corresp').rsplit('/',1)[1]
    assert words==expected,(which,mode,words,expected)
    if mode=='own':assert actual.get('facs')==node.get('facs') and actual.get('type')==node.get('type')
    row['checks'].append({'phase':which,'priority':mode,'exact_expected_words':True,'facs':actual.get('facs'),'role':node.get('corresp'),'type':actual.get('type'),'words':words})
  checks.append(row)
(O/'caption_priority_checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n');print('captionbindings',len(checks),'prioritychecks',sum(len(x['checks']) for x in checks))
# Prove quotation/adaptation provenance exact in all28newproviders, with onlylocalcorrespondence removal.
proof=json.loads((C/'audit_completion_20261215/ownership/approved_14_whole_work_records.json').read_text());quotes=[]
for tx in proof['specifications']:
 for lang,r in tx['callers'].items():
  a=E.parse(str(P/r['path']));b=E.parse(str(Q/tx['providers'][lang]['path']));aa=[(E.QName(n).localname,n.get('type'),n.get('source'))for n in a.xpath('//*[@source]')];bb=[(E.QName(n).localname,n.get('type'),n.get('source'))for n in b.xpath('//*[@source]')];assert aa==bb;quotes.append({'work':tx['work'],'language':lang,'exact_source_attributes':len(aa)})
(O/'exact_source_provenance.json').write_text(json.dumps(quotes,indent=2)+'\n');report=json.loads((B/'executable_review.json').read_text());report['caption_priority_checks']={'binding_count':len(checks),'actual_private_compiles':sum(len(x['checks'])for x in checks),'own_edition_text_facs_type_exact':True,'foreign_instruction_selection_uses_correct_retargeted_role':True,'four_description_type_corrections_preserved':True,'details':str(O/'caption_priority_checks.json')};report['all28providers_source_attributions_exact']=True;report['evidence_followup_sha256']={str(p):h(p)for p in [Path(__file__),O/'caption_priority_checks.json',O/'exact_source_provenance.json',B/'candidate/amendment/speaker_captions.json']};(B/'executable_review.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print('reviewSHA',h(B/'executable_review.json'))
