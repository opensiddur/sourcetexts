from pathlib import Path
import sys,json,hashlib,tempfile,re,traceback
D=Path('/home/efeins/.cache/opensiddur/urn-review-20261214/ownership_fixture_v1')
sys.path.insert(0,str(D/'processor'));sys.dont_write_bytecode=True
from lxml import etree as E
from saxonche import PySaxonProcessor
from opensiddur.common.constants import REPO_ROOT
from opensiddur.importer.scan.amendments import amend_identity_sources
from opensiddur.importer.util import validation
from opensiddur.importer.util.constants import SCHEMA_RNG_PATH,SCHEMA_SCH_XSLT_PATH
assert REPO_ROOT==D/'processor'
B=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');source=D/'sources/sources/marmorstein_yom_kippur_day';project=D/'projects/project'
manifest=json.loads((source/'encoding_amendments/urns_and_sources_20261214/identity_sources.json').read_text())
seed=json.loads((Path('/tmp/yk-urn-audit-20261214/validation_cache_seed.json')).read_text());old_states={r['path']:r['canonical_xml_sha256']for r in seed['documents']}
roots={path:E.parse(str(project/path)).getroot()for path in old_states}
expected={str(p.relative_to(project)):hashlib.sha256(E.tostring(E.parse(str(p)).getroot(),method='c14n')).hexdigest()for name in ['prayerbook_for_the_day_of_atonement-heidenheim-1965-he','prayerbook_for_the_day_of_atonement-marmorstein-1965-en','machzor_expanded-opensiddur-he']for p in(project/name).glob('*.xml')}
selected=[(r['path'],roots[r['path']])for r in manifest['documents']]
assert amend_identity_sources(selected,manifest['documents'],restore=True)==14913
validated=set();changed=[]
raw=D/'expected_raw';raw.mkdir(exist_ok=True)
for path,root in roots.items():
 data=E.tostring(root,method='c14n');digest=hashlib.sha256(data).hexdigest()
 if digest==old_states[path]:validated.add(digest)
 else:
  p=raw/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(E.tostring(root,encoding='utf-8'));changed.append((p,digest))
errors={str(p):e for p,e in validation.relaxng_validate_files([p for p,_ in changed]).items()if e}
with PySaxonProcessor(license=False)as proc:
 executable=proc.new_xslt30_processor().compile_stylesheet(stylesheet_file=str(SCHEMA_SCH_XSLT_PATH))
 for path,digest in changed:
  result=executable.transform_to_string(xdm_node=proc.parse_xml(xml_text=path.read_text()))
  svrl=E.fromstring(re.sub(r'^<\?xml[^>]*\?>\s*','',result));bad=svrl.xpath('.//svrl:failed-assert|.//svrl:successful-report',namespaces=svrl.nsmap)
  if bad:errors.setdefault(str(path),[]).extend(''.join(x.itertext()).strip()for x in bad)
  else:validated.add(digest)
report={'status':'PASS'if not errors else'FAIL','unchanged_prevalidated_states':len(roots)-len(changed),'new_raw_states_validated':len(changed),'errors':errors,'rng_sha256':hashlib.sha256(SCHEMA_RNG_PATH.read_bytes()).hexdigest(),'schematron_sha256':hashlib.sha256(SCHEMA_SCH_XSLT_PATH.read_bytes()).hexdigest()}
(B/'managed_v1_schema_seed.json').write_text(json.dumps(report,indent=2)+'\n')
if errors:raise ValueError('Migrated raw schema validation failed')
actual=validation.validate;counts={'exact_validated_hits':0,'fresh_validations':0,'failures':0}
def cached(xml,*args,**kwargs):
 root=E.parse(str(xml)).getroot()if isinstance(xml,Path)else E.fromstring(xml.encode()if isinstance(xml,str)else xml)
 if not args and not kwargs and hashlib.sha256(E.tostring(root,method='c14n')).hexdigest()in validated:
  counts['exact_validated_hits']+=1;return True,[]
 result=actual(xml,*args,**kwargs);counts['fresh_validations']+=1;counts['failures']+=not result[0];return result
validation.validate=cached
tempfile.tempdir=str(D/'scratch');Path(tempfile.tempdir).mkdir(exist_ok=True)
result=None;differences=[]
try:
 from opensiddur.importer.marmorstein_yom_kippur_day.build import main
 result=main(['--source-root',str(D/'sources/sources'),'--project-directory',str(project)])
 for path,digest in expected.items():
  p=project/path
  if not p.exists()or hashlib.sha256(E.tostring(E.parse(str(p)).getroot(),method='c14n')).hexdigest()!=digest:differences.append(path)
except BaseException:
 traceback.print_exc();raise
finally:
 report={'status':'PASS'if result==0 and not differences else'FAIL','result':result,'counts':counts,'expected_own_files':len(expected),'postimage_differences':differences,'fixture_root':str(D),'schema_seed':'managed_v1_schema_seed.json','source_bindings':'ownership_rebound_v1/identity_sources.json'}
 (B/'managed_v1_replay.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps(report,indent=2))
