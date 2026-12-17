from pathlib import Path
import json,hashlib,shutil,gzip,tarfile,io
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');B=C/'audit_completion_20261215/batch_1';D=C/'completion_batch1_checkpoint';D.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def cp(p,rel):q=D/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)
def js(rel,x):q=D/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
replay=json.loads((C/'completion_batch1_replay_v1.json').read_text());assert replay['status']=='PASS'and len(replay['passes'])==2;assert all(x['expected_own_files']==3089 and x['protected_byte_equal_files']==7 and not x['postimage_differences']for x in replay['passes']);assert not replay['input_or_code_drift'];assert json.loads((B/'final_acceptance_review.json').read_text())['status'].startswith(('APPROV','ACCEPT'));assert json.loads((B/'visual_final_review.json').read_text())['decision']['status']=='ACCEPTED';assert json.loads((B/'final_checks/report.json').read_text())['status']=='PASS'
for name in ['actual_data_review.json','executable_review.json','replay_independent_review.json','final_acceptance_review.json']:cp(B/name,'reviews/'+name)
for source,rel in [(C/'audit_completion_20261215/roles/role_semantic_review.json','reviews/role_semantic_review.json'),(C/'audit_completion_20261215/roles/code_review.json','reviews/code_review.json'),(C/'audit_completion_20261215/ownership/next_batch_review.json','reviews/ownership_semantic_review.json'),(C/'audit_completion_20261215/ownership/approved_14_whole_work_records.json','reviews/approved_14_bindings.json')]:cp(source,rel)
for name in ['works_presentation_initial_review.json','caption_presentation_initial_review.json','visual_final_review.json','works_presentation_artifacts.json','caption_presentation_artifacts.json','caption_pixel_comparison.json','baseline_html_comparison.json']:cp(B/name,'presentation/'+name)
for kind in['works_presentation','caption_presentation']:cp(B/kind/'scope.json','presentation/'+kind+'_scope.json');cp(B/kind/'cdp_capture_report.json','presentation/'+kind+'_capture.json')
cp(B/'candidate/preimages.tar.gz','preimages.tar.gz');cp(B/'candidate/report.json','decisions.json');cp(C/'completion_batch1_replay_v1.json','verification/replay.json');cp(B/'final_checks/report.json','verification/schema_names_registry_features_references.json')
p=C/'completion_batch1_execution_inputs_v1.json';q=D/'verification/execution_inputs.json.gz';q.write_bytes(gzip.compress(p.read_bytes(),mtime=0));assert gzip.decompress(q.read_bytes())==p.read_bytes()
for p in B.glob('*.py'):cp(p,'proof_scripts/'+p.name)
cp(B/'capture_html.mjs','proof_scripts/capture_html.mjs')
# Selected executable review evidence stays lossless; databases and rendered media stay outside Git.
xml={}
for prefix,base in [('postimages',B/'candidate/project'),('executable',B/'executable_evidence')]:
 if base.exists():
  for p in base.rglob('*.xml'):xml[prefix+'/'+str(p.relative_to(base))]=p.read_bytes()
for kind in['works_presentation','caption_presentation']:
 for p in(B/kind).glob('*.xml'):xml['presentation/'+kind+'/'+p.name]=p.read_bytes()
with tarfile.open(D/'xml_evidence.tar.gz','w:gz')as t:
 for name,raw in sorted(xml.items()):i=tarfile.TarInfo(name);i.size=len(raw);i.mtime=0;t.addfile(i,io.BytesIO(raw))
js('xml_evidence_members.json',{name:hashlib.sha256(raw).hexdigest()for name,raw in xml.items()})
for p in(B/'executable_evidence').glob('*.json'):cp(p,'verification/executable/'+p.name)
source=Path('/tmp/yk-day/cache/marmorstein_yom_kippur_day/pages/s322.jpg');js('presentation/source_language_evidence.json',{'scan':322,'archive_leaf':321,'facs':'https://archive.org/download/mahzor-lyom-kipur-jenny-marmorstein-1965/page/n321.jpg','source_image_sha256':sha(source),'crop_sha256':sha(B/'source_s322_rubric.png'),'printed_language':'en','printed_instruction':'When the scroll of the Torah is returned to the Holy Ark:','decision':'Retain exactoriginalsourceinstructioninHebrewwitnessandservicecontext;notinsidepureprovider. InitialvisualproposaltoomitEnglishwasrejectedbysourceevidence.'})
js('acceptance.json',{'status':'ACCEPTED_BOUNDED_FOURTEEN_CANONICAL_UNITS_AND_EIGHT_SPEAKER_CORRECTIONS','scope':{'canonical_units':14,'pure_providers':28,'wordless_wrappers':28,'caption_files':2,'caption_attribute_changes':8,'project_files_changed':58,'quote_markers_unmapped':76,'unused_registry_records_retired':133,'new_canonical_text_identities':0},'authority':'Independentlyreviewedcurrentmetadataamendment. Originalaccepted703scanreadings/frozenrecipes/approvalsareunchanged. LatestuserpolicyretainssharedroleURNsonreusablecaptionsincludingabbreviations.','preserved':'Everyword/point/Name/quotationprovenance/choice/condition/facsimile/credit/licence;currentcallertargetsandrowextents;allreusableroledefinitions.','caption_changes':'Fourwrongjoint-rolecaptionsthatactuallyreadחזןretargetreader;fourlabelsforpresenttextuse-descriptiontype. Nocaptiondeletions.','independent_execution':{'ranges':336,'third_project_pairs':42,'caption_priority_compiles':32,'routes':['Shabbattrue','Shabbatfalse','Shabbatunknown']},'presentation':'ClaudeOpus5.5requestedmediumreadall39finalimages(26PDFpages13HTMLviewports),thenadjudicatedsource/baseline/compiledXML. PrintedEnglishrubricretained. All8captionHTMLcapturesarepixel-identicalbefore/after;allnonemptyparagraphsandlinksidenticalinbothcomponents.','replay':replay,'tests':'22focusedtestspassed27subtests;lintandformatpass. Separateindependentfocusedrunsrecordedincode_review.json.','title_guards':'Noaffectedsourcefilesintersecttitlemanifest;161documents277wrappersunchanged.','residual_ux':['ExistingHTMLcaption-on-own-linewhenproviderisblockcontent.','ExistingRTL-columnformattingofprintedEnglishrubricsandPDFlinkborderstyling.'],'limits':'Boundedsemanticandpresentationacceptance;notcompleteURN/source/roleauditandnotrefreshedwholevolumefinalexports.'})
(D/'README.md').write_text('''# Accepted next canonical units and speaker corrections

Fourteen existing canonical text units now have paired pure providers and wordless structural wrappers. No identity or translation is invented. Seventy-six unused quote-context mappings and133unused registry records are retired without removing genuine quotation/adaptation provenance. Two service files carry exactly eight speaker attribute corrections: four joint roles become reader, and four labels introducing present text use description notes. All reusable role identities, abbreviations, words and source links remain.

The current user clarification explicitly recognizes captions such as קהל וחזן as reusable instructions. The rejected blanket role-removal proposal has no implementation or authority. Action-bearing captions and canonical scope conflicts remain separate pending cases.

Independent data, executable, replay and final PDF/HTML reviews are included. The executable review covers336ranges,42third-project pairs and32caption-priority compiles. Both full replays match3089XML files with seven protected files unchanged and no input drift. Source credits/licences, words, pointing, names, conditions, choices and page provenance remain exact. No title-cleanup bindings change.

Initial visual findings are preserved and adjudicated with source evidence. The Hebrew scan322 itself prints the English Torah-return direction; deleting it would be an error. Every one of eight before/after caption HTML viewports is pixel-identical. Existing output-stage layout differences are recorded for whole-volume UX review. This acceptance covers the bounded semantic changes and their exports, not the remaining broader audit.

Raw scans, PDFs/HTML, screenshots, model streams and private databases remain outside Git. Exact preimages, compressed XML/execution bindings, independent decisions, source-image hashes and final artifact hashes are retained.
''')
js('checksums.json',{str(p.relative_to(D)):sha(p)for p in D.rglob('*')if p.is_file()and p.name!='checksums.json'});print('Packaged',D)
