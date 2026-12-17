from pathlib import Path
from copy import deepcopy
import json,hashlib,tarfile,io
from lxml import etree as E
from opensiddur.importer.heidenheim_1965.factoring import factor_whole_work
from opensiddur.importer.scan.authoring import normalized_xml
from opensiddur.importer.util.divine_names import unwrap_rejected_titles
B=Path('/home/efeins/.cache/opensiddur/urn-review-20261214/torah_factoring_20261215');C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master');P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');A=S/'sources/marmorstein_yom_kippur_day/encoding_amendments/urns_and_sources_20261214';review=json.loads((C/'torah_wholework_review_20261215/review.json').read_text());out=B/'candidate';out.mkdir(exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(r):return sha(E.tostring(r,method='c14n'))
def normalized(r):return E.fromstring(normalized_xml(r).encode())
def save(path,raw):q=out/path;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw)
def js(path,x):save(path,(json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode())
titles=json.loads((A/'divine_title_policy/cleanup.json').read_text());title_entries={r['path']:r for r in titles['documents']}
with tarfile.open(A/'divine_title_policy/cleanup_preimages.tar.gz','r:gz') as t:images={m.name:t.extractfile(m).read()for m in t.getmembers()}
# Enumerate all project roots explicitly, including linked dependencies.
docs={p.relative_to(P):E.parse(str(p)).getroot()for project in P.iterdir()if project.is_dir()for p in project.rglob('*.xml')};assert len(docs)==24286
records=review['records'];before={};groups={}
for r in records:
 path=Path(r['path']);raw=(P/path).read_bytes();assert sha(raw)==r['sha256'];before[str(path)]=raw
 if str(path)in title_entries:docs[path]=E.fromstring(images[str(path)])
 groups.setdefault(r['canonical_urn'],[]).append(r)
factors=json.loads((A/'canonical_factors.json').read_text());ledger=json.loads((A/'managed_outputs.json').read_text());transactions=[];receipts=[];title_moves=[];changed={}
for work,rows in sorted(groups.items()):
 tx={'contract':'whole-work','work':work,'providers':{},'callers':{}}
 for r in rows:
  lang=docs[Path(r['path'])].get('{http://www.w3.org/XML/1998/namespace}lang');tx['providers'][lang]={'path':r['proposed_provider_path'],'must_be_absent':True};tx['callers'][lang]={'path':r['path'],'before_c14n_sha256':digest(docs[Path(r['path'])]),'structural_root':r['structural_root'],'source_group':r['structural_root']+'/stanza_1','source_part':r['full_scope_part'],'quote_corresp':[q['context_urn']for q in r['quote_contexts']]}
 outputs,receipt=factor_whole_work(docs.items(),tx);receipts.append(receipt);transactions.append(tx)
 for path,root in outputs:
  root=normalized(root);docs[path]=root;changed[path]=root;factors['after_c14n_sha256'][str(path)]=digest(root)
 for r in rows:
  old,new=r['path'],r['proposed_provider_path']
  if old in title_entries:
   entry=title_entries[old];pre=docs[Path(new)];post=deepcopy(pre);count=unwrap_rejected_titles(post,project=Path(new).parent.name);assert count==entry['removed_wrappers'];post=normalized(post)
   entry.update(path=new,before_c14n_sha256=digest(pre),after_c14n_sha256=digest(post));del images[old];images[new]=E.tostring(pre,encoding='utf-8')+b'\n';changed[Path(new)]=post;title_moves.append({'old':old,'new':new,'wrappers':count})
for path,root in changed.items():
 key=str(path);save(Path('project')/path,E.tostring(root,encoding='utf-8')+b'\n');accepted=ledger['accepted_c14n_sha256'].setdefault(key,[])
 for h in [factors['after_c14n_sha256'][key],digest(root)]:
  if h not in accepted:accepted.append(h)
 if key not in ledger['managed_xml']:ledger['managed_xml'].append(key)
ledger['managed_xml'].sort();factors['transactions'].extend(transactions)
archive=io.BytesIO()
with tarfile.open(fileobj=archive,mode='w:gz')as t:
 for name,raw in sorted(images.items()):i=tarfile.TarInfo(name);i.size=len(raw);i.mtime=0;t.addfile(i,io.BytesIO(raw))
titles['preimages_sha256']=sha(archive.getvalue());save(Path('amendment/divine_title_policy/cleanup_preimages.tar.gz'),archive.getvalue());js(Path('amendment/divine_title_policy/cleanup.json'),titles);js(Path('amendment/canonical_factors.json'),factors);js(Path('amendment/managed_outputs.json'),ledger)
retired=set(review['retirable_quote_registry_subtrees']);lines=[];removed=[]
R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master')
for line in(R/'specs/urn_registry/siddur.jsonl').read_text().splitlines(keepends=True):
 row=json.loads(line)
 if row['urn']in retired:removed.append(row)
 else:lines.append(line)
assert len(removed)==98;save(Path('registry/siddur.jsonl'),''.join(lines).encode());js(Path('report.json'),{'status':'CANDIDATE_NOT_ACCEPTED','work_count':len(groups),'changed_files':len(changed),'new_files':len(changed)-len(before),'title_moves':title_moves,'retired_registry_records':removed,'receipts':receipts,'preimage_sha256':{p:sha(b)for p,b in before.items()},'postimage_c14n_sha256':{str(p):digest(r)for p,r in changed.items()}})
with tarfile.open(out/'preimages.tar.gz','w:gz')as t:
 for name,raw in sorted({**{'project/'+p:b for p,b in before.items()},**{'amendment/'+p:(A/p).read_bytes()for p in ['canonical_factors.json','managed_outputs.json','divine_title_policy/cleanup.json','divine_title_policy/cleanup_preimages.tar.gz']},'registry/siddur.jsonl':(R/'specs/urn_registry/siddur.jsonl').read_bytes()}.items()):i=tarfile.TarInfo(name);i.size=len(raw);i.mtime=0;t.addfile(i,io.BytesIO(raw))
print('candidate',len(groups),'works',len(changed),'files','title moves',title_moves)
