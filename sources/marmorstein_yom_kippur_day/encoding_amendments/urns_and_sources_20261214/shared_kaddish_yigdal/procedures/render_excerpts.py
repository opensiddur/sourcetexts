from pathlib import Path
from copy import deepcopy
import sqlite3,json,yaml
from lxml import etree as E
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');D=C/'kaddish_yigdal_preview_v2';D.mkdir(exist_ok=True);base=D/'project';base.mkdir(exist_ok=True);P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');he='prayerbook_for_the_day_of_atonement-heidenheim-1965-he';expanded='machzor_expanded-opensiddur-he';T='http://www.tei-c.org/ns/1.0';J='http://jewishliturgy.org/ns/jlptei/2';N={'tei':T,'j':J};special=[he,expanded]
for p in P.iterdir():
 if not p.is_dir():continue
 target=base/p.name
 if p.name not in special:
  if not target.exists():target.symlink_to(p,target_is_directory=True)
 else:
  target.mkdir(exist_ok=True)
  for file in p.iterdir():
   dest=target/file.name
   if file.name!='index.xml'and not dest.exists():dest.symlink_to(file,target_is_directory=file.is_dir())
for owner,provider,biblowner in [(he,'yigdal.xml',he),(expanded,'kaddish_titqabbal.xml','prayerbook_for_the_new_year-heidenheim-1965-he')]:
 root=E.parse(str(P/owner/provider)).getroot()
 for n in root.xpath('.//tei:publicationStmt/tei:idno',namespaces=N):n.getparent().remove(n)
 real=E.parse(str(P/biblowner/'index.xml'));old=root.find('.//{'+T+'}sourceDesc');old.getparent().replace(old,deepcopy(real.find('.//{'+T+'}sourceDesc')))
 body=root.find('.//{'+T+'}body');body.clear();div=E.SubElement(body,'{'+T+'}div');head=E.SubElement(div,'{'+T+'}head');head.text='יגדל'if owner==he else'תתקבל'
 if owner==he:
  for i in range(1,14):E.SubElement(div,'{'+J+'}transclude',target=f'urn:x-opensiddur:text:poem:yigdal/{i}@{owner}')
 else:E.SubElement(div,'{'+J+'}transclude',target='urn:x-opensiddur:text:prayer:kaddish/titqabbal/text@'+expanded)
 (base/owner/'index.xml').write_bytes(E.tostring(root,encoding='utf-8'))
for variant in ['documentary_hebrew','documentary_parallel','kaddish_hebrew']:
 original='documentary_hebrew'if variant=='kaddish_hebrew'else variant;settings=yaml.safe_load((P.parent/'settings'/he/(original+'.yaml')).read_text());settings['book']['project']=expanded if variant=='kaddish_hebrew'else he;(D/(variant+'.yaml')).write_text(yaml.safe_dump(settings,allow_unicode=True,sort_keys=False))
import opensiddur.common.constants as K
K.PROJECT_DIRECTORY=base;K.INDEX_DB_DIRECTORY=D/'database';K.INDEX_DB_DIRECTORY.mkdir(exist_ok=True)
with sqlite3.connect(C/'kaddish_yigdal_preview_v1/database/reference.db')as a,sqlite3.connect(D/'database/reference.db')as b:a.backup(b)
from opensiddur.exporter.refdb import ReferenceDatabase
with ReferenceDatabase(D/'database/reference.db')as db:
 for owner in special:db.sync_file('index.xml',owner,base)
from opensiddur.exporter.compiler import main as compile_book
from opensiddur.exporter.html.html import main as render_html
from opensiddur.exporter.pdf.pdf import export_to_pdf
for variant in ['documentary_hebrew','documentary_parallel','kaddish_hebrew']:
 settings=D/(variant+'.yaml');owner=expanded if variant=='kaddish_hebrew'else he
 for destination in ['print','electronic']:
  compiled=D/(variant+'_'+destination+'.xml');compile_book(['-p',owner,'-f','index.xml','-s',str(settings),'--project-directory',str(base),'--destination',destination,'-o',str(compiled)]);assert compiled.exists()
  if destination=='electronic':render_html([str(compiled),str(D/(variant+'.html')),'-s',str(settings),'--project-directory',str(base)])
  else:assert export_to_pdf(compiled,D/(variant+'.pdf'),settings_file=settings,project_directory=base,build_dir=D/(variant+'_tex'))
print('Rendered YigdalHE/parallel and separate sharedTitqabbalHE')
