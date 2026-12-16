from pathlib import Path
import sys,json,hashlib,ast,copy
from lxml import etree as E
R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');sys.path.insert(0,str(R))
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.urn import UrnResolver
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
from opensiddur.exporter.linear import LinearData,ConditionalSettingEntry
from opensiddur.exporter.cache import XMLCache
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');D=C/'yigdal_executable_review_20261215';O=D/'attempt_v2';P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');BASE='urn:x-opensiddur:text:poem:yigdal';T='{http://www.tei-c.org/ns/1.0}';J='{http://jewishliturgy.org/ns/jlptei/2}';NS={'tei':T[1:-1],'j':J[1:-1],'p':'http://jewishliturgy.org/ns/processing','xml':'http://www.w3.org/XML/1998/namespace'};sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();raw=json.loads((O/'execution_summary.json').read_text());providers=raw['providers'];byproject={x['project']:x for x in providers};db=ReferenceDatabase(O/'reference.db');resolver=UrnResolver(db)
# Retain the exact independently-written traversal/state functions, not production range extraction.
functions=[n for n in ast.parse(Path('/tmp/yigdal_exec_review.py').read_text()).body if isinstance(n,ast.FunctionDef)];exec(compile(ast.Module(body=functions,type_ignores=[]),'/tmp/yigdal_exec_review.py','exec'),globals())
original_lexical=lexical
def lexical(n):
 n=copy.deepcopy(n)
 for x in n.iter():
  if isinstance(x.tag,str)and x.tag in[T+'l',T+'lg',T+'p',T+'ab']:x.tail=(x.tail or'')+' '
 return original_lexical(n)
def signature(s):return normalized(s)
checks=[];findings=[]
for x in raw['parallel_pairs']:
 r=E.parse(x['file']);hp=x['he'];ep=x['en'];h=render_source(byproject[hp]['path'],'morning');e=render_source(byproject[ep]['path'],'morning');carriers=r.xpath('//p:transclude[@target]',namespaces=NS);assert len(carriers)==13
 for i,c in enumerate(carriers,1):
  assert c.get('target')==BASE+'/'+str(i)
  columns={role:normalized(' '.join(lexical(n)for n in c.xpath('.//p:parallelItem[@role=$r]',namespaces=NS,r=role)))for role in['primary','parallel']};ok=columns['primary']==normalized(h[i])and columns['parallel']==normalized(e[i]);rec={'he':hp,'en':ep,'article':i,'target':c.get('target'),'columns':columns,'expected_primary':normalized(h[i]),'expected_parallel':normalized(e[i]),'exact_normalized_match':ok,'empty_structural_items_excluded':True};checks.append(rec)
  if not ok:findings.append(rec)
 # No fullpoem was injected outside the13requested article carriers.
 body=copy.deepcopy(r.find('.//'+T+'body'))
 for n in body.xpath('.//p:transclude[@target]',namespaces=NS):n.getparent().remove(n)
 assert not lexical(body),(hp,ep,'unexpected words outside article carriers',lexical(body))
assert len(checks)==260
routes=[]
for x in raw['rh2_routes']:
 r=E.parse(x['file']);carriers=r.xpath('//p:transclude[@target]',namespaces=NS);assert len(carriers)==13
 h=render_source(byproject['prayerbook_for_the_new_year_second_day-heidenheim-1965-he']['path'],x['route']);e=render_source(byproject['prayerbook_for_the_new_year_second_day-marmorstein-1965-en']['path'],'morning');result=[]
 for i,c in enumerate(carriers,1):
  primary=c.xpath('.//p:parallelItem[@role="primary"]',namespaces=NS);english=c.xpath('.//p:parallelItem[@role="parallel"]',namespaces=NS);ht=normalized(' '.join(lexical(n)for n in primary))if primary else lexical(c);et=normalized(' '.join(lexical(n)for n in english));assert ht==normalized(h[i]),(x['route'],i,ht,h[i]);assert et==(normalized(e[i])if x['translated']else''),(x['route'],x['translated'],i,et);result.append({'article':i,'he':ht,'en':et,'options':len(c.xpath('.//j:option',namespaces=NS))})
 routes.append({'route':x['route'],'translated':x['translated'],'all13lexical_columns_correct':True,'articles':result,'actual_source_facsimiles':sorted(set(r.xpath('//tei:pb/@facs',namespaces=NS)))})
# Scope seeding must honor the guard even if the resolved range begins after its open marker.
guards=[];project='prayerbook_for_the_new_year_second_day-marmorstein-1965-en'
for i in range(1,14):
 q=resolver.resolve(BASE+'/'+str(i)+'@'+project)[0];s=state(project,route='night',translated=False);parts=ExternalCompilerProcessor(q.project,q.file_name,from_start=q.element_path,to_end=q.end_element_path,include_tail_after_end=q.end_includes_tail,linear_data=s,reference_database=db).process();wrapper=E.Element('review');wrapper.extend(parts);assert not lexical(wrapper),(i,lexical(wrapper));guards.append({'article':i,'empty_English_under_false_guard':True,'resolver_exact':q.urn})
# Confirm parent-only generic roots cannot masquerade as exactarticlecounterparts through resolver/coarsening.
from opensiddur.exporter.urn import coarsen
assert coarsen(BASE+'/1')is None
suffix_regs=[];refresh=json.loads((C/'yigdal_refresh_20261215/registry.json').read_text());current={}
for p in(R/'specs/urn_registry').glob('*.jsonl'):
 for l in p.read_text().splitlines():
  z=json.loads(l)
  if z.get('urn','').startswith(BASE+'_'):current[z['urn']]=z
for x in refresh:
 z=x['record'];u=z.get('urn','')
 if u.startswith(BASE+'_')and u!=BASE+'_daniel'and not u.startswith(BASE+'_daniel/'):
  assert current.get(u)==z,u;suffix_regs.append(u)
assert all(x['unchanged']for x in raw['suffix_families'])
for x in providers:assert sha(Path(x['path']))==x['sha256']
# Current derived occurrence-ID amendment, checked against both canonical morning text and preimages.
occ=json.loads((C/'yigdal_occurrence_v2/report.json').read_text());occ_checks=[]
import tarfile
with tarfile.open(C/'yigdal_occurrence_v2/preimages.tar.gz')as tf:
 members={m.name:m for m in tf.getmembers()if m.isfile()}
 for change in occ['project_changes']:
  path=P.parent/change['path'];assert sha(path)==change['after_sha256'];before=next(tf.extractfile(m).read()for name,m in members.items()if name.endswith(change['path']));after=path.read_bytes();assert before.replace(occ['old_prefix'].encode(),occ['new_prefix'].encode())==after
  project=path.parent.name;db.sync_file(path.name,project,P);expected=render_source(byproject[project]['path'],'morning')
  for i in range(1,14):
   assert not resolver.resolve(occ['old_prefix']+str(i)+'@'+project)
   qs=resolver.resolve(occ['new_prefix']+str(i)+'@'+project);assert len(qs)==1;q=qs[0];assert q.file_name=='morning_yigdal.xml';s=state(project,route='morning',translated=True);parts=ExternalCompilerProcessor(project,q.file_name,from_start=q.element_path,to_end=q.end_element_path,include_tail_after_end=q.end_includes_tail,linear_data=s,reference_database=db).process();w=E.Element('review');w.extend(parts);assert lexical(w)==normalized(expected[i]),(project,i,lexical(w),expected[i]);occ_checks.append({'project':project,'article':i,'exact_local_uri':q.urn,'actual_text':lexical(w),'matches_canonical_morning':True})
records=[]
for line in(R/'specs/urn_registry/siddur.jsonl').read_text().splitlines():
 z=json.loads(line)
 if z['urn'].startswith(occ['new_prefix']):records.append(z['urn'])
 assert not z['urn'].startswith(occ['old_prefix'])
assert set(records)=={occ['new_prefix']+str(i)for i in range(1,14)}
(D/'occurrence_v2_executable_review.json').write_text(json.dumps({'status':'PASS_EXACT26_DERIVED_OCCURRENCE_RANGES','preimages_only_allowed_prefix_substitution':True,'registry_exact13':records,'ranges':occ_checks,'input_report':str(C/'yigdal_occurrence_v2/report.json'),'input_report_sha256':sha(C/'yigdal_occurrence_v2/report.json')},ensure_ascii=False,indent=2)+'\n')
(D/'cross_project_article_alignment.json').write_text(json.dumps({'status':'PASS'if not findings else'CHANGES_REQUIRED','pair_count':20,'article_pairs':checks,'findings':findings},ensure_ascii=False,indent=2)+'\n');(D/'rh2_alternatives_and_guard.json').write_text(json.dumps({'status':'PASS','routes':routes,'direct_false_guard_article_compiles':guards,'unknown_alternatives_remain_explicit':True},ensure_ascii=False,indent=2)+'\n')
(D/'harness_attempt_disposition.json').write_text(json.dumps({'initial_attempt':'Preserved top-level article_ranges/compiled evidence. First harness used process()[0] although a bounded compile returns multiple fragments; neutralized copiedsourceidno was also required to avoidwhole-documentparallel selection in testspine. Those were invalidharnessresults, notproductfindings.','additional_harness_disposition':'4apparentDanielarticle1columnwhitespacemismatches were legitimateadjacenttei:l semanticlineboundaries; finallexicalcomparisoninsertsseparatorsONLYatactualp/l/lg/abblocks, neverinsideinlinewordmarkup. Original4falsefindingspreserved.','accepted_attempt':str(O),'method':'Allreturnedfragments+their tails; independent source preorder stanza traversal; neutral private in-memory spine; exactqualifiedresolver only; actualcross-project lexicalcolumns checkedperarticle. No sharedRDB, no productionmutation.'},indent=2)+'\n')
inputs=[C/'yigdal_stage_v1/report.json',C/'yigdal_refresh_20261215/providers.json',C/'yigdal_refresh_20261215/exact_scope_details.json',O/'article_ranges.json',O/'parallel_pairs.json',O/'rh2_routes.json',D/'cross_project_article_alignment.json',D/'rh2_alternatives_and_guard.json',D/'harness_attempt_disposition.json',Path('/tmp/yigdal_exec_review.py'),Path('/tmp/yigdal_exec_adjudicate_v2.py'),D/'occurrence_v2_executable_review.json',C/'yigdal_occurrence_v2/report.json']
manifest={'files':[{'path':str(p),'sha256':sha(p)}for p in inputs],'provider_sources':providers};(D/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
r={'status':'APPROVED_EXECUTABLE_ALIGNMENT_AND_RANGES'if not findings else'CHANGES_REQUIRED','decision':'approved'if not findings else'changes_required','reviewer':'Independent Codex child f3_parallel_html; inherited runtime model, executable review, no additionalexternalmodel','commands':['.venv/bin/python /tmp/yigdal_exec_review.py','.venv/bin/python /tmp/yigdal_exec_adjudicate.py'],'private_database':str(O/'reference.db'),'no_shared_R_database':True,'production_mutations':False,'provider_count':10,'distinct_exact_article_mappings':130,'selected_article_range_compiles':143,'all143exact_normalized_whitespace_words_points_punctuation':True,'cross_project_HE_EN_pairs':20,'cross_project_article_pairs':260,'all260actual_columns_match_own_source_article':not findings,'derived_occurrence_v2_exact26ranges':True,'derived_occurrence_registry13new_old0':True,'no_words_outside_requested_article_carriers':True,'RH2_routes':5,'direct_EN_false_guard_checks':13,'missing_EN_behavior':'Falseguard emits noEnglish; other indexedENprojects are not silentlyborrowed. UnknownHEprinting retains explicittwooptions; all13articleextents stillcorrect.','parent_only_providers':raw['parent_only_exact_probe'],'ancestor_coarsening':'Exactresolve perarticlequalifiedproject; BASE/1 has noallowedcoarsening; root-onlyBirnbaum/Metsudah correctlynotcountedasexactarticleproviders.','suffix_families_files_unchanged':raw['suffix_families'],'suffix_registry_records_unchanged':len(suffix_regs),'blocking_findings':findings,'scope_limits':['Executable lexicalrange/alignment review only; source-image transcription/visualPDF/HTML acceptance notclaimed.','Extraemptystructuralparallelcarriers arenot13additionalarticles; onlyactuallexicalcolumnswithin13requestedtransclusions evaluated.'],'manifest':{'path':str(D/'manifest.json'),'sha256':sha(D/'manifest.json')}};(D/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':r['status'],'review':str(D/'review.json'),'sha256':sha(D/'review.json'),'findings':len(findings)}))
