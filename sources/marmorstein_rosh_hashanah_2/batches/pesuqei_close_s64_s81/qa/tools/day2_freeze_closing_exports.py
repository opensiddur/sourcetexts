from pathlib import Path
import json,hashlib,shutil
C=Path('/home/efeins/src/opensiddur-repos/output/marmorstein_rosh_hashanah_2/pesuqei_close_s64_s81/exports');B=Path('/home/efeins/.codex/worktrees/marmorstein-day-two-sources/master/sources/marmorstein_rosh_hashanah_2/batches/pesuqei_close_s64_s81')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
shutil.copyfile('/tmp/day2-closing-pdf-qa/pdf_qa.json',C/'pdf_qa.json');shutil.copyfile('/tmp/day2-closing-independent-html-capture.json',C/'independent_browser/report.json')
for name in json.loads((C/'render_manifest.json').read_text()):shutil.copyfile(Path('/tmp/day2-closing-pdf-qa')/(name+'-contact.jpg'),C/name/'contact.jpg')
q=json.loads((C/'pdf_qa.json').read_text());assert q['status']=='passed';frozen={'status':'frozen_for_independent_final_export_review','input_freeze':str(B/'qa/final_input_freeze.json'),'profiles':{},'reports':{},'html_screenshots':{}}
for name,row in json.loads((C/'render_manifest.json').read_text()).items():
 folder=C/name;files=[Path(row['pdf']),folder/'book.tex',folder/'contact.jpg',Path(row['print'])]+sorted(folder.glob('page-*.png'))
 if row.get('html'):files +=[Path(row['html']),Path(row['electronic'])]
 frozen['profiles'][name]={str(p):sha(p)for p in files}
for p in [C/'pdf_qa.json',C/'browser_qa.json',C/'independent_browser/report.json',C.parent/'matrix/report.json',C.parent/'compilation_qa.json',B/'qa/production_checks.json',B/'qa/final_input_freeze.json']:frozen['reports'][str(p)]=sha(p)
for p in (C/'independent_browser').glob('*.png'):frozen['html_screenshots'][str(p)]=sha(p)
for folder in ['documentary_hebrew','documentary_parallel','expanded']:
 for p in (C/folder).glob('browser-closing-*.png'):frozen['html_screenshots'][str(p)]=sha(p)
for p,h in json.loads((C/'html_frozen_before_browser.json').read_text()).items():assert sha(Path(p))==h
write(C/'frozen_exports.json',frozen);shutil.copyfile(C/'frozen_exports.json',B/'qa/frozen_exports.json')
manifest={'scope':'All-page contact overview plus full-resolution new-section/source-transition and apparatus samples','contacts':[],'full_resolution_pages':{},'total_pages':sum(v['pages']for v in q['profiles'].values()),'source_link_rectangles':sum(len(v['source_links'])for v in q['profiles'].values())}
for name,row in q['profiles'].items():
 folder=C/name;manifest['contacts'].append(str(folder/'contact.jpg'));n=row['pages'];selected={1,2,n-1,n}
 if name!='night_expanded':
  for link in row['source_links']:
   if any(link['uri'].endswith('/n'+str(leaf)+'.jpg')for leaf in [63,67,69,71,73,75,77,79,80]):selected.add(link['page']);selected.add(min(n,link['page']+1))
 else:selected.update([5,12,19])
 pages=[]
 for k in sorted(selected):
  matches=[p for p in folder.glob('page-*.png')if int(p.stem.rsplit('-',1)[-1])==k];assert len(matches)==1;pages.append(str(matches[0]))
 manifest['full_resolution_pages'][name]=pages
write(C/'pdf_review_images.json',manifest);print('FROZEN:',manifest['total_pages'],'PDFpages;',manifest['source_link_rectangles'],'source links;',len(frozen['html_screenshots']),'HTMLscreenshots')
