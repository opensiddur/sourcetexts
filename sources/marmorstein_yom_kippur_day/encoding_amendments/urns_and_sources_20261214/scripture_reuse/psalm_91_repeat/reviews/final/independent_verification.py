import json,hashlib,tarfile
from pathlib import Path
from lxml import etree as E
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');A=Path('/tmp/yk-scripture-audit-20261215');R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');P=R.parent.parent/'marmorstein-yom-kippur-day-projects/master';S=R.parent.parent/'marmorstein-yom-kippur-day-sources/master';D=C/'kaddish_yigdal_replay_fixture_v1'
h=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
c14=lambda p:hashlib.sha256(E.tostring(E.parse(str(p)),method='c14n')).hexdigest()
rep=json.loads((A/'staged/report.json').read_text());peer=json.loads((C/'next_scripture_audit_20261215/applied_review.json').read_text());presentation=json.loads((A/'presentation_final.json').read_text())
assert all(h(p)==v for p,v in peer['current_bindings'].items())
assert all(h(x['path'])==x['sha256'] for x in peer['checks']['historical_source_guards_unchanged'])
inputs=json.loads((C/'scripture_repeat91_execution_inputs_v1.json').read_text());drift=[p for p,v in inputs.items() if not Path(p).exists() or h(p)!=v];assert not drift,drift[:10]
owners=['prayerbook_for_the_day_of_atonement-heidenheim-1965-he','prayerbook_for_the_day_of_atonement-marmorstein-1965-en','machzor_expanded-opensiddur-he'];files=[p for owner in owners for p in(P/'project'/owner).glob('*.xml')];assert len(files)==3031
assert {str(p.relative_to(P/'project')) for p in files}=={str(p.relative_to(D/'projects/project')) for owner in owners for p in(D/'projects/project'/owner).glob('*.xml')}
assert all(c14(p)==c14(D/'projects/project'/p.relative_to(P/'project')) for p in files)
with tarfile.open(A/'staged/preimages.tar.gz') as t:
 old={n:t.extractfile(n).read() for n in t.getnames()}
 before=json.loads(old['S/'+rep['source_recipe']['path']]);after=json.loads((S/rep['source_recipe']['path']).read_text())
 def unit(d):
  if isinstance(d,dict):
   if d.get('stem')=='psalm_91_repeat':return d
   for v in d.values():
    x=unit(v)
    if x:return x
  elif isinstance(d,list):
   for v in d:
    x=unit(v)
    if x:return x
 assert unit(before)==rep['source_recipe']['before_unit'];assert unit(after)==rep['source_recipe']['after_unit']
 fixed=json.loads(json.dumps(after));unit(fixed).clear();unit_before=rep['source_recipe']['before_unit']
 # Compare entire recipes with target replaced by a common sentinel.
 def scrub(d):
  if isinstance(d,dict):return {'sentinel':'repeat91'} if d.get('stem')=='psalm_91_repeat' else {k:scrub(v) for k,v in d.items()}
  if isinstance(d,list):return [scrub(v) for v in d]
  return d
 assert scrub(before)==scrub(after)
 oldreg={r['urn']:r for r in map(json.loads,old['R/specs/urn_registry/siddur.jsonl'].decode().splitlines())};newreg={r['urn']:r for r in map(json.loads,(R/'specs/urn_registry/siddur.jsonl').read_text().splitlines())}
 retired={r['urn'] for r in rep['retired_registry']};assert set(oldreg)-set(newreg)==retired;assert not(set(newreg)-set(oldreg));assert {u for u in newreg if newreg[u]!=oldreg[u]}=={rep['structural_root_kept']}
 ledgerpath=next(n for n in old if n.endswith('managed_outputs.json'));oldledger=json.loads(old[ledgerpath]);newledger=json.loads((S/ledgerpath[2:]).read_text())
 def dif(a,b,path=''):
  if type(a)!=type(b):return [path]
  if isinstance(a,dict):return [path+'/'+k for k in a.keys()^b.keys()]+sum((dif(a[k],b[k],path+'/'+k) for k in a.keys()&b.keys()),[])
  if a!=b:return [path]
  return []
 changes=dif(oldledger,newledger);assert len(changes)==1,changes
 managed=set(newledger['managed_xml']);protected=[p for p in files if str(p.relative_to(P/'project')) not in managed];assert len(protected)==7;assert all(h(p)==h(D/'projects/project'/p.relative_to(P/'project')) for p in protected)
provider=E.parse(str(P/'project'/owners[0]/'psalm_91.xml'));ns={'t':'http://www.tei-c.org/ns/1.0'};m=provider.xpath('//t:milestone[@corresp="urn:x-opensiddur:text:bible:psalms/91/16"]',namespaces=ns);assert len(m)==1
assert m[0].getnext().tail.strip()==rep['source_recipe']['before_unit']['languages']['he'][0]['fragments'][0]['text']
assert not(P/'project'/owners[1]/'psalm_91_repeat.xml').exists()
assert presentation['decision']['status']=='ACCEPTED'
stream=A/'claude_matched.stream.jsonl';assert h(stream)==presentation['raw_stream_sha256']
rows=[json.loads(x) for x in stream.read_text().splitlines() if x.strip()];reads=[]
def visit(o):
 if isinstance(o,dict):
  if o.get('type')=='tool_use' and o.get('name')=='Read':reads.append(o.get('input',{}).get('file_path'))
  for v in o.values():visit(v)
 elif isinstance(o,list):
  for v in o:visit(v)
for row in rows:visit(row)
required=list((A/'matched').glob('*_page-*.png'))+list((A/'matched').glob('*_cdp_*.png'));assert len(required)==17;assert all(str(p) in reads for p in required)
artifacts=required+list((A/'matched').glob('*.pdf'))+list((A/'matched').glob('*.html'))+list((A/'matched').glob('*_print.xml'))+list((A/'matched').glob('*_electronic.xml'))
evidence=[A/'staged/report.json',A/'staged/preimages.tar.gz',A/'presentation_final.json',stream,A/'verify_replay.py',C/'scripture_repeat91_replay_v1.json',C/'scripture_repeat91_execution_inputs_v1.json',C/'scripture_repeat91_final_checks/report.json',C/'next_scripture_audit_20261215/applied_review.json',C/'next_scripture_audit_20261215/source_layout_review.json',C/'cold_schema_seed_v1/receipt.json']
report={'status':'ACCEPTED','decision':'approved','scope':'Bounded Psalm 91:16 Hebrew-only printed-repeat canonical reuse and coordinated metadata retirement; not whole-volume or remaining Scripture audit acceptance.','blocking_findings':[],'reviewer':'Independent Codex agent /root/ci_regression_review','independent_checks':{'current_four_file_bindings_and_historical_source_guards':True,'recipe_only_reviewed_target_changed':True,'registry_exact_four_retirements_root_reference_only':True,'managed_ledger_changed_fields':changes,'canonical_provider_exact_pointed_repeat_words':True,'no_English_repeat_invented':True,'execution_inputs_rehashed':len(inputs),'input_drift':drift,'actual_private_vs_current_owned_c14n_equal':len(files),'protected_actual_private_vs_current_byte_equal':len(protected),'replay_driver_review':'Both complete staged builds; default schema cache only exact C14N states authenticated by compiled-schema hashes; misses use real validation. Both phases 3020 cold hits +225 actual validations, zero failures.','presentation':'Actual Claude Opus5.5, medium requested, ACCEPTED; verified actual Read calls cover all17 rendered PNGs, source original and compiled XML. Effort is requested setting, not separately observable.','source_layout':'Independently viewed actual s36 and matched HE page3: repeat begins on same printed line in smaller type. No source-required independent paragraph. Header correction resolves earlier artificial preview heading.','final_checks':'Changed repeat XML schema and Name check PASS; private reference/registry/name-grammar/features checks zero. No claim that all3031 Name files were freshly rescanned by this specific final-check script.'},'presentation_limits':presentation['decision']['limits'],'remaining_inventory_pending':['Psalm150 repeat pointing','Psalm19:15 Name/translation variants','Psalm17:6 English variant','Vehu source-part factoring','Broader remaining Scripture/source-provenance audit'],'current_production_bindings':peer['current_bindings'],'evidence_sha256':{str(p):h(p) for p in evidence},'presentation_artifact_sha256':{str(p):h(p) for p in artifacts}}
Path('/tmp/scripture_repeat91_acceptance_review.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':'ACCEPTED','inputs':len(inputs),'files':len(files),'protected':len(protected),'PNG_Reads':len(required),'receipt_sha256':h('/tmp/scripture_repeat91_acceptance_review.json')}))
