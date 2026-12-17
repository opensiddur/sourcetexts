from pathlib import Path
from collections import defaultdict
from copy import deepcopy
import json,hashlib,tarfile,io
from lxml import etree as E
from opensiddur.importer.scan.amendments import amend_scripture_ownership,amend_caption_attributes
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');B=C/'audit_completion_20261215/batch_2';P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master/sources/marmorstein_yom_kippur_day');A=S/'encoding_amendments/urns_and_sources_20261214';R=Path.cwd();out=B/'candidate';out.mkdir(exist_ok=True);N={'tei':'http://www.tei-c.org/ns/1.0','j':'http://jewishliturgy.org/ns/jlptei/2'};sha=lambda b:hashlib.sha256(b).hexdigest();digest=lambda r:sha(E.tostring(r,method='c14n'));preimages={};changed={}
def save(path,raw):p=out/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
def js(path,x):save(path,(json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode())
# Existing reusable speaker amendment is extended from authenticated preimages.
old=json.loads((A/'speaker_captions.json').read_text());speakers=deepcopy(old);record_by={r['path']:r for r in speakers['documents']};originals={}
with tarfile.open(A/'audit_completion/batch_1/preimages.tar.gz','r:gz')as t:
 for r in old['documents']:
  name='project/'+r['path'];raw=t.extractfile(name).read();root=E.fromstring(raw);assert digest(root)==r['before_c14n_sha256'];originals[r['path']]=root
review=json.loads((C/'audit_completion_20261215/roles/action_placement_review.json').read_text());ops=review['exact_composite_operations'];assert len(ops)==24
for row in ops:
 path=row['path'].removeprefix('project/');raw=(P/path).read_bytes();current=E.fromstring(raw);found=current.xpath(row['xpath'],namespaces=N);assert len(found)==1;node=found[0];assert node.get('corresp')==row['operation']['before'];assert digest(node)==row['note_c14n_sha256'];preimages['project/'+path]=raw
 if path not in originals:originals[path]=E.fromstring(raw)
 root=originals[path];nodes=list(root.iter());source_node=root.xpath(row['xpath'],namespaces=N)[0];assert digest(source_node)==row['note_c14n_sha256']
 if path not in record_by:
  record={'path':path,'before_c14n_sha256':digest(root),'bindings':[]};speakers['documents'].append(record);record_by[path]=record
 record_by[path]['bindings'].append({'element':nodes.index(source_node),**row['operation']})
for record in speakers['documents']:
 path=record['path'];probe=deepcopy(originals[path]);nodes=list(probe.iter());seen=set()
 for binding in record['bindings']:
  key=(binding['element'],binding['attribute']);assert key not in seen;seen.add(key);node=nodes[binding['element']];assert node.get(binding['attribute'])==binding['before'];node.set(binding['attribute'],binding['after'])
 record['after_c14n_sha256']=digest(probe)
# Verify complete caption transaction (old8 +new24) before retaining only changed outputs.
caption_docs=[(p,deepcopy(r))for p,r in originals.items()];assert amend_caption_attributes(caption_docs,speakers['documents'])==32
for path,root in caption_docs:
 if E.tostring(root,method='c14n')!=E.tostring(E.parse(str(P/path)),method='c14n'):changed[Path(path)]=root
# Independently reviewed own-Scripture associations already have canonical owners.
review=json.loads((C/'audit_completion_20261215/source/source44_semantic_review.json').read_text());by=defaultdict(list)
for row in review['allowed_operations']:by[row['path']].append(row)
documents=[];records=[]
for path,rows in sorted(by.items()):
 raw=(P/path).read_bytes();assert all(sha(raw)==r['file_sha256']for r in rows);preimages['project/'+path]=raw;root=E.fromstring(raw);nodes=list(root.iter());record={'path':path,'before_c14n_sha256':digest(root),'bindings':[]};post=deepcopy(root)
 for row in rows:
  node=root.xpath(row['xpath'],namespaces=N)[0];assert digest(node)==row['node_c14n_sha256'];owners=[]
  for g in row['owner_guards']:
   owner=root.xpath(g['xpath'],namespaces=N)[0];owners.append({'element':nodes.index(owner),'corresp':g['urn'],'unit':g['unit'],'scope_text_sha256':g['scope_text_sha256']})
  record['bindings'].append({'element':nodes.index(node),'source':row['source_before'],'type_before':row['type_before'],'node_c14n_sha256':row['node_c14n_sha256'],'owners':owners})
  q=post.xpath(row['xpath'],namespaces=N)[0]
  for op in row['allowed_operations']:assert q.get(op['attribute'])==op['before'];del q.attrib[op['attribute']]
 record['after_c14n_sha256']=digest(post);documents.append((path,root));records.append(record)
assert amend_scripture_ownership(documents,records)==676
for path,root in documents:assert Path(path)not in changed;changed[Path(path)]=root
scripture={'status':'reviewed_scripture_ownership','authority':'Explicitindependentfull-sourceandcanonicalownerreviewauthorizesonly676ownsourceand334ownquotation-typeattributes.450unmapped/partialcasesretained;genuineprayer/poemquotationsprotected.','documents':records};js(Path('amendment/scripture_ownership.json'),scripture);js(Path('amendment/speaker_captions.json'),speakers)
ledger=json.loads((A/'managed_outputs.json').read_text())
for path,root in changed.items():
 save(Path('project')/path,E.tostring(root,encoding='utf-8')+b'\n');key=str(path);assert key in ledger['managed_xml'];values=ledger['accepted_c14n_sha256'][key];assert digest(E.parse(str(P/path)).getroot())in values
 if digest(root)not in values:values.append(digest(root))
js(Path('amendment/managed_outputs.json'),ledger)
for name in ['speaker_captions.json','managed_outputs.json']:preimages['amendment/'+name]=(A/name).read_bytes()
# Registry additions stay separate from all existing records.
old_registry=Path(R/'specs/urn_registry/instruction.jsonl');preimages['registry/instruction.jsonl']=__import__('subprocess').check_output(['git','show','HEAD:specs/urn_registry/instruction.jsonl'],cwd=R);save(Path('registry/instruction.jsonl'),old_registry.read_bytes())
with tarfile.open(out/'preimages.tar.gz','w:gz')as t:
 for name,raw in sorted(preimages.items()):i=tarfile.TarInfo(name);i.size=len(raw);i.mtime=0;t.addfile(i,io.BytesIO(raw))
js(Path('report.json'),{'status':'CANDIDATE_NOT_ACCEPTED','scripture_source_attributes_removed':676,'own_quotation_types_removed':334,'scripture_files':len(records),'speaker_retargets':24,'speaker_files_changed':len(changed)-len(records),'new_instruction_identities':3,'project_files_changed':len(changed),'postimage_c14n_sha256':{str(p):digest(r)for p,r in changed.items()},'preimages_sha256':sha((out/'preimages.tar.gz').read_bytes())});print('candidate',len(changed),'XML;676source334types24composites')
