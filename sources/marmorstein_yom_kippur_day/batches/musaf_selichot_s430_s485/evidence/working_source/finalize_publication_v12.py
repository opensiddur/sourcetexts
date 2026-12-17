from pathlib import Path
import subprocess,json,hashlib,shutil,datetime
B=Path(__file__).parent;R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master');P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master');D=S/'sources/marmorstein_yom_kippur_day/batches/musaf_selichot_s430_s485';E=D/'evidence/working_source';O=Path('/home/efeins/src/opensiddur-repos/output/marmorstein_yom_kippur_day')
def read(p):return json.loads(p.read_text())
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def api(path):return json.loads(subprocess.check_output(['gh','api',path],text=True))
expected={'opensiddur-processor':('7b69f62cb05659aaf31ae2732fd8c4fb573a8f36',366),'sourcetexts':('f2a077a2df7b1ad3692359cfd61e286cf30ad7de',62),'opensiddur-projects':('0ceba644828cc6eb3ceadfeb61eba58105aaabd4',122)}
verified={}
for repo,(head,number)in expected.items():
 pr=api(f'repos/opensiddur/{repo}/pulls/{number}');assert pr['head']['sha']==head and not pr['draft']and pr['state']=='open'and pr['mergeable']is not False,(repo,pr.get('mergeable'))
 checks=api(f'repos/opensiddur/{repo}/commits/{head}/check-runs')['check_runs'];latest={}
 for c in checks:
  if c['name']not in latest or c['id']>latest[c['name']]['id']:latest[c['name']]=c
 for c in latest.values():assert c['status']=='completed'and c['conclusion']in ['success','skipped','neutral'],(repo,c['name'],c['status'],c['conclusion'])
 if repo!='sourcetexts':assert latest,repo
 verified[repo]={'PR':pr['html_url'],'head':head,'title':pr['title'],'draft':False,'mergeable':pr['mergeable'],'CI':[{'name':c['name'],'status':c['status'],'conclusion':c['conclusion'],'url':c['html_url']}for c in latest.values()],'no_checks_configured':not bool(latest)}
freeze=read(B/'accepted_input_freeze_v10.json')
for rel,digest in freeze['projects_sha256'].items():assert sha(P/'project'/rel)==digest,rel
for name,digest in freeze['artifacts_sha256'].items():assert sha(Path(name))==digest,name
for name,digest in freeze['public_outputs_sha256'].items():assert sha(Path(name))==digest,name
publication={'status':'pushed_and_verified','accepted_prefix':485,'total_scans':703,'remaining_scans':218,'next_scan':486,'repositories':verified,'source_followup':'This receipt is appended after the accepted source payload commit shown above. Its own commit is discoverable in Git; no source/recipe/reading bytes changed in this publication follow-up.','accepted_artifact_provenance':'Exact frozen v10 artifacts generated and independently reviewed before upstream branch maintenance; no claim of regeneration with the merged exporter. All8artifact and12publicoutput hashes remain exact.','upstream_maintenance':'290 already-merged registry entries reconciled,818 companionCIerrors resolved; currentmain merged with registrysemanticdictionaryunchanged. No maḥzor importer, XML or settings changes.','reviews':['evidence/working_source/upstream_registry_reconciliation_review_v11.json','evidence/working_source/upstream_merge_equivalence_review_v12.json'],'merge_order':'Merge processor#366 first, then rerun projects validation against main before merging#122; sources#62 carries the accepted reading evidence.'}
write(D/'publication.json',publication);write(B/'publication_verification_v12.json',publication)
c=read(D/'checklist.json');c['status']='accepted';c['gates']['commit_push_all_three_PRs']='complete; all three accepted payloads pushed, titles/descriptions updated, configured current checks passed; see publication.json';write(D/'checklist.json',c)
c=read(D/'source_reading_checkpoint.json');c['remaining_gates']=[];c['publication']='publication.json';write(D/'source_reading_checkpoint.json',c)
a=read(D/'source_approval.json');a['batch_acceptance']='accepted and published to all three non-draft PRs; configured checks passed; see publication.json';a['upstream_registry_followup']='evidence/working_source/upstream_registry_reconciliation_review_v11.json';a['upstream_merge_equivalence']='evidence/working_source/upstream_merge_equivalence_review_v12.json';write(D/'source_approval.json',a)
a=read(D/'acceptance.json');a['publication']='publication.json';a['registry_records_after_upstream_sync']=72500;a['post_acceptance_maintenance']={'registry_review':'evidence/working_source/upstream_registry_reconciliation_review_v11.json','merge_review':'evidence/working_source/upstream_merge_equivalence_review_v12.json','source_XML_settings_and_accepted_artifacts_unchanged':True};write(D/'acceptance.json',a)
for p in[O/'acceptance.json',O/'musaf_selichot_s430_s485/acceptance.json']:write(p,a)
# Preserve the post-acceptance maintenance record without rewriting frozen v10 evidence.
names=['new_upstream_identity_overlap_review_v12.json','upstream_registry_reconciliation_plan_v11.json','upstream_registry_reconciliation_receipt_v11.json','upstream_registry_reconciliation_review_v11.json','independent_registry_only_freeze_v11.json','registry_reconciliation_check_v11.log','reconcile_upstream_registry_v11.py','upstream_merge_registry_resolution_v12.json','upstream_merge_equivalence_review_v12.json','merged_main_importer_tests_v12.log','publication_verification_v12.json','finalize_publication_v12.py']
for n in names:shutil.copyfile(B/n,E/n)
shutil.copyfile(R/'specs/SCAN_DIGITIZATION_INSTRUCTIONS.md',E/'scan_digitization_instructions_after_upstream_v12.md')
write(E/'projects_CI_initial_failure_v11.json',{'status':'resolved','run':'https://github.com/opensiddur/opensiddur-projects/actions/runs/47784653882','raw_log_cache_path':str(B/'projects_ci_job_v10.log'),'raw_log_sha256':sha(B/'projects_ci_job_v10.log'),'errors':[line for line in(B/'projects_ci_job_v10.log').read_text().splitlines()if 'ERROR:'in line],'cause':'Companion processor branch lacked290registryentriesalreadymergedupstream; all818errors covered exactly. Attempt2passedafteradditivesync; finalverificationchecksafterupstreammerge above.'})
write(B/'accepted_registry_completion_freeze_v12.json',{'status':'accepted_publication_complete','original_frozen_acceptance_sha256':sha(B/'accepted_input_freeze_v10.json'),'processor_final_commit':expected['opensiddur-processor'][0],'registry_sha256':{p.name:sha(p)for p in(R/'specs/urn_registry').glob('*.jsonl')},'scan_guidance_sha256':sha(R/'specs/SCAN_DIGITIZATION_INSTRUCTIONS.md'),'projects_sha256':freeze['projects_sha256'],'artifacts_sha256':freeze['artifacts_sha256'],'public_outputs_sha256':freeze['public_outputs_sha256'],'artifact_scope':'Frozen accepted v10 exports retained byte-for-byte; current merged exporter was not used to regenerate them.'})
shutil.copyfile(B/'accepted_registry_completion_freeze_v12.json',E/'accepted_registry_completion_freeze_v12.json')
if not(E/'final_byte_manifest_v10.json').exists():shutil.copyfile(E/'final_byte_manifest.json',E/'final_byte_manifest_v10.json')
records=[{'path':str(p.relative_to(E)),'sha256':sha(p),'bytes':p.stat().st_size}for p in sorted(E.rglob('*'))if p.is_file()and p.name!='final_byte_manifest.json'];write(E/'final_byte_manifest.json',{'status':'accepted_and_published','scope':[430,485],'files':records,'native_images_and_exports':'outside Git; exact hashes retained','authoritative_acceptance':'../../acceptance.json','publication':'../../publication.json'})
print('Publication verified for all3PRs; currentCI green (source repo hasno configuredchecks);',len(records),'evidencefiles frozen.')
