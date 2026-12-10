"""Audit raw XML identity uniqueness and D→E page-only changes, no resolver filtering."""
from pathlib import Path
from lxml import etree as E
from collections import defaultdict
import json,hashlib
Q=Path(__file__).parent;B=Q.parent;D=B.with_name('review_candidate_D');T='{http://www.tei-c.org/ns/1.0}';J='{http://jewishliturgy.org/ns/jlptei/2}';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();em={x['path']:x['sha256'] for x in json.loads((B/'frozen_xml_manifest.json').read_text())['files']};dm={x['path']:x['sha256'] for x in json.loads((D/'frozen_xml_manifest.json').read_text())['files']};identities=defaultdict(list);errors=[];changed=[]
for rel,digest in em.items():
 p=B/'staged/project'/rel
 if sha(p)!=digest:errors.append({'kind':'frozen_hash_mismatch','file':rel})
 t=E.parse(str(p));project=rel.split('/')[0]
 for n in t.xpath('//*[@corresp]'):
  for u in n.get('corresp').split():
   if u.startswith('urn:x-opensiddur:text:'):identities[(project,u)].append({'file':rel.split('/',1)[1],'line':n.sourceline,'tag':n.tag.split('}')[-1],'unit':n.get('unit')})
 if dm.get(rel)!=digest:
  changed.append(rel);old=E.parse(str(D/'staged/project'/rel));new=E.parse(str(p))
  # Remove only source-page marker nodes, preserving tails; compare actual tree structure and text.
  for doc in [old,new]:
   for n in list(doc.iter(T+'pb')):
    par=n.getparent();prev=n.getprevious();tail=n.tail or '';par.remove(n)
    if prev is None:par.text=(par.text or '')+tail
    else:prev.tail=(prev.tail or '')+tail
  if E.tostring(old,method='c14n')!=E.tostring(new,method='c14n'):errors.append({'kind':'non_page_D_to_E_change','file':rel})
duplicates=[{'project':project,'identity':u,'providers':v} for (project,u),v in identities.items() if len(v)>1]
for d in duplicates:errors.append({'kind':'duplicate_raw_text_identity',**d})
if set(dm)!=set(em):errors.append({'kind':'frozen_file_set_changed','added':sorted(set(em)-set(dm)),'removed':sorted(set(dm)-set(em))})
# Public settings semantics remain the same as D's execution code; record actual code hashes.
PROC=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');settings={str(PROC/f):sha(PROC/f) for f in ['opensiddur/exporter/settings.py','opensiddur/exporter/derived_settings.py','opensiddur/exporter/linear.py','opensiddur/exporter/refdb.py','opensiddur/exporter/external_compiler.py']}
report={'status':'pass_raw_identity_and_page_only_change_QA' if not errors else 'changes_required','script_sha256':sha(Path(__file__)),'frozen_manifest_sha256':sha(B/'frozen_xml_manifest.json'),'D_manifest_sha256':sha(D/'frozen_xml_manifest.json'),'files':len(em),'distinct_raw_text_identities':len(identities),'duplicate_raw_text_identities':duplicates,'D_to_E_changed_files':changed,'D_to_E_other_tree_or_text_changes':[] if not [x for x in errors if x['kind']=='non_page_D_to_E_change'] else [x for x in errors if x['kind']=='non_page_D_to_E_change'],'public_settings_execution_hashes':settings,'errors':errors,'limits':'No resolver de-duplication used. Every corresp token in each frozen edition is counted from raw XML. D→E comparison removes only pb elements and preserves their tails.'};(Q/'raw_identity_provenance_qa_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':report['status'],'raw_identities':len(identities),'duplicates':len(duplicates),'changed':len(changed),'errors':errors},ensure_ascii=False))
