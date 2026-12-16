from pathlib import Path
import json,hashlib,tarfile
from copy import deepcopy
from lxml import etree as E,html
from PIL import Image
from opensiddur.importer.scan.amendments import remap_text_references
Q=Path(__file__).parent;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();old='urn:x-opensiddur:text:siddur:yom_kippur/daytime/maariv';new=old.replace('/maariv','/arvit');rows=[]
with tarfile.open(Q/'candidate/preimages.tar.gz') as t:
 for p in sorted((Q/'candidate/project').rglob('*.xml')):
  rel=p.relative_to(Q/'candidate/project'); members=[m for m in t.getmembers() if m.name.endswith(str(rel))]; assert len(members)==1,(rel,len(members));raw=t.extractfile(members[0]).read();a=E.fromstring(raw);b=E.parse(str(p)).getroot();inv=deepcopy(b);n=remap_text_references(inv,{new:old},namespaces=('siddur',),mirror_conditions=False);assert E.tostring(a,method='c14n')==E.tostring(inv,method='c14n'),rel;rows.append({'file':str(rel),'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':sha(p),'inverse_fields':n,'inverse_C14N_exact':True})
A=Q/'presentation_baseline';C=Q/'presentation_candidate';aa=json.loads((A/'navigation.json').read_text());bb=json.loads((C/'navigation.json').read_text());nav=[]
for a,b in zip(aa['checks'],bb['checks']):
 assert a['kind']==b['kind'] and a['width']==b['width'];p=C/b['screenshot'];p0=A/a['screenshot'];rgb=lambda p:Image.open(p).convert('RGB').tobytes();same=rgb(p)==rgb(p0);assert same
 if b['kind']=='actual_reference_click': assert a['followingVisibleText']==b['followingVisibleText'] and b['followingVisibleText'].startswith('עָלֵֽינוּ לְשַׁבֵּחַ')
 nav.append({'kind':b['kind'],'width':b['width'],'same_RGB':same,'candidate_png':str(p),'sha256':sha(p),'destination_text_exact':a.get('followingVisibleText')==b.get('followingVisibleText')})
a=html.parse(str(A/'documentary_hebrew.html'));b=html.parse(str(C/'documentary_hebrew.html'));ext=lambda t:t.xpath('//a[starts-with(@href,"https:") or starts-with(@href,"http:")]/@href');assert ext(a)==ext(b)
out={'status':'PASS','all_80_inverse_scope':rows,'documents':len(rows),'fields':sum(x['inverse_fields']for x in rows),'navigation':nav,'external_source_and_other_http_links_exact':True,'http_link_count':len(ext(b)),'candidate_old_exact_text_service_URI_count':(C/'documentary_hebrew.html').read_text().count(old),'candidate_new_exact_text_service_URI_count':(C/'documentary_hebrew.html').read_text().count(new)};assert out['documents']==80 and out['fields']==584 and out['candidate_old_exact_text_service_URI_count']==0
(Q/'supplement_equivalence.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(out['status'],out['documents'],out['fields'],len(nav))
