from pathlib import Path
from PIL import Image
from lxml import etree as E
import hashlib,json
B=Path(__file__).parent;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();rgb=lambda p:hashlib.sha256(Image.open(p).convert('RGB').tobytes()).hexdigest();report=[]
for kind in ['bible','captions']:
 old=B/(kind+'_baseline_v3');new=B/(kind+'_candidate_v3');a=json.loads((old/'browser.json').read_text());b=json.loads((new/'browser.json').read_text());same=[];different=[]
 for p in sorted(new.glob('*.png')):
  q=old/p.name
  item={'path':str(p),'sha256':sha(p),'rgb_sha256':rgb(p),'baseline':str(q),'baseline_sha256':sha(q),'baseline_rgb_sha256':rgb(q)}
  (same if item['rgb_sha256']==item['baseline_rgb_sha256']else different).append(item)
 artifacts=[]
 for profile in ['documentary_hebrew','documentary_parallel']:
  for dest in ['print','electronic']:
   p=new/(profile+'_'+dest+'.xml');q=old/p.name;r=E.parse(str(p));s=E.parse(str(q));artifacts.append({'profile':profile,'destination':dest,'candidate_sha256':sha(p),'baseline_sha256':sha(q),'all_xml_text_exact':' '.join(''.join(r.getroot().itertext()).split())==' '.join(''.join(s.getroot().itertext()).split()),'all_facs_exact':r.xpath('//@facs')==s.xpath('//@facs')})
 report.append({'kind':kind,'status':'PASS'if a['status']==b['status']=='PASS'and all(x['all_xml_text_exact']and x['all_facs_exact']for x in artifacts)else'FAIL','candidate_browser_sha256':sha(new/'browser.json'),'baseline_browser_sha256':sha(old/'browser.json'),'exact_image_count':len(same),'changed_image_count':len(different),'exact_images':same,'changed_images':different,'compiled_content_and_facs':artifacts,'html_visible_text_exact':[x['visibleText']for x in a['reports']]==[x['visibleText']for x in b['reports']],'links_exact':[x['links']for x in a['reports']]==[x['links']for x in b['reports']],'candidate_artifacts':{p.name:sha(p)for p in new.glob('*')if p.suffix in['.pdf','.html','.xml','.yaml']}})
(B/'presentation_equivalence_v3.json').write_text(json.dumps({'status':'PASS'if all(x['status']=='PASS'for x in report)else'FAIL','reports':report},ensure_ascii=False,indent=2)+'\n');print([(x['kind'],x['status'],x['exact_image_count'],x['changed_image_count'],x['html_visible_text_exact'],x['links_exact'])for x in report])
