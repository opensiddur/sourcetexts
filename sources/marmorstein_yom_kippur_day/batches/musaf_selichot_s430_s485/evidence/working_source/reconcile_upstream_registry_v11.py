from pathlib import Path
import subprocess,json,re,hashlib,collections
B=Path(__file__).parent;reg=Path('specs/urn_registry');plan=json.load(open(B/'upstream_registry_reconciliation_plan_v11.json'));assert not plan['changed_existing'];upstream=plan['upstream_commit'];assert subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()==upstream
errors=[]
for line in(B/'projects_ci_job_v10.log').read_text().splitlines():
 if 'ERROR:'in line:errors.append(line)
missing=set()
for line in errors:
 m=re.search(r'(urn:x-opensiddur:[^\s,]+)',line)
 assert m,line;missing.add(m.group(1))
adds={d['urn']:(file,d)for file,d in plan['missing']};assert missing<=set(adds),(missing-set(adds));assert len(errors)==818
# This is an additive registry sync, not a change to the accepted book dependencies.
from lxml import etree
refs=set()
for p in(B/'presentation_candidate/project').glob('prayerbook_for_the_day_of_atonement-*/*.xml'):
 for n in etree.parse(str(p)).iter():
  for field in ['corresp','source','target','ref']:
   refs.update(x.split('@')[0]for x in n.get(field,'').split()if x.startswith('urn:x-opensiddur:'))
assert not set(adds)&refs,set(adds)&refs
changed=[]
for file in sorted({f for f,d in plan['missing']}):
 p=reg/file;before=p.read_bytes();lines=subprocess.check_output(['git','show',upstream+':'+str(p)],text=True).splitlines();new=[line for line in lines if json.loads(line)['urn']in adds];assert len(new)==sum(f==file for f,d in plan['missing']);p.write_bytes(before+(''.join(line+'\n'for line in new)).encode());changed.append({'file':str(p),'before_sha256':hashlib.sha256(before).hexdigest(),'after_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'added':len(new),'all_existing_bytes_unchanged':p.read_bytes().startswith(before)})
receipt={'status':'pass','upstream_commit':upstream,'registry_entries_copied_exactly_from_upstream':len(adds),'all_818_CI_error_URNs_covered':True,'CI_error_unique_URNs':len(missing),'changed_files':changed,'existing_records_changed':0,'new_entries_used_by_accepted_mahzor':0,'book_XML_and_exports_changed':False};(B/'upstream_registry_reconciliation_receipt_v11.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n');print(receipt)
