from pathlib import Path
from lxml import etree as E
import json,hashlib,copy,tarfile,collections,re
B=Path('/home/efeins/.cache/opensiddur/urn-review-20261214/audit_completion_20261215/main_sync_compatibility');C=B/'candidate';R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master/sources/marmorstein_yom_kippur_day/encoding_amendments/urns_and_sources_20261214');sha=lambda b:hashlib.sha256(b).hexdigest();h=lambda p:sha(p.read_bytes());can=lambda r:E.tostring(r,method='c14n');dig=lambda r:sha(can(r));load=lambda p:json.loads(p.read_text());old='urn:x-opensiddur:text:siddur:yom_kippur/daytime/maariv';new=old.replace('/maariv','/arvit');docs=load(C/'amendment/structural_references.json')['documents'];rep=load(C/'report.json');fields=[];checks=[];before_sha={};after_sha={};counts=collections.Counter();ns={'t':'http://www.tei-c.org/ns/1.0','j':'http://jewishliturgy.org/ns/jlptei/2'}
with tarfile.open(C/'preimages.tar.gz')as t:pre={n.name:t.extractfile(n).read()for n in t.getmembers()if n.isfile()}
for doc in docs:
 rel=doc['path'];a=E.fromstring((P/rel).read_bytes());b=E.fromstring((C/'project'/rel).read_bytes());assert (P/rel).read_bytes()==pre['project/'+rel];assert dig(a)==doc['before_c14n_sha256']and dig(b)==doc['after_c14n_sha256']==rep['all_project_postimages'][rel];aa=list(a.iter());bb=list(b.iter());assert len(aa)==len(bb);local=[]
 for i,(x,y)in enumerate(zip(aa,bb,strict=True)):
  assert x.tag==y.tag and x.tail==y.tail and set(x.attrib)==set(y.attrib),(rel,i)
  if x.text!=y.text:
   assert E.QName(x).localname=='idno' and x.get('type')=='urn' and y.text==x.text.replace(old,new) and old in x.text,(rel,i)
   row={'path':rel,'element':i,'xpath':a.getroottree().getpath(x),'attribute':'#typed_idno_text','before':x.text,'after':y.text};fields.append(row);local.append(row);counts['#typed_idno_text']+=1;x.text=y.text
  for k,v in x.attrib.items():
   w=y.get(k)
   if v==w:continue
   # Only metadata fields recognized by existing shared URI adapter may change.
   assert E.QName(k).localname in {'corresp','source','target','targetEnd','ref'} or (E.QName(x).localname=='idno'and False),(rel,i,k)
   # All changes are literal prefix spelling substitution, with suffixes/qualifiers/fragments intact.
   assert old in v and w==v.replace(old,new),(rel,i,k,v,w)
   assert 'urn:x-opensiddur:condition:'not in v
   x.set(k,w);row={'path':rel,'element':i,'xpath':a.getroottree().getpath(x),'attribute':k,'before':v,'after':w};fields.append(row);local.append(row);counts[k]+=1
 # Publication idno text changes are separately guarded above as typed URI metadata.
 assert can(a)==can(b),rel
 assert len(local)==doc['changed_fields'],(rel,len(local),doc['changed_fields']);before_sha[rel]=h(P/rel);after_sha[rel]=h(C/'project'/rel);checks.append({'path':rel,'changed_fields':len(local),'before_c14n_sha256':doc['before_c14n_sha256'],'after_c14n_sha256':doc['after_c14n_sha256'],'all_text_tails_structure_other_attributes_exact':True})
assert len(checks)==80 and len(fields)==584
# Registry exact inverse, not just count comparisons.
registry=[];assert {p.name for p in (C/'registry').glob('*.jsonl')}=={'siddur.jsonl'}
def rows(raw):return{r['urn']:r for r in map(json.loads,raw.decode().splitlines())}
a=rows(pre['registry/siddur.jsonl']);assert (R/'specs/urn_registry/siddur.jsonl').read_bytes()==pre['registry/siddur.jsonl'];b=rows((C/'registry/siddur.jsonl').read_bytes());expected=copy.deepcopy(a);renames=[]
for u in list(expected):
 if u==old or u.startswith(old+'/'):
  row=expected.pop(u);assert row['status']=='context';dst=new+u[len(old):];assert dst not in expected
  for k in ['urn','parent','canonical']:
   v=row.get(k)
   if isinstance(v,str)and(v==old or v.startswith(old+'/')):row[k]=new+v[len(old):]
  expected[dst]=row;renames.append({'before':u,'after':dst})
for r in rep['retained_place_status_corrections']:
 u=r['after']['urn'];assert u not in expected and r['before']['status']=='canonical'and r['after']['status']=='context';before=copy.deepcopy(r['before']);after=copy.deepcopy(r['after']);after['status']='canonical';after.pop('note',None);before.pop('note',None);assert after==before;expected[u]=r['after']
assert expected==b and len(renames)==654 and len(rep['retained_place_status_corrections'])==26
for stem in ['prayer','poem']:
 raw=(R/'specs/urn_registry'/f'{stem}.jsonl').read_bytes();assert raw==pre['registry/'+stem+'.jsonl'];assert not any(r['urn'].startswith('urn:x-opensiddur:text:prayer:'+name)for r in rows(raw).values()for name in ['el_erekh_appayim_attah','haadderet_vehaemunah_lechay','misod_chakhamim'])
assert not rep['legacy_genre_files']and not rep['legacy_records_retired']
# Ledger only appends exact new80 postimages; current accepted states untouched.
ledger_before=load(S/'managed_outputs.json');assert (S/'managed_outputs.json').read_bytes()==pre['amendment/managed_outputs.json'];ledger_after=load(C/'amendment/managed_outputs.json');back=copy.deepcopy(ledger_after);app=[]
for d in docs:
 p=d['path'];oldvals=ledger_before['accepted_c14n_sha256'][p];newvals=back['accepted_c14n_sha256'][p];assert oldvals==newvals[:-1]and newvals[-1]==d['after_c14n_sha256'];app.append({'path':p,'new_accepted_c14n_sha256':newvals.pop()})
assert back==ledger_before
out={'status':'APPROVED_BOUNDED_ACTUAL_DATA_AND_REGISTRY','scope':'80HE structural spelling files,584typed URI fields,654context registry renames,26retained-place context restorations; not replay/presentation or broad canonical ownership approval.','reviewer':'Independent Codex agent /root/f3_hebrew_html; served model/setting not exposed.','counts':{'HE_files':len(checks),'changed_URI_fields':len(fields),'attribute_counts':dict(counts),'registry_context_renames':len(renames),'retained_old_places':26,'legacy_genre_files_or_registry_changes':0,'managed_postimages_appended':len(app)},'actual_merged_genre_preservation':'Three-way merge already preserved accepted poem identities. Earlier incoming-vs-HEAD census was counterfactual, not remaining XML damage.','all_words_points_Name_spans_controls_conditions_facs_notes_and_other_metadata_exact':True,'no_condition_mirroring':True,'suffixes_qualifiers_fragments_preserved':True,'actual_XML_checks':checks,'exact_URI_operations':fields,'registry_renames':renames,'retained_place_status_corrections':rep['retained_place_status_corrections'],'ledger_appends':app,'current_P_before_sha256':before_sha,'candidate_P_after_sha256':after_sha,'evidence_sha256':{str(p):h(p)for p in [Path(__file__),C/'report.json',C/'preimages.tar.gz',C/'amendment/structural_references.json',C/'amendment/managed_outputs.json',C/'registry/siddur.jsonl']},'findings':[],'limits':['26context restorations preserve previously emitted places; they do not certify remaining literal words as properly factored canonical works.','Ein/Psalm27 child ownership and19overlap families remain separate audit queues.','No independent compiler range or PDF/HTML acceptance is implied; executable_review.json is a separate gate.']}
(B/'actual_data_review.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print('PASS',out['counts'],h(B/'actual_data_review.json'))
