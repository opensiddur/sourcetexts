from pathlib import Path
from lxml import etree as E
import json,hashlib,copy,collections,tarfile
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');B=C/'audit_completion_20261215/batch_2';D=B/'candidate';P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master/sources/marmorstein_yom_kippur_day/encoding_amendments/urns_and_sources_20261214');srfile=C/'audit_completion_20261215/source/source44_semantic_review.json';arfile=C/'audit_completion_20261215/roles/action_placement_review.json';sr=json.loads(srfile.read_text());ar=json.loads(arfile.read_text());stage=json.loads((D/'report.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();c14=lambda e:E.tostring(e,method='c14n');dh=lambda e:hashlib.sha256(c14(e)).hexdigest();ns={'tei':'http://www.tei-c.org/ns/1.0'};g=collections.defaultdict(list);inputs={};trees={};expected={};sourceproof=[];roleproof=[]
for r in sr['allowed_operations']:g[r['path']].append(r)
for path,rows in g.items():
 orig=E.parse(str(P/path)).getroot();assert sha(P/path)==rows[0]['file_sha256'];ex=copy.deepcopy(orig)
 for r in rows:
  es=orig.xpath(r['xpath'],namespaces=ns);assert len(es)==1;e=es[0];assert dh(e)==r['node_c14n_sha256'];ee=ex.xpath(r['xpath'],namespaces=ns)[0]
  for op in r['allowed_operations']:assert ee.get(op['attribute'])==op['before'];del ee.attrib[op['attribute']]
  for owner in r['owner_guards']:
   nodes=orig.xpath(owner['xpath'],namespaces=ns);assert len(nodes)==1 and nodes[0].get('corresp')==owner['urn'];assert nodes[0].get('unit',E.QName(nodes[0]).localname)==owner['unit']
 actual=E.parse(str(D/'project'/path)).getroot();assert c14(ex)==c14(actual),path;inputs[path]=orig;expected[path]=ex;sourceproof.append({'path':path,'before_sha256':sha(P/path),'after_sha256':sha(D/'project'/path),'source_removed':len(rows),'type_removed':sum(any(o['attribute']=='type'for o in r['allowed_operations'])for r in rows),'exact_expected_full_XML':True})
rolesbyfile=collections.defaultdict(list)
for r in ar['exact_composite_operations']:rolesbyfile[r['path'].removeprefix('project/')].append(r)
for path,rows in rolesbyfile.items():
 orig=E.parse(str(P/path)).getroot();assert path not in expected;ex=copy.deepcopy(orig)
 for r in rows:
  e=ex.xpath(r['xpath'],namespaces=ns);assert len(e)==1;e=e[0];assert dh(e)==r['note_c14n_sha256'];op=r['operation'];assert e.get(op['attribute'])==op['before'];e.set(op['attribute'],op['after'])
 actual=E.parse(str(D/'project'/path)).getroot();assert c14(ex)==c14(actual),path;inputs[path]=orig;expected[path]=ex;oldroles=orig.xpath('//tei:note[starts-with(@corresp,"urn:x-opensiddur:instruction:role/")]',namespaces=ns);newroles=actual.xpath('//tei:note[starts-with(@corresp,"urn:x-opensiddur:instruction:role/")]',namespaces=ns);assert len(oldroles)==len(newroles);roleproof.append({'path':path,'before_sha256':sha(P/path),'after_sha256':sha(D/'project'/path),'retargets':len(rows),'all_text_choices_pages_controls_and_other_attrs_exact':True,'role_bearing_note_count_unchanged':len(oldroles)})
assert len(sourceproof)==28 and len(roleproof)==13 and len(expected)==41;actualpaths={str(p.relative_to(D/'project'))for p in(D/'project').glob('*/*.xml')};assert actualpaths==set(expected);assert all(dh(expected[p])==stage['postimage_c14n_sha256'][p]for p in expected)
# All450explicitlyheldsourcefields unchanged, including2partialENPsalm29nodes inonepartiallyamendedfile.
for r in sr['preserve_exclusions']:
 path=r['path'];a=E.parse(str(P/path)).getroot();b=expected.get(path,a);aa=a.xpath(r['xpath'],namespaces=ns)[0];bb=b.xpath(r['xpath'],namespaces=ns)[0];assert c14(aa)==c14(bb);assert bb.get('source')==r['source_before']and bb.get('type')==r['type_before']
# Owner guard manifest must exactly cover approved nodes and no implicitextra mutatingattrs.
sm=json.loads((D/'amendment/scripture_ownership.json').read_text());assert len(sm['documents'])==28;seen=set()
for rec in sm['documents']:
 path=rec['path'];root=inputs[path];els=list(root.iter());assert dh(root)==rec['before_c14n_sha256']and dh(expected[path])==rec['after_c14n_sha256'];approved={r['xpath']:r for r in g[path]}
 for bind in rec['bindings']:
  e=els[bind['element']];xp=e.getroottree().getpath(e);r=approved[xp];seen.add((path,xp));assert e.get('source')==bind['source']==r['source_before']and e.get('type')==bind['type_before']==r['type_before'];assert dh(e)==bind['node_c14n_sha256'];guards={o['urn']:o for o in r['owner_guards']}
  for guard in bind['owners']:
   o=els[guard['element']];assert o.get('corresp')==guard['corresp']and o.get('unit',E.QName(o).localname)==guard['unit'];assert guard['corresp']in guards;assert guard['scope_text_sha256']==guards[guard['corresp']]['scope_text_sha256']
assert seen=={(r['path'],r['xpath'])for r in sr['allowed_operations']}
# Captionguard iscoalesced32ops withold8 preserved; inversefullcandidate yieldsoriginalearliestpreimage.
oldcap=json.loads((S/'speaker_captions.json').read_text());newcap=json.loads((D/'amendment/speaker_captions.json').read_text());od={r['path']:r for r in oldcap['documents']};nd={r['path']:r for r in newcap['documents']};assert newcap['status']==oldcap['status'];assert newcap['authority']==oldcap['authority'];assert sum(len(r['bindings'])for r in nd.values())==32;newcount=0
for path,rec in nd.items():
 if path in od:
  assert rec['before_c14n_sha256']==od[path]['before_c14n_sha256'];assert rec['bindings'][:len(od[path]['bindings'])]==od[path]['bindings']
 baseline=E.parse(str(P/path)).getroot();after=expected.get(path,baseline);assert dh(after)==rec['after_c14n_sha256'];restored=copy.deepcopy(after);els=list(restored.iter())
 for bind in reversed(rec['bindings']):
  e=els[bind['element']];assert e.get(bind['attribute'])==bind['after'];e.set(bind['attribute'],bind['before'])
 assert dh(restored)==rec['before_c14n_sha256'];fresh=rec['bindings'][len(od[path]['bindings']):]if path in od else rec['bindings'];newcount+=len(fresh)
 for bind in fresh:
  e=list(baseline.iter())[bind['element']];matches=[r for r in rolesbyfile[path]if r['xpath']==e.getroottree().getpath(e)];assert len(matches)==1;assert bind['before']==matches[0]['operation']['before']and bind['after']==matches[0]['operation']['after']and bind['attribute']=='corresp'
assert newcount==24
# Registrycomparison usesauthenticatedpreimage: currentRalreadyhasthese exact3stagedentries.
archive=tarfile.open(D/'preimages.tar.gz');oldreg={r['urn']:r for r in map(json.loads,archive.extractfile('registry/instruction.jsonl').read().decode().splitlines())};newreg={r['urn']:r for r in map(json.loads,(D/'registry/instruction.jsonl').read_text().splitlines())};added=set(newreg)-set(oldreg);assert added=={r['urn']for r in ar['new_registry_entries_proposal']};assert not set(oldreg)-set(newreg);assert all(oldreg[u]==newreg[u]for u in oldreg);assert all(newreg[r['urn']]==r for r in ar['new_registry_entries_proposal']);assert(R/'specs/urn_registry/instruction.jsonl').read_bytes()==(D/'registry/instruction.jsonl').read_bytes()
# Exactly41postimages appendedtoacceptedmanagedledger, no newownedfiles oroldimage loss.
a=json.loads((S/'managed_outputs.json').read_text());b=json.loads((D/'amendment/managed_outputs.json').read_text());assert a['managed_xml']==b['managed_xml'];ledger=[]
for path in set(a['accepted_c14n_sha256'])|set(b['accepted_c14n_sha256']):
 x=a['accepted_c14n_sha256'].get(path,[]);y=b['accepted_c14n_sha256'].get(path,[])
 if x!=y:assert y==x+[dh(expected[path])];ledger.append(path)
assert set(ledger)==set(expected);pre=[]
for m in archive.getmembers():
 if m.name.startswith('project/'):p=P/m.name.removeprefix('project/')
 elif m.name.startswith('amendment/'):p=S/m.name.removeprefix('amendment/')
 elif m.name=='registry/instruction.jsonl':continue
 else:raise AssertionError(m.name)
 assert p.read_bytes()==archive.extractfile(m).read();pre.append({'member':m.name,'current_sha256':sha(p)})
tf=S/'divine_title_policy/cleanup.json';titles=json.loads(tf.read_text());intersect=sorted(set(expected)&{r['path']for r in titles['documents']});assert len(intersect)==2;assert not(D/'amendment/divine_title_policy').exists()
report={'status':'APPROVED_BOUNDED_ACTUAL_BATCH2_DATA','reviewer':'Independent Codex agent /root/f3_hebrew_html; runtime exactmodel/effort unavailable','scope':'41privatecandidateXML only; no productionedits/fullreplay/code/PDFHTMLapproval','counts':{'source_removals':676,'own_quotation_types_removed':334,'source_files':28,'composite_role_retargets':24,'caption_files':13,'project_files':41,'new_semantic_instruction_ids':3,'held_source_attrs_preserved':450,'old_caption_ops_preserved':8,'caption_manifest_total_ops':32},'source_proof':sourceproof,'caption_proof':roleproof,'source_manifest_matches_exact_approved_nodes_and_owner_scopes':True,'caption_chain':{'old8bindings_and_earliestbeforehashes_exact':True,'all32inverse_to_original_before_C14N':True,'new24bindings_exactsemanticselections':True,'note_role_URIs_never_removed':True},'registry':{'added':sorted(added),'all_old_rows_exact':True,'currentRalready_matches_candidate':True,'comparison_authority':'Authenticatedpreimages.tar.gz originalregistry plusindependentlyapproved3newsemanticrecords'},'title_guard':{'intersections':intersect,'manifest_unchanged_sha256':sha(tf),'archive_unchanged_sha256':sha(S/'divine_title_policy/cleanup_preimages.tar.gz'),'reason_no_archive_rebind_needed':'Sharedmanagedstage omitsownedgeneratedXMLbeforetitlesrestoration, regeneratesrawtitleinputs, appliesexistingtitlecleanup first,thennewScripturecleanup. LedgerretainsoldTitlepostimagesandnewmetadatapostimages. Do notrunstandaloneTitle-restorationagainstnewmetadataimage; verifyfreshfullreplaychain.'},'managed_ownership':{'paths_unchanged':True,'postimage_append_paths':ledger,'all_old_allowed_images_retained':True},'all_current_preimages_match_except_already_staged_registry':pre,'all_names_words_choices_notes_scopes_conditions_pages_and_genuine_quotes_preserved':True,'bindings':{str(p):sha(p)for p in [srfile,arfile,D/'report.json',D/'preimages.tar.gz',Path(__file__),R/'opensiddur/importer/marmorstein_yom_kippur_day/build.py',R/'opensiddur/importer/scan/roundtrip.py']},'all_candidate_artifact_hashes':{str(p.relative_to(D)):sha(p)for p in D.rglob('*')if p.is_file()},'remaining_gates':['Independentreviewofsharedcode andcompletefreshwriterdouble-replay includingtwoTitleintersections','Actualcanonical/range/incomingreferenceandschemafullchecks','IndependentfinalPDF/HTML captions/sourcequotationstyle/layoutreview']};(B/'actual_data_review.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(sha(B/'actual_data_review.json'))
