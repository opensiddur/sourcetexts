from pathlib import Path
from copy import deepcopy
import json,hashlib,re,tarfile,io,shutil
from lxml import etree as E
from opensiddur.importer.heidenheim_1965.factoring import factor_whole_work
from opensiddur.importer.scan.amendments import amend_caption_attributes
from opensiddur.importer.scan.authoring import normalized_xml
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');B=C/'audit_completion_20261215/batch_1';O=C/'audit_completion_20261215/ownership';P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master/sources/marmorstein_yom_kippur_day');R=Path.cwd();A=S/'encoding_amendments/urns_and_sources_20261214';out=B/'candidate';out.mkdir(exist_ok=True);sha=lambda b:hashlib.sha256(b).hexdigest();digest=lambda r:sha(E.tostring(r,method='c14n'));spec=json.loads((O/'approved_14_whole_work_records.json').read_text());roles=json.loads((C/'audit_completion_20261215/roles/candidate/speaker_captions.json').read_text());ledger=json.loads((A/'managed_outputs.json').read_text());factors=json.loads((A/'canonical_factors.json').read_text());before={};changed={};receipts=[];quote_prefixes=set()
def save(path,raw):p=out/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
def js(path,x):save(path,(json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode())
docs={p.relative_to(P):E.parse(str(p)).getroot()for project in P.iterdir()if project.is_dir()for p in project.rglob('*.xml')};assert len(docs)==24316
for transaction in spec['specifications']:
 tx=deepcopy(transaction);tx['contract']='whole-work'
 for row in tx['callers'].values():before['project/'+row['path']]=(P/row['path']).read_bytes()
 outputs,receipt=factor_whole_work(docs.items(),tx);receipts.append(receipt)
 for path,root in outputs:
  root=E.fromstring(normalized_xml(root).encode());docs[path]=changed[path]=root;factors['after_c14n_sha256'][str(path)]=digest(root)
 for row in tx['callers'].values():
  for q in row['quote_corresp']:quote_prefixes.add(re.match(r'^(.*?/quotation_[0-9]+)(?:/|$)',q)[1])
 factors['transactions'].append(tx)
role_docs=[]
for record in roles['documents']:
 path=Path(record['path']);before['project/'+str(path)]=(P/path).read_bytes();role_docs.append((str(path),deepcopy(docs[path])))
assert amend_caption_attributes(role_docs,roles['documents'])==8
for path,root in role_docs:docs[Path(path)]=changed[Path(path)]=root
for path,root in changed.items():
 save(Path('project')/path,E.tostring(root,encoding='utf-8')+b'\n');key=str(path);values=ledger['accepted_c14n_sha256'].setdefault(key,[])
 if digest(root)not in values:values.append(digest(root))
 if key not in ledger['managed_xml']:ledger['managed_xml'].append(key)
ledger['managed_xml'].sort();js(Path('amendment/canonical_factors.json'),factors);js(Path('amendment/managed_outputs.json'),ledger);js(Path('amendment/speaker_captions.json'),roles)
retired=[];lines=[]
for line in(R/'specs/urn_registry/siddur.jsonl').read_text().splitlines(keepends=True):
 row=json.loads(line)
 if any(row['urn']==q or row['urn'].startswith(q+'/')for q in quote_prefixes):retired.append(row)
 else:lines.append(line)
retired_set={r['urn']for r in retired}
for path,root in docs.items():
 for node in root.iter():
  for value in [*node.attrib.values(),*((node.text or '',)if node.tag=='{http://www.tei-c.org/ns/1.0}idno'else())]:
   for tok in value.split():
    if tok.startswith('urn:x-opensiddur:text:siddur:'):
     assert tok not in retired_set and not any(tok[:m.start()]in retired_set for m in re.finditer(r'[/@#]',tok)),(str(path),tok)
save(Path('registry/siddur.jsonl'),''.join(lines).encode());before['registry/siddur.jsonl']=(R/'specs/urn_registry/siddur.jsonl').read_bytes()
for name in ['canonical_factors.json','managed_outputs.json']:before['amendment/'+name]=(A/name).read_bytes()
with tarfile.open(out/'preimages.tar.gz','w:gz')as t:
 for name,raw in sorted(before.items()):i=tarfile.TarInfo(name);i.size=len(raw);i.mtime=0;t.addfile(i,io.BytesIO(raw))
js(Path('report.json'),{'status':'CANDIDATE_NOT_ACCEPTED','works':14,'providers':28,'wordless_wrappers':28,'caption_operations':8,'caption_files':2,'changed_project_files':len(changed),'retired_registry_records':retired,'quote_markers_unmapped':sum(len(r['quote_corresp'])for tx in spec['specifications']for r in tx['callers'].values()),'receipts':receipts,'postimage_c14n_sha256':{str(p):digest(r)for p,r in changed.items()},'preimages_sha256':sha((out/'preimages.tar.gz').read_bytes())})
print('candidate',len(changed),'XML',len(retired),'registryrecords',flush=True)
D=C/'torah_replay_fixture_v1';private=D/'sources/sources/marmorstein_yom_kippur_day/encoding_amendments/urns_and_sources_20261214'
for p in(out/'amendment').iterdir():shutil.copy2(p,private/p.name)
for p in(out/'project').rglob('*.xml'):shutil.copy2(p,D/'projects/project'/p.relative_to(out/'project'))
s=(C/'torah_factoring_20261215/verify_replay.py').read_text().replace('torah_execution_inputs_v1','completion_batch1_execution_inputs_v1').replace("C/'torah_replay_v1.json'","C/'completion_batch1_replay_v1.json'").replace('torah_factoring_20261215/candidate/project','audit_completion_20261215/batch_1/candidate/project');(B/'verify_replay.py').write_text(s)
