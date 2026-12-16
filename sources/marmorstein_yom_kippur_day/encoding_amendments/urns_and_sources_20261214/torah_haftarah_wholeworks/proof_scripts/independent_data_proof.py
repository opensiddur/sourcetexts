from pathlib import Path
from lxml import etree as E
import json,hashlib,tarfile,copy,sys
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');D=C/'torah_factoring_20261215/candidate';P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master/sources/marmorstein_yom_kippur_day/encoding_amendments/urns_and_sources_20261214');contract=json.loads((C/'torah_wholework_review_20261215/review.json').read_text());stage=json.loads((D/'report.json').read_text());T='http://www.tei-c.org/ns/1.0';J='http://jewishliturgy.org/ns/jlptei/2';ns={'t':T,'j':J};sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();c14=lambda e:E.tostring(e,method='c14n',exclusive=True);dh=lambda e:hashlib.sha256(E.tostring(e,method='c14n')).hexdigest();word=lambda e:' '.join(''.join(e.itertext()).split());proof=[]
def remove(e):
 tail=e.tail;par=e.getparent();prev=e.getprevious()
 if tail:
  if prev is None:par.text=(par.text or '')+tail
  else:prev.tail=(prev.tail or '')+tail
 par.remove(e)
for rec in contract['records']:
 path=rec['path'];orig=E.parse(str(P/path)).getroot();assert sha(P/path)==rec['sha256'];pure=E.parse(str(D/'project'/rec['proposed_provider_path'])).getroot();wrapper=E.parse(str(D/'project'/path)).getroot();oldinner=orig.find('.//t:body/t:div/t:div',ns);newinner=pure.find('.//t:body/t:div',ns);expected=copy.deepcopy(oldinner)
 for e in list(expected.iter('{'+T+'}milestone')):
  if e.get('unit')in ['stanza','prayer-part']and(not e.get('corresp')or e.get('corresp').startswith(rec['structural_root'])):remove(e)
  elif e.get('corresp')in contract['registry_quote_records']:e.attrib.pop('corresp')
 assert c14(expected)==c14(newinner),path+' body';assert word(oldinner)==word(newinner)
 oh=copy.deepcopy(orig.find('t:teiHeader',ns));ph=pure.find('t:teiHeader',ns);oi=oh.find('.//t:publicationStmt/t:idno',ns);pi=ph.find('.//t:publicationStmt/t:idno',ns);oi.text=pi.text;assert pi.text==rec['canonical_urn']+'@'+path.split('/')[0];assert c14(oh)==c14(ph),path+' header';assert c14(orig.find('t:teiHeader',ns))==c14(wrapper.find('t:teiHeader',ns));wb=wrapper.find('.//t:body',ns);assert not word(wb);calls=wb.findall('.//j:transclude',ns);assert len(calls)==1 and calls[0].get('target')==rec['canonical_urn']+'@'+path.split('/')[0]and calls[0].get('type')=='external';assert not wb.xpath('.//*[@corresp=$u]',namespaces=ns,u=rec['canonical_urn']);om=[dict(e.attrib)for e in oldinner.iter('{'+T+'}milestone')if e.get('unit')in ['stanza','prayer-part']];wm=[dict(e.attrib)for e in wb.iter('{'+T+'}milestone')];assert om==wm;assert wb.find('t:div',ns).get('corresp')==rec['structural_root'];assert not newinner.xpath('.//*[@corresp[starts-with(.,"urn:x-opensiddur:text:siddur:")]]',namespaces=ns)
 proof.append({'old_path':path,'provider_path':rec['proposed_provider_path'],'original_sha256':sha(P/path),'wrapper_sha256':sha(D/'project'/path),'provider_sha256':sha(D/'project'/rec['proposed_provider_path']),'provider_c14n':dh(pure),'wrapper_c14n':dh(wrapper),'exact_expected_body':True,'exact_header_except_canonical_publication':True,'wordless_wrapper_exact_local_alignment':True})
retired=set(contract['retirable_quote_registry_subtrees']);oldreg={r['urn']:r for r in map(json.loads,(R/'specs/urn_registry/siddur.jsonl').read_text().splitlines())};newreg={r['urn']:r for r in map(json.loads,(D/'registry/siddur.jsonl').read_text().splitlines())};assert set(oldreg)-set(newreg)==retired and not(set(newreg)-set(oldreg));regchanges={u:{'before':oldreg[u],'after':newreg[u]}for u in newreg if oldreg[u]!=newreg[u]};refs=[];definitions={};allfiles={str(p.relative_to(P)):p for p in P.glob('*/*.xml')};allfiles.update({str(p.relative_to(D/'project')):p for p in (D/'project').glob('*/*.xml')});canon={r['canonical_urn']for r in contract['records']}
for relative,f in allfiles.items():
 try:t=E.parse(str(f))
 except E.XMLSyntaxError:continue
 for e in t.iter():
  for k,v in e.attrib.items():
   for tok in v.split():
    base=tok.split('@')[0].split('#')[0]
    if base in retired:refs.append({'path':relative,'attribute':k,'value':v})
    if k=='corresp'and base in canon:definitions.setdefault((relative.split('/')[0],base),[]).append(relative)
assert not refs
for r in contract['records']:assert definitions[(r['path'].split('/')[0],r['canonical_urn'])]==[r['proposed_provider_path']]
oldtitle=json.loads((S/'divine_title_policy/cleanup.json').read_text());newtitle=json.loads((D/'amendment/divine_title_policy/cleanup.json').read_text());out={'status':'PENDING_TITLE_GUARD_REVIEW','scope':'Bounded actual data only, no replay/export acceptance; production unchanged','proof':proof,'candidate_union_xml_scanned':len(allfiles),'retired_reference_uses':refs,'retired_registry_count':len(retired),'registry_existing_record_changes':regchanges,'title_old_count':len(oldtitle['documents']),'title_new_count':len(newtitle['documents']),'title_old_wrappers':sum(r['removed_wrappers']for r in oldtitle['documents']),'title_new_wrappers':sum(r['removed_wrappers']for r in newtitle['documents']),'contract_sha256':sha(C/'torah_wholework_review_20261215/review.json'),'candidate_report_sha256':sha(D/'report.json'),'candidate_preimages_sha256':sha(D/'preimages.tar.gz')};(C/'torah_factoring_20261215/actual_data_review.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print('passed',len(proof),len(regchanges),'regchanges')
