from pathlib import Path
from copy import deepcopy
from lxml import etree as E
import json,sys,hashlib,subprocess
B=Path(__file__).parent;D=B/'bible_candidate_v3';base=D/'project';O=B/'atomic_bible';O.mkdir(exist_ok=True);N={'tei':'http://www.tei-c.org/ns/1.0','j':'http://jewishliturgy.org/ns/jlptei/2'};T='{'+N['tei']+'}';J='{'+N['j']+'}';X='{http://www.w3.org/XML/1998/namespace}';owners={'he':'prayerbook_for_the_day_of_atonement-heidenheim-1965-he','en':'prayerbook_for_the_day_of_atonement-marmorstein-1965-en'};filenames=[r['file']for r in json.loads((D/'scope.json').read_text())['coverage']['he']]
import opensiddur.common.constants as K
K.PROJECT_DIRECTORY=base;K.INDEX_DB_DIRECTORY=D/'database'
from opensiddur.exporter.refdb import ReferenceDatabase
if sys.argv[1]=='prepare':
 records=[]
 for i,filename in enumerate(filenames,1):
  folder=O/f'sample_{i:02}';folder.mkdir(exist_ok=True);entry=f'review_bible_sample_{i:02}.xml';urn=f'urn:x-opensiddur:text:siddur:yom_kippur/daytime/review_atomic_bible/{i}';cases={}
  for lang,owner in owners.items():
   root=E.parse(str(base/owner/'index.xml')).getroot();pub=root.xpath('.//tei:publicationStmt/tei:idno',namespaces=N)[0];pub.text=urn+'@'+owner;text=root.find(T+'text');text.clear();body=E.SubElement(text,T+'body');div=E.SubElement(body,T+'div',corresp=urn);source=base/owner/filename
   if source.exists():
    r=E.parse(str(source));head=E.SubElement(div,T+'head');head.text=r.findtext('.//'+T+'title')or filename;head.set(X+'lang','he'if any('א'<=c<='ת'for c in head.text)else'en');target=r.findtext('.//'+T+'publicationStmt/'+T+'idno');E.SubElement(div,J+'transclude',type='external',target=target);cases[lang]={'source_file':filename,'target':target,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest()}
   else:cases[lang]={'absent_source_counterpart':True,'no_reading_text_added':True}
   (base/owner/entry).write_bytes(E.tostring(root,encoding='utf-8'))
  records.append({'sample':i,'entry':entry,'identity':urn,'cases':cases})
 with ReferenceDatabase(D/'database/reference.db')as db:
  for owner in owners.values():
   for r in records:db.sync_file(r['entry'],owner,base)
 (O/'scope.json').write_text(json.dumps({'cases':records,'isolated_private_project':str(base),'synthetic_review_shell_only':True,'not_canonical_alignment_proof':True},ensure_ascii=False,indent=2)+'\n');print('PREPARED',len(records))
else:
 from opensiddur.exporter.compiler import main as compile_book
 from opensiddur.exporter.html.html import main as render_html
 from opensiddur.exporter.pdf.pdf import export_to_pdf
 records=json.loads((O/'scope.json').read_text())['cases'];slot=int(sys.argv[1]);workers=4
 for r in records:
  if(r['sample']-1)%workers!=slot:continue
  folder=O/f"sample_{r['sample']:02}"
  for profile in['documentary_hebrew','documentary_parallel']:
   settings=D/(profile+'.yaml')
   for dest in['print','electronic']:
    compiled=folder/(profile+'_'+dest+'.xml');compile_book(['-p',owners['he'],'-f',r['entry'],'-s',str(settings),'--project-directory',str(base),'--destination',dest,'-o',str(compiled)]);assert compiled.exists()
    if dest=='electronic':render_html([str(compiled),str(folder/(profile+'.html')),'-s',str(settings),'--project-directory',str(base)])
    else:assert export_to_pdf(compiled,folder/(profile+'.pdf'),settings_file=settings,project_directory=base,build_dir=folder/(profile+'_tex'))
  (folder/'PASS').write_text('Actual isolated canonical excerpt rendered all4artifacts\n');print('PASS',r['sample'],flush=True)
