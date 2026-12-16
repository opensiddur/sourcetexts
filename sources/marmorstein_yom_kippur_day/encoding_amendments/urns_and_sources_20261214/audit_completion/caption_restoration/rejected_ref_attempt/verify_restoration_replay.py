from pathlib import Path
import sys,json,hashlib,tempfile,os,traceback
D=Path('/home/efeins/.cache/opensiddur/urn-review-20261214/torah_replay_fixture_v1');C=D.parent;R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');sys.path.insert(0,str(D/'processor'));sys.dont_write_bytecode=True
from lxml import etree as E
from opensiddur.common.constants import REPO_ROOT
from opensiddur.importer.util import validation
from opensiddur.importer.util.constants import SCHEMA_RNG_PATH,SCHEMA_SCH_XSLT_PATH
assert REPO_ROOT==D/'processor';source=D/'sources/sources/marmorstein_yom_kippur_day';project=D/'projects/project';cold_path=C/'cold_schema_seed_v1/receipt.json';cold=json.loads(cold_path.read_text());assert cold['status']=='PASS';assert cold['rng_sha256']==hashlib.sha256(SCHEMA_RNG_PATH.read_bytes()).hexdigest();assert cold['schematron_sha256']==hashlib.sha256(SCHEMA_SCH_XSLT_PATH.read_bytes()).hexdigest();validated={r['canonical_xml_sha256']for r in cold['documents']};assert len(validated)==3024
spec_path=source/'encoding_amendments/urns_and_sources_20261214/canonical_factors.json';spec=json.loads(spec_path.read_text());new=spec['after_c14n_sha256'];owners=['prayerbook_for_the_day_of_atonement-heidenheim-1965-he','prayerbook_for_the_day_of_atonement-marmorstein-1965-en','machzor_expanded-opensiddur-he'];ledger=json.loads((source/'encoding_amendments/urns_and_sources_20261214/managed_outputs.json').read_text());managed=set(ledger['managed_xml'])
# Reset only the four private candidate outputs to the exact accepted preimages.
for path in new:
 candidate=D.parent/"audit_completion_20261215/roles/restoration_candidate/project"/path
 (project/path).write_bytes((candidate if candidate.exists()else P/path).read_bytes())
expected={str(p.relative_to(P)):hashlib.sha256(E.tostring(E.parse(str(p)),method='c14n')).hexdigest()for name in owners for p in(P/name).glob('*.xml')};expected.update({str(p.relative_to(D.parent/"audit_completion_20261215/roles/restoration_candidate/project")):hashlib.sha256(E.tostring(E.parse(str(p)),method="c14n")).hexdigest()for p in(D.parent/"audit_completion_20261215/roles/restoration_candidate/project").rglob("*.xml")});expected.update({r['path']:r['after_c14n_sha256']for r in json.loads((source/'encoding_amendments/urns_and_sources_20261214/divine_title_policy/cleanup.json').read_text())['documents']});expected.update({r['path']:r['after_c14n_sha256']for name in ['speaker_captions.json','scripture_ownership.json','structural_references.json','speaker_caption_restorations.json','speaker_caption_scopes.json']for r in json.loads((source/'encoding_amendments/urns_and_sources_20261214'/name).read_text())['documents']});protected={str(p.relative_to(project)):hashlib.sha256(p.read_bytes()).hexdigest()for name in owners for p in(project/name).glob('*.xml')if str(p.relative_to(project))not in managed}
def bindings():
 files={p for p in(R/'opensiddur').rglob('*.py')};files.update([SCHEMA_RNG_PATH,SCHEMA_SCH_XSLT_PATH,cold_path,Path(__file__)])
 for book in(D/'sources/sources').glob('marmorstein*'):
  if not book.is_dir():continue
  for directory,subdirs,names in os.walk(book,followlinks=True):
   for name in names:
    p=Path(directory)/name
    if p.suffix in {'.json','.xml','.yaml','.yml','.md','.txt'}:files.add(p)
 files.update(P.rglob('*.xml'))
 return {str(p):hashlib.sha256(p.read_bytes()).hexdigest()for p in sorted(files)}
before=bindings();(C/'caption_restoration_execution_inputs_v1.json').write_text(json.dumps(before,indent=2)+'\n');actual=validation.validate;counts={'exact_cold_validated_hits':0,'fresh_validations':0,'failures':0}
def cached(xml,*args,**kwargs):
 root=E.parse(str(xml)).getroot()if isinstance(xml,Path)else E.fromstring(xml.encode()if isinstance(xml,str)else xml)
 if not args and not kwargs and hashlib.sha256(E.tostring(root,method='c14n')).hexdigest()in validated:
  counts['exact_cold_validated_hits']+=1;return True,[]
 result=actual(xml,*args,**kwargs);counts['fresh_validations']+=1;counts['failures']+=not result[0];return result
validation.validate=cached;tempfile.tempdir=str(D/'scratch');Path(tempfile.tempdir).mkdir(exist_ok=True);passes=[];result=None
try:
 from opensiddur.importer.marmorstein_yom_kippur_day.build import main
 for phase in ['fresh_from_accepted_baseline','replay_already_factored']:
  prior=dict(counts);result=main(['--source-root',str(D/'sources/sources'),'--project-directory',str(project)]);differences=[path for path,h in expected.items()if hashlib.sha256(E.tostring(E.parse(str(project/path)),method='c14n')).hexdigest()!=h];assert not differences,differences
  assert all(hashlib.sha256((project/p).read_bytes()).hexdigest()==h for p,h in protected.items())
  passes.append({'phase':phase,'result':result,'counts':{k:counts[k]-prior[k]for k in counts},'expected_own_files':len(expected),'postimage_differences':differences,'protected_byte_equal_files':len(protected),'external_corpus_xml':sum(1 for d in project.iterdir()if d.is_dir()for p in d.rglob('*.xml'))})
finally:
 after=bindings();drift=sorted(p for p in set(before)|set(after)if before.get(p)!=after.get(p));report={'status':'PASS'if len(passes)==2 and result==0 and not drift else'FAIL','passes':passes,'execution_input_manifest_sha256':hashlib.sha256((C/'caption_restoration_execution_inputs_v1.json').read_bytes()).hexdigest(),'execution_input_count':len(before),'input_or_code_drift':drift,'cold_validation_receipt_sha256':hashlib.sha256(cold_path.read_bytes()).hexdigest(),'schema_hashes_asserted_before_cache_use':True,'corpus_enumeration':'Enter each project root explicitly, including linked dependency projects, then recurse into it','limits':'Private candidate; no production installation or final PDF/HTML acceptance.'};(C/'caption_restoration_replay_v1.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
