from pathlib import Path
from lxml import etree as E
from PIL import Image
from pypdf import PdfReader
from copy import deepcopy
import json,hashlib
from opensiddur.importer.scan.amendments import remap_text_references
B=Path(__file__).parent;A=B/'presentation_baseline';C=B/'presentation_candidate';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();old='urn:x-opensiddur:text:siddur:yom_kippur/daytime/maariv';new=old.replace('/maariv','/arvit');r=[]
for dest in['print','electronic']:
 a=E.parse(str(A/('documentary_hebrew_'+dest+'.xml'))).getroot();b=E.parse(str(C/('documentary_hebrew_'+dest+'.xml'))).getroot();inv=deepcopy(b);count=remap_text_references(inv,{new:old},namespaces=('siddur',),mirror_conditions=False);body='{http://www.tei-c.org/ns/1.0}body';r.append({'destination':dest,'recitation_text_exact':''.join(a.find('.//'+body).itertext())==''.join(b.find('.//'+body).itertext()),'all_facs_exact':a.xpath('//@facs')==b.xpath('//@facs'),'inverse_reference_C14N_exact':E.tostring(a,method='c14n')==E.tostring(inv,method='c14n'),'inverse_renamed_fields':count,'old_text_service_URI_absent_in_candidate':old not in E.tostring(b,encoding='unicode'),'candidate_actual_dependency_files':sorted(set(b.xpath('//@p:file_name',namespaces={'p':'http://jewishliturgy.org/ns/processing'})))})
images=[]
for p in sorted(C.glob('*.png')):
 q=A/p.name
 with Image.open(p)as im:h=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
 with Image.open(q)as im:hb=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
 images.append({'name':p.name,'candidate':str(p),'candidate_sha256':sha(p),'baseline':str(q),'baseline_sha256':sha(q),'same_RGB':h==hb,'RGB_sha256':h})
def outline(p):
 reader=PdfReader(p);out=[]
 def walk(xs):
  for x in xs:
   if isinstance(x,list):walk(x)
   else:
    try:page=reader.get_destination_page_number(x)
    except:page=None
    out.append({'title':x.get('/Title'),'page':page})
 walk(reader.outline);return{'page_count':len(reader.pages),'outline':out}
a=json.loads((A/'browser.json').read_text());b=json.loads((C/'browser.json').read_text());out={'status':'PASS'if all(x['recitation_text_exact']and x['all_facs_exact']and x['old_text_service_URI_absent_in_candidate']for x in r)and all(x['same_RGB']for x in images)and a['status']==b['status']=='PASS'else'FAIL','compiled':r,'images':images,'browser_link_lists_exact':[x['links']for x in a['reports']]==[x['links']for x in b['reports']],'browser_visible_text_exact':[x['visibleText']for x in a['reports']]==[x['visibleText']for x in b['reports']],'PDF_outline_and_pages_exact':outline(A/'documentary_hebrew.pdf')==outline(C/'documentary_hebrew.pdf'),'PDF_outline':outline(C/'documentary_hebrew.pdf'),'artifacts':{mode:{p.name:sha(p)for p in(B/('presentation_'+mode)).iterdir()if p.suffix in['.pdf','.html','.xml','.yaml','.json']}for mode in['baseline','candidate']},'body_project_languages':sorted(set(E.parse(str(C/'documentary_hebrew_print.xml')).xpath('//p:parallelItem/@xml:lang',namespaces={'p':'http://jewishliturgy.org/ns/processing','xml':'http://www.w3.org/XML/1998/namespace'})))};(B/'presentation_equivalence.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(out['status'],len(images),'images',out['PDF_outline_and_pages_exact'],'outline',[x['inverse_reference_C14N_exact']for x in r],out['browser_link_lists_exact'])
