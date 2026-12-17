exec((__import__('pathlib').Path('/home/efeins/.cache/opensiddur/urn-review-20261214/torah_factoring_20261215/independent_data_proof.py')).read_text())
from opensiddur.importer.util.divine_names import unwrap_rejected_titles
from opensiddur.importer.scan.authoring import normalized_xml
od={r['path']:r for r in oldtitle['documents']};nd={r['path']:r for r in newtitle['documents']};moves={r['old']:r['new']for r in stage['title_moves']};assert set(od)-set(nd)==set(moves)and set(nd)-set(od)==set(moves.values());assert len(od)==len(nd)==161;assert sum(r['removed_wrappers']for r in nd.values())==277
for k in oldtitle:
 if k not in ['preimages_sha256','documents']:assert oldtitle[k]==newtitle[k]
for k in set(od)&set(nd):assert od[k]==nd[k]
oldarc=S/'divine_title_policy/cleanup_preimages.tar.gz';newarc=D/'amendment/divine_title_policy/cleanup_preimages.tar.gz';assert sha(oldarc)==oldtitle['preimages_sha256']and sha(newarc)==newtitle['preimages_sha256'];ta=tarfile.open(oldarc);tb=tarfile.open(newarc);oa={m.name:ta.extractfile(m).read()for m in ta.getmembers()};na={m.name:tb.extractfile(m).read()for m in tb.getmembers()};assert set(oa)==set(od)and set(na)==set(nd)
for k in set(oa)&set(na):assert oa[k]==na[k]
moveproof=[]
for old,new in moves.items():
 archived=E.fromstring(na[new]);assert dh(archived)==nd[new]['before_c14n_sha256'];prior=E.fromstring(oa[old]);rec=next(r for r in contract['records']if r['path']==old);expected=copy.deepcopy(prior.find('.//t:body/t:div/t:div',ns))
 for e in list(expected.iter('{'+T+'}milestone')):
  if e.get('unit')in ['stanza','prayer-part']and(not e.get('corresp')or e.get('corresp').startswith(rec['structural_root'])):remove(e)
  elif e.get('corresp')in contract['registry_quote_records']:e.attrib.pop('corresp')
 assert c14(expected)==c14(archived.find('.//t:body/t:div',ns));h=copy.deepcopy(prior.find('t:teiHeader',ns));h.find('.//t:publicationStmt/t:idno',ns).text=rec['canonical_urn']+'@'+old.split('/')[0];assert c14(h)==c14(archived.find('t:teiHeader',ns));assert word(prior.find('.//t:body',ns))==word(archived.find('.//t:body',ns))
 result=copy.deepcopy(archived);n=unwrap_rejected_titles(result,project=new.split('/')[0]);assert n==nd[new]['removed_wrappers']==1;assert dh(result)==nd[new]['after_c14n_sha256'];assert dh(result)==dh(E.parse(str(D/'project'/new)).getroot());assert dh(E.fromstring(normalized_xml(result).encode()))==dh(result);moveproof.append({'old':old,'new':new,'archive_before':dh(archived),'archive_after':dh(result),'wrappers':n,'exact_expected_migration':True})
# Complete ownership only30newpaths, oldacceptedimages retained, exact60candidateposthashes allowed.
oldman=json.loads((S/'managed_outputs.json').read_text());newman=json.loads((D/'amendment/managed_outputs.json').read_text());newpaths={r['proposed_provider_path']for r in contract['records']};assert set(newman['managed_xml'])-set(oldman['managed_xml'])==newpaths;assert not set(oldman['managed_xml'])-set(newman['managed_xml']);changes=[]
for path in set(oldman['accepted_c14n_sha256'])|set(newman['accepted_c14n_sha256']):
 a=oldman['accepted_c14n_sha256'].get(path,[]);b=newman['accepted_c14n_sha256'].get(path,[])
 if a!=b:
  assert b[:len(a)]==a; expected_added=([nd[path]['before_c14n_sha256']] if path in moves.values() else [])+[dh(E.parse(str(D/'project'/path)).getroot())]; assert b[len(a):]==expected_added; changes.append(path)
assert set(changes)==set(stage['postimage_c14n_sha256']);assert len(changes)==60
out.update({'status':'APPROVED_BOUNDED_ACTUAL_DATA','reviewer':'Independent Codex agent /root/f3_hebrew_html; runtime exact model/effort unavailable','title_guard_review':{'documents':161,'wrappers':277,'moved_entries':moveproof,'other159_archive_entries_and_bindings_byte_exact':True,'catalog_hashes_and_status_unchanged':True,'archive_sha256':sha(newarc)},'managed_outputs_review':{'new_paths':30,'changed_hash_ledgers':60,'all_prior_allowed_images_preserved':True,'two_migrated_title_provider_precleanup_images_explicitly_allowed':True},'all_candidate_hashes':{str(p.relative_to(D)):sha(p)for p in D.rglob('*')if p.is_file()},'limitations':['Independent data review only; no fullreplay, schema, code, PDF or HTML acceptance implied.','Pure providers retain source quotation/adaptation spans and original chapter/verse unit terminators, merely unmapping56unusedlocalcorrespondences; no newBiblewholeverse claims.','Servicewrapper row/stanza/part/rootIDs remainwordless; everycanonicalprovider soleownedinstance inactualcandidate+currentcorpus union.']});(C/'torah_factoring_20261215/actual_data_review.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print('FINAL',sha(C/'torah_factoring_20261215/actual_data_review.json'))
