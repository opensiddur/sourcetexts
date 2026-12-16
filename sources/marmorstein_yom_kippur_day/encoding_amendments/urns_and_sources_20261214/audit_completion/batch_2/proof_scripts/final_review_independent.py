from pathlib import Path
from lxml import etree as E
from PIL import Image
import json,hashlib
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');B=C/'audit_completion_20261215/batch_2';R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');load=lambda p:json.loads(Path(p).read_text());h=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();ch=lambda p:hashlib.sha256(E.tostring(E.parse(str(p)),method='c14n')).hexdigest();v=load(B/'presentation_review.json');assert v['status']=='ACCEPTED_BOUNDED_METADATA_PRESENTATION';r=load(B/'replay_independent_review.json');assert all(h(p)==x for p,x in r['evidence_sha256'].items());code=load(B/'code_review.json');assert code['status']=='APPROVED_BOUNDED_CODE';assert all(h(p)==x for p,x in code['input_sha256'].items())
assert len(v['candidate41_inputs'])==41
for p,x in v['candidate41_inputs'].items():assert h(B/'candidate/project'/p)==x['file_sha256']and ch(B/'candidate/project'/p)==x['c14n_sha256']
assert all(h(p)==x for p,x in v['guideline_and_render_bindings'].items())
for x in v['machine_reports']:assert h(x['path'])==x['sha256']and x['status']=='PASS'
for key,items in v['artifacts'].items():
 base=B/'atomic_bible'/key if key.startswith('sample_')else B/key
 assert all(h(base/p)==x for p,x in items.items()),key
reads={};errors=set()
def parse_trace(path):
 local={};bad=set()
 def walk(o):
  if isinstance(o,dict):
   if o.get('type')=='tool_use'and o.get('name')=='Read':local[o['id']]=o.get('input',{}).get('file_path')
   if o.get('type')=='tool_result'and o.get('is_error'):bad.add(o.get('tool_use_id'))
   for z in o.values():walk(z)
  elif isinstance(o,list):
   for z in o:walk(z)
 for line in Path(path).read_text().splitlines():walk(json.loads(line))
 return {p for i,p in local.items()if i not in bad},[p for i,p in local.items()if i in bad]
m=load(B/'atomic_bible/visual_manifest.json');assert m['all_images']==413 and m['unique_rgb']==295 and m['exact_rgb_reuse']==118;native=set();tracepaths=[]
for sl in v['final_visual_coverage']['atomic_independent_slices']:
 name=sl['slice'];p=B/'atomic_bible'/(name+'.stream.jsonl');q=B/'atomic_bible'/(name+'_review.json');assert h(p)==sl['raw_trace_sha256']and h(q)==sl['review_json_sha256'];assert load(q)['status']=='ACCEPTED_BOUNDED_METADATA';seen,bad=parse_trace(p);assert not[x for x in bad if x and x.endswith('.png')];native.update(seen);tracepaths.extend([p,q])
required={x['read_representative']for x in m['images']};assert len(required)==295 and required<=native
rgb={};sizes={}
for row in m['images']:
 p=Path(row['path']);assert h(p)==row['sha256']
 with Image.open(p)as im:rgb[str(p)]=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest();sizes[str(p)]=im.size
 assert rgb[str(p)]==row['rgb_sha256']
for row in m['images']:assert rgb[row['path']]==rgb[row['read_representative']]and sizes[row['path']]==sizes[row['read_representative']]
cap=v['final_visual_coverage']['caption_review'];assert cap['status']=='ACCEPTED'and h(cap['raw_path'])==cap['sha256']and h(cap['normalized_path'])==cap['normalized_sha256'];seen,bad=parse_trace(cap['raw_path']);capimgs=set(map(str,(B/'captions_candidate_v3').glob('*.png')));assert len(capimgs)==40 and capimgs<=seen;assert not[x for x in bad if x and x.endswith('.png')];assert len(required)+len(capimgs)==335
checks=load(B/'final_checks/report.json');assert checks['status']=='PASS'and len(checks['documents'])==41;assert all(x['schema']and x['name_findings']==0 and h(B/'candidate/project'/x['path'])==x['sha256']for x in checks['documents']);assert all(checks[k]==0 for k in ['references','registry','names','features'])
proof=load(B/'actual_data_review.json');assert proof['status']=='APPROVED_BOUNDED_ACTUAL_BATCH2_DATA';exe=load(B/'executable_review.json');assert exe['status']=='APPROVED_EXECUTABLE_RANGES_AND_CAPTIONS';assert all(h(p)==x for p,x in exe['candidate_input_sha256'].items());assert all(h(p)==x for p,x in exe['original_input_sha256'].items())
evidence=[Path(__file__),B/'presentation_review.json',B/'atomic_bible/visual_manifest.json',B/'replay_independent_review.json',C/'completion_batch2_replay_v1.json',C/'completion_batch2_execution_inputs_v1.json',B/'actual_data_review.json',B/'executable_review.json',B/'code_review.json',B/'code_review_initial.json',B/'final_checks/report.json',Path(cap['raw_path']),Path(cap['normalized_path']),Path(v['source_flags']['source_disposition_path'])]+tracepaths
result={'status':'ACCEPTED','decision':'approved','blocking_findings':[],'scope':'Bounded batch2 ONLY:676explicit ownScripture sourceattrs+334ownquotation types in28files;24composite role/action retargets in13HEfiles;41candidateXML total. No wholevolumeUX or overallURN/source/roleaudit-complete claim.','reviewer':'Independent Codex agent /root/ci_regression_review','verified':{'code':'SharedAPI approvedafter S1ownerunioncoverage andS2unsafeownercontext fixes;29tests37subtests. OriginalBiblequote guard remains protected; no generic source removal.','current_candidate_bindings':41,'schema_Name_checks':41,'refs_registry_namegrammar_features':'all0','executable':'460actualBibleranges identicalwords/Names/conditions/notes/PBs/choices;96captionprioritycompiles preserveownwording/facs/type andforeignsemanticchildselection;44jointcaptions unchanged inaffectedfiles.','full_replay':r['full_phases'],'independent_replay':'3089finalpaths+C14Nexact;7protected byteequal;59349inputhashes0drift;executedD/currentR Python exact.','title_intersections':r['title_intersections'],'title_archive_manifest_unchanged':True,'actual_fresh_native_PNG_Reads':335,'actual_Bible_Read_representatives':295,'actual_caption_Reads':40,'additional_exact_RGB_size_proven_duplicates':118,'total_final_images_covered':453,'missing_images':0,'actual_atomic_accepted_slices':8,'atomic_Bible_samples':16,'image_reuse_method':'Independently decoded all413BiblePNG RGB bytes andsizes, verified118duplicates against nativeReadrepresentatives; this is not pixel-only acceptance. All295representatives and40captionPNGs have actualsuccessfulReadcalls in hashedrawtraces.','render_artifacts_and_guideline_hashes':True,'all_machine_reports':18},'presentation_scope_and_rejections':v['harness_history'],'explicit_limits_and_followups':v['limits_and_followups'],'source_flags':v['source_flags'],'model':'ActualClaudeOpus5.5; mediumrequested, actualserved effort not independentlyobservable.','no_production_edits':True,'evidence_sha256':{str(p):h(p)for p in evidence}}
(B/'final_acceptance_review.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(h(B/'final_acceptance_review.json'))
