from pathlib import Path
import tarfile,json,hashlib,copy
from lxml import etree
R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master');S=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master');B=Path('/tmp/yk-scripture-audit-20261215/staged');C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214/next_scripture_audit_20261215')
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest(); digest=lambda x:hashlib.sha256(etree.tostring(x,method='c14n')).hexdigest()
rep=json.loads((B/'report.json').read_text()); arc=tarfile.open(B/'preimages.tar.gz'); pre={m.name:arc.extractfile(m).read() for m in arc.getmembers()}; actual={n:({'R':R,'S':S,'P':P}[n[0]]/n[2:]) for n in pre}; checks={}
a=json.loads(pre['S/'+rep['source_recipe']['path']]);b=json.loads(actual['S/'+rep['source_recipe']['path']].read_text()); expected=copy.deepcopy(a);u=next(x for x in expected['units'] if x['stem']=='psalm_91_repeat'); seg=u['languages']['he'][0]
for k in ['source','corresp','reference_unit','chapter_corresp']:seg.pop(k)
seg['canonical']='urn:x-opensiddur:text:bible:psalms/91/16'; assert expected==b; checks['recipe_only_exact_five_field_ops']=True
x=etree.fromstring(pre['P/'+rep['project']['path']]);y=etree.parse(str(actual['P/'+rep['project']['path']])).getroot();ns={'t':'http://www.tei-c.org/ns/1.0','j':'http://jewishliturgy.org/ns/jlptei/2'}
assert digest(x)==rep['project']['before_c14n_sha256'] and digest(y)==rep['project']['after_c14n_sha256']; xp=x.find('.//t:body//t:p',ns);yp=y.find('.//t:body//t:p',ns); xx=copy.deepcopy(x); xx.find('.//t:body//t:p',ns).getparent().replace(xx.find('.//t:body//t:p',ns),copy.deepcopy(yp)); xx.find('.//t:body//t:pb',ns).set('ed',y.find('.//t:body//t:pb',ns).get('ed')); assert etree.tostring(xx,method='c14n')==etree.tostring(y,method='c14n')
assert len(yp)==1 and yp[0].tag=='{'+ns['j']+'}transclude' and yp[0].get('type')=='inline' and yp[0].get('target')=='urn:x-opensiddur:text:bible:psalms/91/16@prayerbook_for_the_day_of_atonement-heidenheim-1965-he';checks['project_delta']={'paragraph':'Replace literal quote wrapper and two redundant samepage internalPBs with single inline canonical call','outer_page_ed_before':x.find('.//t:body//t:pb',ns).get('ed'),'outer_page_ed_after':y.find('.//t:body//t:pb',ns).get('ed'),'all_other_markup_header_facs_n_identity_exact':True,'reason':'Existing shared canonical source_witness contextualizes retained page identity; source scan/n remain unchanged'}
n='S/sources/marmorstein_yom_kippur_day/encoding_amendments/urns_and_sources_20261214/managed_outputs.json';la=json.loads(pre[n]);lb=json.loads(actual[n].read_text());ex=copy.deepcopy(la); key=rep['project']['path'].removeprefix('project/');ex['accepted_c14n_sha256'][key].append(digest(y));assert ex==lb;checks['ledger_only_one_postimage_append']=True
n='R/specs/urn_registry/siddur.jsonl';ra={r['urn']:r for r in map(json.loads,pre[n].decode().splitlines())};rb={r['urn']:r for r in map(json.loads,actual[n].read_text().splitlines())}; removed=set(ra)-set(rb);assert removed=={r['urn'] for r in rep['retired_registry']}; assert not set(rb)-set(ra); changed={k:{'before':ra[k],'after':rb[k]} for k in rb if rb[k]!=ra[k]};assert set(changed)=={rep['structural_root_kept']};checks['registry_only_four_removed_and_root_metadata_changed']=changed
old=json.loads((C/'review.json').read_text());for_guard=[]
for p,h in old['evidence'].items():
 if p.endswith('/resolved.json') or p.endswith('/source_approval.json'):assert sha(p)==h;for_guard.append({'path':p,'sha256':h})
checks['historical_source_guards_unchanged']=for_guard
protected=[]
for d in old['documents']:
 if d['sha256'] and not d['path'].endswith('/psalm_91_repeat.xml'):assert sha(P/'project'/d['path'])==d['sha256'];protected.append(d['path'])
checks['other_audited_current_documents_byte_unchanged']=protected
# Full project corpus incoming exact retired identifiers, preserving suffix/project semantics.
refs=[]
for p in (P/'project').glob('*/*.xml'):
 t=etree.parse(str(p))
 for e in t.iter():
  for k,v in e.attrib.items():
   for tok in v.split():
    if tok.split('@')[0].split('#')[0] in removed:refs.append({'path':str(p),'attribute':k,'value':v})
assert not refs;checks['retired_ids_remaining_xml_attributes']=refs
pageproof=[]
for mode in ['print','electronic']:
 before=Path('/tmp/yk-scripture-audit-20261215/probe')/f'before_{mode}.xml';after=before.with_name(f'after_{mode}.xml');a=etree.parse(str(before));b=etree.parse(str(after));pbs=lambda t:[dict(e.attrib) for e in t.iter() if etree.QName(e).localname=='pb'];assert pbs(a)[:-3]==pbs(b)[:-1] and len(pbs(a))-len(pbs(b))==2; assert {(v['facs'],v['n']) for v in pbs(a)}=={(v['facs'],v['n']) for v in pbs(b)}; pageproof.append({'mode':mode,'before':sha(before),'after':sha(after),'before_pb_count':len(pbs(a)),'after_pb_count':len(pbs(b)),'delta':'Only two redundant samepage internal milestones removed; retained contextual page ed gains occurrence scope; distinct facs/n set exact'})
# Compare actual selfcontained HTML links/page-arrow carriers, independent of DOM structural identity.
hp=Path('/tmp/yk-scripture-audit-20261215/probe');ha=etree.HTML((hp/'before.html').read_bytes());hb=etree.HTML((hp/'after.html').read_bytes());links=lambda t:[(e.get('href'),' '.join(''.join(e.itertext()).split()),e.get('class')) for e in t.xpath('//a')];assert links(ha)==links(hb);checks['full_probe_html_all_links_text_classes_exact']=len(links(ha));checks['full_probe_pagebreak_provenance']=pageproof
out={'status':'APPROVED_BOUNDED_APPLIED_PSALM91_COMPONENT','scope':'Applied data/identity/provenance only; full replay pending parent; no complete-audit or final-volume acceptance','reviewer':'Independent Codex agent /root/f3_hebrew_html; runtime model/effort unavailable','checks':checks,'preimage_archive_sha256':sha(B/'preimages.tar.gz'),'staged_report_sha256':sha(B/'report.json'),'current_bindings':{str(p):sha(p) for p in actual.values()},'remaining_inventory':'Deferred150 pointing,19:15 Name/translation variants,17:6 EN variant and Vehu source-part factoring remain unchanged; previous inventory remains open.'}
Path('/tmp/psalm91_applied_review.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(sha('/tmp/psalm91_applied_review.json'))
