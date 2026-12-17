from pathlib import Path
import json,hashlib,re,subprocess
from pypdf import PdfReader
r=Path('/tmp/yk-day/nishmat_s58_s101');review=r/'review';report={}
for profile in ('documentary_hebrew','documentary_parallel'):
 p=r/'exports'/profile/'book.pdf';rd=PdfReader(p,strict=True);events=[];bad=[];invalid=[];destinations=[]
 for i,page in enumerate(rd.pages,1):
  width,height=float(page.mediabox.width),float(page.mediabox.height)
  for ref in page.get('/Annots',[]):
   link=ref.get_object();action=link.get('/A') or {};url=str(action.get('/URI',''));match=re.search(r'/mahzor-lyom-kipur-jenny-marmorstein-1965/page/n(\d+)',url)
   if url and not re.match(r'^(https?://|mailto:|urn:)',url):invalid.append([i,url])
   if match:
    rect=list(map(float,link['/Rect']));x0,y0,x1,y1=rect
    if not (0<=x0<x1<=width and 0<=y0<y1<=height):bad.append([i,rect])
    events.append({'page':i,'scan':int(match[1])+1,'rect':rect,'url':url})
   dest=link.get('/Dest') or (action.get('/D') if action.get('/S')=='/GoTo' else None)
   if dest is not None:destinations.append((i,str(dest)))
 named={name:rd.get_destination_page_number(dest)+1 for name,dest in rd.named_destinations.items()}
 expected=set(range(1,102)) if profile=='documentary_parallel' else ({1,2,3,4,5,6,8,10,12,14,16,18,20,21,22,23,24,25}|set(range(26,58,2))|{60,61}|set(range(58,102,2)))
 observed={e['scan'] for e in events}
 assert observed==expected,(profile,sorted(observed),sorted(expected))
 assert not bad and not invalid,(profile,bad,invalid)
 folder=review/'pdf'/profile;folder.mkdir(parents=True,exist_ok=True)
 for old in folder.glob('page-*.png'):old.unlink()
 subprocess.run(['pdftoppm','-scale-to','1400','-png',str(p),str(folder/'page')],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 report[profile]={'pdf_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'pdf_pages':len(rd.pages),'source_events':events,'source_scan_set':sorted(observed),'bad_bounds':bad,'invalid_urls':invalid,'named_destinations':named,'internal_links':destinations,'rendered_pages':[str(x) for x in sorted(folder.glob('*.png'))]}
(review/'pdf_qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print({k:{'pages':v['pdf_pages'],'source_pages':len(v['source_scan_set']),'markers':len(v['source_events'])} for k,v in report.items()})
