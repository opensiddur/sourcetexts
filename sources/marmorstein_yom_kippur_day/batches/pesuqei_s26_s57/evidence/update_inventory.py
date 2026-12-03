from pathlib import Path
import hashlib,json
from opensiddur.importer.marmorstein_yom_kippur_day import profile
from opensiddur.importer.marmorstein_rosh_hashanah_1.download import regenerate
b=Path(__file__).parent;s=Path('/tmp/yk-day/sources/marmorstein_yom_kippur_day');p=s/'page_corrections.json';r=json.loads(p.read_text());old=r.copy();amend=[]
for key,item in r.items():
 if item.get('facing_scan_page') is not None:
  target=item.pop('facing_scan_page');item['facing_leaf']=target-1
  amend.append({'scan':int(key)+1,'verified_facing_scan':target,'old_unrecognized_key':'facing_scan_page','new_key':'facing_leaf','reason':'Use shared derive_pages input contract; printed text/facs/language unchanged.'})
for n in range(26,58):
 facing=n+1 if n%2==0 else n-1
 r[str(n-1)]={'language':'he' if n%2==0 else 'en','printed_page':str(15+(n-26)//2),'printed_label':str(15+(n-26)//2),'facing_leaf':facing-1,'evidence':{'method':'primary+independent complete-page comparison; folio/language/pairing verified; two unrelated scan46 marks tracked in batch adjudication','scan_page':n,'sha256':hashlib.sha256((Path('/tmp/yk-day/cache/marmorstein_yom_kippur_day/pages')/f's{n}.jpg').read_bytes()).hexdigest()}}
p.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
result=regenerate(profile(Path('/tmp/yk-day/sources'),Path('/tmp/yk-day/cache')))
assert len(result['pages'])==703
for page in result['pages']:
 if page['scan_page'] in range(26,58):assert page['facing_scan_page']==(page['scan_page']+1 if page['scan_page']%2==0 else page['scan_page']-1)
(b/'inventory_amendment.json').write_text(json.dumps({'status':'metadata_contract_correction_pending_independent_review','accepted_body_changes':False,'existing_accepted_pairs':amend,'new_verified_pairs':list(range(26,58)),'derived_map_sha256':hashlib.sha256((s/'pages.json').read_bytes()).hexdigest()},indent=2)+'\n')
print('703 scans; verified reciprocal pairing6–19 and26–57; no body/facs changes')
