from pathlib import Path
from lxml import etree as E
import tarfile,json,hashlib,collections,re,io
from copy import deepcopy
from opensiddur.importer.scan.amendments import remap_text_references
from opensiddur.importer.heidenheim_1965.identities import REVIEWED_EXACT_IDENTITIES
from opensiddur.importer.util.divine_names import unwrap_rejected_titles
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');D=C/'yigdal_stage_v1';R=Path.cwd();S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master');P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master');h=lambda b:hashlib.sha256(b).hexdigest();dig=lambda r:h(E.tostring(r,method='c14n'));report=json.loads((C/'kaddish_yigdal_final_receipt_v1/report.json').read_text());assert h((D/'preimages.tar.gz').read_bytes())==report['preimages_sha256']
with tarfile.open(D/'preimages.tar.gz')as a:images={m.name:a.extractfile(m).read()for m in a.getmembers()};assert len(images)==29
p_proof=[];newmap=REVIEWED_EXACT_IDENTITIES
for x in report['project_files']:
 before=E.fromstring(images['P/'+x['path']]);assert dig(before)==x['before_c14n_sha256'];text=''.join(before.itertext());refs=remap_text_references(before,newmap,exact=True);removed=unwrap_rejected_titles(before,project=Path(x['path']).parent.name);after=E.parse(str(P/x['path'])).getroot();assert refs==x['reference_fields']and removed==x['title_wrappers_removed'];assert dig(before)==dig(after)==x['after_c14n_sha256'];assert ''.join(after.itertext())==text;p_proof.append({'path':x['path'],'reference_fields':refs,'title_wrappers_removed':removed,'all_other_XML_exact':True})
# Compare every leaf in actual source authority JSON against the archived beforeimage.
def diffs(a,b,path=()):
 assert type(a)==type(b)
 if isinstance(a,dict):
  assert a.keys()==b.keys()
  for k in a:yield from diffs(a[k],b[k],path+(k,))
 elif isinstance(a,list):
  assert len(a)==len(b)
  for i,(x,y)in enumerate(zip(a,b)):yield from diffs(x,y,path+(str(i),))
 elif a!=b:yield path,a,b
source_proof=[];report_hash_mismatches=[];hashmap={x['before_sha256']:x['after_sha256']for x in report['source_files']}
for x in report['source_files']:
 raw=images['S/'+x['path']];actual=(S/x['path']).read_bytes();assert h(raw)==x['before_sha256'];report_hash_mismatches.extend([{'path':x['path'],'reported':x['after_sha256'],'actual':h(actual)}]if h(actual)!=x['after_sha256']else[]);ds=list(diffs(json.loads(raw),json.loads(actual)));refs=0
 for path,old,new in ds:
  if path[-1]in {'corresp','stanza'}:
   full='urn:x-opensiddur:text:'+old if old.startswith('poem:')else old;target=newmap[full];assert new==(target.removeprefix('urn:x-opensiddur:text:')if old.startswith('poem:')else target);refs+=1
  else:assert path[-1]=='resolved_sha256'and hashmap[old]==new
 assert refs==x['reference_fields'];source_proof.append({'path':x['path'],'exact_reference_leaves':refs,'extra_live_hash_rebindings':len(ds)-refs,'all_words_structure_embeddedXML_unchanged':True})
# Two explicit active source approval hash rebindings only.
for path in ['sources/marmorstein_rosh_hashanah_2/batches/morning_s25_s45/source_approval.json','sources/marmorstein_yom_kippur_day/batches/morning_s5_s25/source_approval.json']:
 ds=list(diffs(json.loads(images['S/'+path]),json.loads((S/path).read_bytes())));assert len(ds)==1 and ds[0][0]==('working_readings_sha256',)and hashmap[ds[0][1]]==ds[0][2]
# Registry rows: exact known family transfer; existing root unchanged; generic children.
def lines(b):return {x['urn']:x for x in map(json.loads,b.decode().splitlines())}
old=lines(images['R/specs/urn_registry/poem.jsonl']);new=lines((R/'specs/urn_registry/poem.jsonl').read_bytes());removed=set(old)-set(new);added=set(new)-set(old);assert removed==set(newmap)and added==set(newmap.values())-{'urn:x-opensiddur:text:poem:yigdal'}
assert all(old[k]==new[k]for k in old.keys()&new.keys())
for k in added:assert new[k]['parent']=='urn:x-opensiddur:text:poem:yigdal'and new[k]['label_en']=='Yigdal / '+k.rsplit('/',1)[-1]
old=lines(images['R/specs/urn_registry/siddur.jsonl']);new=lines((R/'specs/urn_registry/siddur.jsonl').read_bytes());assert old.keys()==new.keys();sid=0
for k in old:
 a=deepcopy(old[k]);
 if 'references'in a:a['references']=[newmap.get(v,v)for v in a['references']]
 assert a==new[k]
 sid+=old[k]!=new[k]
# Authenticate rederived title contract and preserve prior accepted ledger entries.
A='sources/marmorstein_yom_kippur_day/encoding_amendments/urns_and_sources_20261214/';oldtitle=json.loads(images['S/'+A+'divine_title_policy/cleanup.json']);title=json.loads((S/(A+'divine_title_policy/cleanup.json')).read_text());assert len(title['documents'])==161 and sum(x['removed_wrappers']for x in title['documents'])==277
with tarfile.open(fileobj=io.BytesIO((S/(A+'divine_title_policy/cleanup_preimages.tar.gz')).read_bytes()))as a:arch={m.name:a.extractfile(m).read()for m in a.getmembers()}
with tarfile.open(fileobj=io.BytesIO(images['S/'+A+'divine_title_policy/cleanup_preimages.tar.gz']))as a:oldarch={m.name:a.extractfile(m).read()for m in a.getmembers()}
assert set(arch)==set(oldarch)|{'prayerbook_for_the_day_of_atonement-heidenheim-1965-he/yigdal.xml'}
for path,raw in oldarch.items():
 r=E.fromstring(raw);remap_text_references(r,newmap,exact=True);assert dig(r)==dig(E.fromstring(arch[path]))
for x in title['documents']:
 r=E.fromstring(arch[x['path']]);assert dig(r)==x['before_c14n_sha256'];assert unwrap_rejected_titles(r,project=Path(x['path']).parent.name)==x['removed_wrappers'];assert dig(r)==x['after_c14n_sha256']
oldledger=json.loads(images['S/'+A+'managed_outputs.json']);ledger=json.loads((S/(A+'managed_outputs.json')).read_text());assert oldledger.keys()==ledger.keys()
for k in oldledger:
 if k!='accepted_c14n_sha256':assert oldledger[k]==ledger[k]
assert oldledger['accepted_c14n_sha256'].keys()==ledger['accepted_c14n_sha256'].keys();extra=[]
for k,v in oldledger['accepted_c14n_sha256'].items():assert set(v)<=set(ledger['accepted_c14n_sha256'][k]);extra.extend((k,a)for a in set(ledger['accepted_c14n_sha256'][k])-set(v))
assert len(extra)==2
proof={'status':'PASS'if not report_hash_mismatches else'HOLD_REPORT_HASH_BINDING','report_hash_mismatches':report_hash_mismatches,'archived_preimages':len(images),'project_outputs':p_proof,'source_outputs':source_proof,'source_reference_substitutions':sum(x['exact_reference_leaves']for x in source_proof),'registry_removed':14,'registry_added_children':13,'registry_existing_root_unchanged':True,'registry_structural_reference_records':sid,'title_contract_documents':161,'title_contract_wrappers':277,'title_archive_original_entries_preserved_by_exact_remap':160,'managed_ledger_additions':extra};print(json.dumps(proof,ensure_ascii=False,indent=2));Path('/tmp/yigdal_final_receipt_independent_proof.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
