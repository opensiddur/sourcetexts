from pathlib import Path
from lxml import etree as E
import json,hashlib,re
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');R=Path.cwd();P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master');F=C/'kaddish_yigdal_replay_fixture_v1';h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();xmlh=lambda p:hashlib.sha256(E.tostring(E.parse(str(p)),method='c14n')).hexdigest();r=json.loads((C/'kaddish_yigdal_replay_v2.json').read_text());assert r['status']=='PASS'and len(r['passes'])==2 and not r['input_or_code_drift'];manifest=json.loads((C/'kaddish_yigdal_execution_inputs_v2.json').read_text());assert len(manifest)==59287 and h(C/'kaddish_yigdal_execution_inputs_v2.json')==r['execution_input_manifest_sha256'];drift=[p for p,d in manifest.items()if not Path(p).exists()or h(Path(p))!=d];assert not drift,drift[:5]
final=json.loads((C/'kaddish_yigdal_final_receipt_v2/report.json').read_text());repos={'R':R,'S':S,'P':P.parent};assert len(final['current_file_sha256'])==40
for k,v in final['current_file_sha256'].items():assert h(repos[k[0]]/k[2:])==v
owners=['prayerbook_for_the_day_of_atonement-heidenheim-1965-he','prayerbook_for_the_day_of_atonement-marmorstein-1965-en','machzor_expanded-opensiddur-he'];current={str(p.relative_to(P)):xmlh(p)for o in owners for p in(P/o).glob('*.xml')};private={str(p.relative_to(F/'projects/project')):xmlh(p)for o in owners for p in(F/'projects/project'/o).glob('*.xml')};assert current==private and len(current)==3031
src=Path('sources/marmorstein_yom_kippur_day/encoding_amendments/urns_and_sources_20261214');FS=F/'sources'/src;assert (FS/'managed_outputs.json').read_bytes()==(S/src/'managed_outputs.json').read_bytes();ledger=json.loads((FS/'managed_outputs.json').read_text());protected=set(current)-set(ledger['managed_xml']);assert len(protected)==7 and all(h(P/p)==h(F/'projects/project'/p)for p in protected);assert h(P/'machzor_expanded-opensiddur-he/kaddish_titqabbal.xml')==final['current_file_sha256']['P/project/machzor_expanded-opensiddur-he/kaddish_titqabbal.xml']
for f in ['divine_title_policy/cleanup.json','divine_title_policy/cleanup_preimages.tar.gz','identity_sources.json','canonical_factors.json']:assert (FS/f).read_bytes()==(S/src/f).read_bytes(),f
cold=json.loads((C/'cold_schema_seed_v1/receipt.json').read_text());assert h(C/'cold_schema_seed_v1/receipt.json')==r['cold_validation_receipt_sha256']
for f,k in [('jlptei.odd.xml.relaxng','rng_sha256'),('jlptei.odd.xml.schematron.xslt','schematron_sha256')]:assert h(R/'schema'/f)==h(F/'processor/schema'/f)==cold[k]
producer=json.loads((C/'yigdal_producers_v2.json').read_text());assert producer['status']=='PASS'and len(producer['documents'])==8
for d in producer['documents']:assert d['equal']and xmlh(P/d['path'])==d['generated_c14n_sha256']==d['committed_candidate_c14n_sha256']
exe=json.loads((C/'yigdal_executable_review_20261215/review.json').read_text());em=json.loads(Path(exe['manifest']['path']).read_text());assert h(Path(exe['manifest']['path']))==exe['manifest']['sha256'];exdrift=[]
for group in ['files','provider_sources','current_registry_and_occurrence_files']:
 for d in em[group]:
  if h(Path(d['path']))!=d['sha256']:exdrift.append(d['path'])
assert not exdrift,exdrift
checks=json.loads((C/'kaddish_yigdal_final_checks_v1/report.json').read_text());assert checks['status']=='PASS'and checks['scanned_files']==3031 and not checks['finding_counts']and not checks['files_with_findings']and checks['reference_validation_exit_code']==0 and len(checks['changed_schema_validated'])==15
for d in checks['changed_schema_validated']:assert d['valid']and h(P/d['path'])==d['sha256']
registry=json.loads((C/'kaddish_yigdal_registry_checks_v1.json').read_text());assert registry=={'registry':0,'features':0,'names':0}
trace=C/'claude_kaddish_yigdal_presentation_v2.stream.jsonl';reads=[];result=None
for line in trace.read_text().splitlines():
 x=json.loads(line)
 if x.get('type')=='assistant':
  for n in x.get('message',{}).get('content',[]):
   if n.get('type')=='tool_use'and n.get('name')=='Read':reads.append(n['input'].get('file_path'))
 if x.get('type')=='result':result=x
assert result and not result['is_error']and 'claude-opus-5-5'in result['modelUsage'];m=re.search(r'```json\s*(.*?)\s*```',result['result'],re.S);verdict=json.loads(m[1]if m else result['result']);assert verdict['status']=='ACCEPTED';pngs=sorted({p for p in reads if p and p.endswith('.png')});assert len(pngs)==22 and all(Path(p).is_file()for p in pngs)
proof={'status':'PASS','execution_inputs_rehashed':len(manifest),'input_drift':drift,'current_receipt_file_bindings':40,'current3031_vs_final_private_outputs_exact':True,'protected_files_exact':sorted(protected),'actual_realproducer_outputs_exact':8,'executable_manifest_current_drift':exdrift,'actual_changed_schema_bound_files':15,'whole_owned_Namefindings':0,'reference_exit':0,'registry_features_names_allzero':True,'Claude_actual_model':'claude-opus-5-5','Claude_PNG_Read_coverage':22,'Claude_scoped_presentation_status':verdict['status'],'PNG_current_hashes':[{'path':p,'sha256':h(Path(p))}for p in pngs]};Path('/tmp/kaddish_yigdal_final_acceptance_proof.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in proof.items()if k!='PNG_current_hashes'},ensure_ascii=False,indent=2))
