from pathlib import Path
import json,hashlib,subprocess,sqlite3,collections,unicodedata,copy
from lxml import etree as E
B=Path('/tmp/yk-day/musaf_s430_next');F=B/'presentation_candidate';R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');P=F/'project';T='{http://www.tei-c.org/ns/1.0}';PROC='{http://jewishliturgy.org/ns/processing}';XML='{http://www.w3.org/XML/1998/namespace}';rooturn='urn:x-opensiddur:text:siddur:yom_kippur/daytime/musaf/selichot'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rd(p):return json.loads(p.read_text())
add=rd(B/'registry_additions_v6.json');recordsets={};reg={};unchanged=[];actualnew=[]
for f in sorted((R/'specs/urn_registry').glob('*.jsonl')):
 rel=str(f.relative_to(R));old=subprocess.check_output(['git','show','HEAD:'+rel],cwd=R).decode().splitlines();new=f.read_text().splitlines();assert new[:len(old)]==old,('existing registry text modified',rel);unchanged.append({'file':rel,'head_lines':len(old),'current_lines':len(new),'all_existing_records_unchanged':True,'sha256':sha(f)})
 assert f.read_bytes().startswith(subprocess.check_output(['git','show','HEAD:'+rel],cwd=R)),('byte prefix differs',rel)
 actualnew +=[json.loads(s)for s in new[len(old):]if s.strip()]
 for line,s in enumerate(new,1):
  d=json.loads(s)
  if d.get('urn'):
   assert d['urn']not in reg,('duplicate registry urn',d['urn']);reg[d['urn']]=d
tracked=set(subprocess.check_output(['git','ls-tree','-r','--name-only','HEAD','specs/urn_registry'],cwd=R).decode().splitlines());assert {x['file'] for x in unchanged}=={f for f in tracked if f.endswith('.jsonl')}
assert len(actualnew)==6746
expected=add['context_records']+add['poem_records'];assert len(expected)==6746
assert {json.dumps(x,sort_keys=True)for x in actualnew}=={json.dumps(x,sort_keys=True)for x in expected},'registry actual additions differ from manifest'
assert len(add['context_records'])==6736 and len(add['poem_records'])==10 and add['new_condition_records']==0
for d in expected:
 if 'parent'in d:assert d['parent']in reg,('missing parent',d['urn'],d['parent'])
assert len({d['urn']for d in expected})==len(expected)
# Bind every source XML in the generated manifest and every actually emitted new text-correspondence.
xmlfiles=[];emitted=set();canoncounts=collections.Counter();canon={x['urn']for x in add['poem_records']};ns={'t':T[1:-1]}
val=rd(B/'private_candidate_v10/validation.json')
assert val['recipe_sha256']==sha(B/'recipe_candidate_v9.json')
assert len(val['results'])==len({x['path'] for x in val['results']})==250
assert {x['path'] for x in val['results']}=={x['path'] for x in add['generated_xml_hashes']}
for x in val['results']:
 assert x['schema']=='passed' and sha(B/'private_candidate_v10/project'/x['path'])==x['sha256']
 p=P/x['path'];assert sha(p)==x['sha256'],('staged xml mismatch',str(p));tree=E.parse(str(p));project=p.parent.name
 for el in tree.iter():
  for urn in el.get('corresp','').split():
   if urn.startswith(rooturn):emitted.add(urn);assert urn in reg,('actual emitted context unregistered',urn)
   if urn in canon:canoncounts[(urn,project)]+=1
 xmlfiles.append({'path':x['path'],'sha256':x['sha256']})
assert len(emitted)==4549,('emitted count',len(emitted))
assert len(emitted)==add['emitted_contexts'] and emitted<={x['urn'] for x in add['context_records']},('emitted manifest mismatch')
for urn in canon:
 for project in ['prayerbook_for_the_day_of_atonement-heidenheim-1965-he','prayerbook_for_the_day_of_atonement-marmorstein-1965-en']:assert canoncounts[(urn,project)]==1,(urn,project,canoncounts[(urn,project)])
# Private reference DB read-only. Bind every indexed byte hash to current stage.
c=sqlite3.connect('file:'+str(F/'reference.db')+'?mode=ro',uri=True);db_before=sha(F/'reference.db');indexed=[]
for project,filename,digest in c.execute('select project,file_name,content_hash from indexed_files order by project,file_name'):
 p=P/project/filename;assert p.exists(),('DB indexed file missing',project,filename);assert sha(p)==digest,('DB stale file hash',project,filename);indexed.append((project,filename,digest))
assert len(indexed)==22877
providers=[]
for urn in sorted(canon):
 rows=c.execute('select project,file_name,element_path,element_tag from urn_mappings where urn=? order by project',(urn,)).fetchall();assert len(rows)==2,(urn,'DB provider count',rows)
 assert {q[0]for q in rows}=={'prayerbook_for_the_day_of_atonement-heidenheim-1965-he','prayerbook_for_the_day_of_atonement-marmorstein-1965-en'}
 providers.append({'urn':urn,'actual_XML_corresp_count_per_language':1,'reference_db_providers':[{'project':x[0],'file':x[1],'element_path':x[2],'element_tag':x[3]}for x in rows]})
for urn in emitted:assert c.execute('select count(*)from urn_mappings where urn=?',(urn,)).fetchone()[0]>=1,('emitted context not indexed',urn)
dropped=c.execute('select urn,project,file_name from dropped_urn_mappings').fetchall();newdropped=[x for x in dropped if x[0]in emitted or x[0]in canon];assert not newdropped,('new mappings dropped',newdropped)
meta=c.execute('select key,value from refdb_meta').fetchall();c.close();assert db_before==sha(F/'reference.db'),'DB changed during read audit'
# Independently derive expected source-row strings and compare actual compiled HE/EN membership.
def text(n):
 local=E.QName(n).localname
 if local in {'note','standOff','head','fs','f','all','any','none','one','condition','teiHeader','conditional'}:return ''
 if local=='choice':
  chosen=next((c for kind in ['abbr','sic','orig','written','read','corr','expan']for c in n if E.QName(c).localname==kind),None);assert chosen is not None;return text(chosen)
 return (n.text or '')+''.join(text(c)+(c.tail or '')for c in n)
def norm(s):return ' '.join(unicodedata.normalize('NFKD',s).split())
def lang(n):return next((q.get(XML+'lang')for q in [n,*n.iterancestors()]if q.get(XML+'lang')),None)
member=rd(B/'private_candidate_v10/row_membership.json');exp={};cache={}
for m in member:
 l=m['language'];project='prayerbook_for_the_day_of_atonement-'+('heidenheim-1965-he'if l=='he'else'marmorstein-1965-en');p=P/project/(m['pure_source']+'_service_rows.xml');cache.setdefault(str(p),E.parse(str(p)));nodes=cache[str(p)].xpath('//*[@corresp=$u]',u=m['row']);assert len(nodes)==1;exp[(m['row'],l)]=norm(text(nodes[0]))
assert len(exp)==895
profiles=[]
for prof in ['documentary_hebrew','documentary_parallel']:
 p=F/'exports'/prof/'print.xml';tree=E.parse(str(p));actual={};pairs=set();only=set()
 for el in tree.xpath('//*[@corresp]'):
  key=(el.get('corresp'),lang(el))
  if key not in exp:continue
  assert key not in actual;actual[key]=norm(text(el));assert actual[key]==exp[key],('compiled word mismatch',prof,key)
  if prof=='documentary_parallel':
   row=key[0];wanted={l for u,l in exp if u==row};par=next((q for q in el.iterancestors()if q.tag==PROC+'parallel'),None)
   if wanted=={'he','en'}:
    assert par is not None and len(par)==2
    for col in par:assert len(col.xpath('.//*[@corresp=$u]',u=row))==1
    pairs.add(row)
   else:
    only.add(row)
    if par is not None:
     for col in par:
      if lang(col)=='en':assert not norm(text(col)),('filled translation gap',row)
 wanted=set(exp)if prof.endswith('parallel')else{k for k in exp if k[1]=='he'};assert actual.keys()==wanted
 if prof.endswith('parallel'):assert len(pairs)==367 and len(only)==161
 profiles.append({'profile':prof,'compiled_sha256':sha(p),'language_rows':len(actual),'paired_rows':len(pairs),'hebrew_only_rows':len(only),'all_words_and_memberships_exact':True})
# Independently compare actual old text/note and page-label events to current prefix.
oldbase=B.parent/'musaf_s380_next/presentation_candidate/exports';prefixchecks=[]
for pr in profiles:
 prof=pr['profile'];old=E.parse(str(oldbase/prof/'print.xml'));new=E.parse(str(F/'exports'/prof/'print.xml'));stopped=[False]
 def before(n,stop):
  if stop and(n.get('corresp')==rooturn or n.get(PROC+'file_name')=='musaf_selichot_service.xml'):stopped[0]=True;return [],[]
  txt=[n.text or ''];pages=[(n.get('n'),n.get('facs'))]if n.tag==T+'pb'else[]
  for q in n:
   a,b=before(q,stop);txt+=a;pages+=b
   if stop and stopped[0]:break
   txt.append(q.tail or '')
  return txt,pages
 aa,ap=before(old.find(T+'text'),False);zz,zp=before(new.find(T+'text'),True);assert stopped[0];assert norm(''.join(aa))==norm(''.join(zz));assert ap==zp
 prefixchecks.append({'profile':prof,'old_compiled_sha256':sha(oldbase/prof/'print.xml'),'new_compiled_sha256':pr['compiled_sha256'],'prior_all_text_including_notes_equal':True,'prior_page_n_and_facs_events_equal':True,'page_events':len(ap)})
qa=rd(B/'independent_compiled_row_qa_v10.json');assert qa['status']=='pass'and not qa['errors']
for pr in profiles:assert pr['compiled_sha256']==qa[pr['profile']]['compiled_sha256']
cli=rd(B/'independent_registry_cli_results_v10.json')
assert cli['db_sha256_before']==cli['db_sha256_after']==db_before
assert set(cli['results'])=={'registry','names','features','books'} and all(x['exit_code']==0 and sha(B/x['log'])==x['sha256'] for x in cli['results'].values())
report={'status':'PASS_INDEPENDENT_V10_REGISTRY_NAMING_COMPILED_ROWS_AND_PREFIX_PRESERVATION','input_hashes':{str(p.relative_to(B)):sha(p)for p in [B/'registry_additions_v6.json',B/'recipe_candidate_v9.json',B/'private_candidate_v10/validation.json',B/'private_candidate_v10/row_membership.json',B/'independent_registry_cli_v10.py',B/'independent_registry_compiled_v10.py',B/'optional_setting_reuse_receipt.json',B/'independent_compiled_rows_v10.py',B/'independent_compiled_row_qa_v10.json']},'registry':{'existing_registry_files':unchanged,'new_context_records':6736,'actual_emitted_contexts':4549,'ancestor_contexts':2187,'new_canonical_poems':10,'new_conditions':0,'all_existing_records_unchanged':True,'all_new_parents_registered':True,'exact_manifest_delta':True,'all_emitted_XML_contexts_registered_and_indexed':True},'generated_XML_manifest':xmlfiles,'provider_uniqueness':providers,'reference_db':{'sha256':db_before,'indexed_files_verified':len(indexed),'indexed_hash_inventory_sha256':hashlib.sha256(json.dumps(indexed,separators=(',',':')).encode()).hexdigest(),'all_staged_file_hashes_match_index':True,'new_dropped_mappings':newdropped,'meta':meta,'opened_mode':'ro'},'actual_compiled_row_audit':profiles,'actual_accepted_prefix_audit':prefixchecks,'cli_validation':cli,'validation':{'errors':[],'warnings':[],'all_registry_and_actual_compiled_checks_pass':True},'limitations':['This closes registry/naming/index and actual compiled-row/prefix checks; final conditional runtime and independent visual PDF/HTML review remain separate requirements.','No production source file or reference database mutated by this review.']}
(B/'registry_compiled_preservation_review_v10.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print('PASS',len(indexed),'indexed files,',len(xmlfiles),'newXML,895parallel language rows,528HE rows; prefix pages',[(x['profile'],x['page_events'])for x in prefixchecks])
