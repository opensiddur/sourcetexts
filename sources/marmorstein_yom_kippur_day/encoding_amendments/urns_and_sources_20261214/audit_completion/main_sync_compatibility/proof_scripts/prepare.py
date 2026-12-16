from pathlib import Path
from copy import deepcopy
import json,hashlib,subprocess,tarfile,io,re
from lxml import etree as E
from opensiddur.importer.scan.amendments import remap_text_references,amend_structural_references
R=Path.cwd();C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');B=C/'audit_completion_20261215/main_sync_compatibility';P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master/sources/marmorstein_yom_kippur_day');A=S/'encoding_amendments/urns_and_sources_20261214';O=B/'candidate';O.mkdir(exist_ok=True);sha=lambda raw:hashlib.sha256(raw).hexdigest();digest=lambda r:sha(E.tostring(r,method='c14n'));old='urn:x-opensiddur:text:siddur:yom_kippur/daytime/maariv';new=old.replace('/maariv','/arvit');mapping={old:new};selected={};preimages={};records=[];legacy=[]
def save(path,raw):p=O/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
def js(path,value):save(Path(path),(json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode())
for p in sorted((P/'prayerbook_for_the_day_of_atonement-heidenheim-1965-he').glob('*.xml')):
 raw=p.read_bytes();root=E.fromstring(raw);after=deepcopy(root);n=remap_text_references(after,mapping,namespaces=('siddur',),mirror_conditions=False)
 if not n:continue
 path=str(p.relative_to(P));record={'path':path,'before_c14n_sha256':digest(root),'after_c14n_sha256':digest(after),'mappings':mapping,'changed_fields':n};assert amend_structural_references([(path,deepcopy(root))],[record])==n;records.append(record);selected[path]=after;preimages['project/'+path]=raw
assert len(records)==80 and sum(r['changed_fields']for r in records)==584
js('amendment/structural_references.json',{'status':'reviewed_structural_references','authority':'Current SIDDUR_URN_SCHEME closed service list; independently reviewed exact structural spelling migration after authenticated historical stages. No condition-name inference or literal changes.','documents':records})
# Preserve the three previously accepted verse identities. Ein's unrelated Psalm child is deliberately excluded.
roots=['el_erekh_appayim_attah','haadderet_vehaemunah_lechay','misod_chakhamim'];genre={'urn:x-opensiddur:text:prayer:'+r:'urn:x-opensiddur:text:poem:'+r for r in roots}
for project in sorted(P.iterdir()):
 if not project.is_dir():continue
 for p in sorted(project.glob('*.xml')):
  raw=p.read_bytes()
  if not any(k.encode()in raw for k in genre):continue
  root=E.fromstring(raw);after=deepcopy(root);n=remap_text_references(after,genre)
  if not n:continue
  path=str(p.relative_to(P));assert path not in selected;assert ''.join(root.find('.//{http://www.tei-c.org/ns/1.0}body').itertext())==''.join(after.find('.//{http://www.tei-c.org/ns/1.0}body').itertext());selected[path]=after;preimages['project/'+path]=raw;legacy.append({'path':path,'before_c14n_sha256':digest(root),'after_c14n_sha256':digest(after),'changed_fields':n})
for path,root in selected.items():save(Path('project')/path,E.tostring(root,encoding='utf-8')+b'\n')
ledger=json.loads((A/'managed_outputs.json').read_text())
for row in records:
 path=row['path'];assert path in ledger['managed_xml'];assert row['before_c14n_sha256']in ledger['accepted_c14n_sha256'][path]
 if row['after_c14n_sha256']not in ledger['accepted_c14n_sha256'][path]:ledger['accepted_c14n_sha256'][path].append(row['after_c14n_sha256'])
js('amendment/managed_outputs.json',ledger);preimages['amendment/managed_outputs.json']=(A/'managed_outputs.json').read_bytes()
registry=R/'specs/urn_registry';allrecords={}
for p in registry.glob('*.jsonl'):
 rows=[json.loads(l)for l in p.read_text().splitlines()if l.strip()];allrecords[p.stem]={r['urn']:r for r in rows};preimages['registry/'+p.name]=p.read_bytes()
siddur=allrecords['siddur'];renamed=0
for key in list(siddur):
 if key!=old and not key.startswith(old+'/'):continue
 row=siddur.pop(key);assert row['status']=='context';dest=new+key[len(old):];assert dest not in siddur
 for field in ['urn','parent','canonical']:
  value=row.get(field)
  if isinstance(value,str)and(value==old or value.startswith(old+'/')):row[field]=new+value[len(old):]
 siddur[dest]=row;renamed+=1
assert renamed==654
log=(C/'audit_completion_20261215/main_sync/registry_cli.log').read_text();missing=set(re.findall(r'emits (urn:[^, ]+), which is not registered',log));assert len(missing)==26
prior={r['urn']:r for l in subprocess.check_output(['git','show','c12019a:specs/urn_registry/siddur.jsonl']).decode().splitlines()if l.strip()for r in [json.loads(l)]};restored=[]
for key in sorted(missing):
 assert key not in siddur;before=prior[key];assert before['status']=='canonical';after=deepcopy(before);after['status']='context';after['note']=(after.get('note','')+' Retained existing service place used by this edition; not a canonical text identity. Words still assigned here remain in the explicit canonical-ownership audit.').strip();siddur[key]=after;restored.append({'before':before,'after':after})
def mapped(value):
 if not isinstance(value,str):return value
 proxy=E.Element('reference',ref=value);remap_text_references(proxy,genre);return proxy.get('ref')
retired=[]
for key,row in list(allrecords['prayer'].items()):
 newkey=mapped(key)
 if newkey==key:continue
 del allrecords['prayer'][key];retired.append(row)
 updated={k:mapped(v)if k in ['urn','parent','canonical']else v for k,v in row.items()}
 if newkey not in allrecords['poem']:allrecords['poem'][newkey]=updated
for stem,rows in allrecords.items():
 if stem in ['prayer','poem']:continue
 updated={}
 for key,row in rows.items():
  row={k:mapped(v)if k in ['urn','parent','canonical']else v for k,v in row.items()};assert row['urn']not in updated;updated[row['urn']]=row
 allrecords[stem]=updated
for stem,rows in allrecords.items():
 raw=''.join(json.dumps(r,ensure_ascii=False)+'\n'for _,r in sorted(rows.items())).encode()
 previous={r['urn']:r for line in preimages['registry/'+stem+'.jsonl'].decode().splitlines()if line.strip()for r in [json.loads(line)]}
 if rows!=previous:save(Path('registry')/(stem+'.jsonl'),raw)
 else:(O/'registry'/(stem+'.jsonl')).unlink(missing_ok=True)
with tarfile.open(O/'preimages.tar.gz','w:gz')as t:
 for name,raw in sorted(preimages.items()):i=tarfile.TarInfo(name);i.size=len(raw);i.mtime=0;t.addfile(i,io.BytesIO(raw))
js('report.json',{'status':'CANDIDATE_NOT_ACCEPTED','structural_files':len(records),'structural_fields':sum(r['changed_fields']for r in records),'registry_contexts_renamed':renamed,'retained_place_status_corrections':restored,'legacy_genre_files':legacy,'legacy_genre_roots':genre,'legacy_records_retired':retired,'all_project_postimages':{path:digest(root)for path,root in selected.items()},'scope_limits':['Does not resolve the separate incoming Ein Keloheinu/Psalm27 child ownership issue.','Other same-composition overlaps and SID word ownership remain in the broader audit.','Frozen source recipes and approvals are unchanged.']});print('Prepared',len(records),'structural files,',len(legacy),'legacy genre files, 654 registry spellings and26 context corrections')
