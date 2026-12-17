from pathlib import Path
from lxml import etree as E
import json,sys,tarfile,sqlite3,hashlib
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');B=Path(__file__).parent;mode=sys.argv[1];D=B/('presentation_'+mode);base=D/'project';base.mkdir(parents=True,exist_ok=True);P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');owner='prayerbook_for_the_day_of_atonement-heidenheim-1965-he';T='{http://www.tei-c.org/ns/1.0}';J='{http://jewishliturgy.org/ns/jlptei/2}';N={'tei':T[1:-1]};records=json.loads((B/'candidate/amendment/structural_references.json').read_text())['documents'];assert len(records)==80;overrides={};sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if mode=='baseline':
 with tarfile.open(B/'candidate/preimages.tar.gz','r:gz')as tar:
  for row in records:
   p=D/'preimages'/row['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(tar.extractfile('project/'+row['path']).read());overrides[row['path']]=p
else:overrides={r['path']:B/'candidate/project'/r['path']for r in records}
for project in P.iterdir():
 if not project.is_dir():continue
 dest=base/project.name
 if project.name!=owner:
  if not dest.exists():dest.symlink_to(project,target_is_directory=True)
 else:
  dest.mkdir(exist_ok=True)
  for p in project.iterdir():
   if p.name=='index.xml':continue
   q=dest/p.name
   if not q.exists():q.symlink_to(overrides.get(str(p.relative_to(P)),p),target_is_directory=p.is_dir())
source=E.parse(str(base/owner/'maariv_after_yom_kippur_service.xml'));target=source.xpath('.//tei:publicationStmt/tei:idno/text()',namespaces=N)[0];expected='urn:x-opensiddur:text:siddur:yom_kippur/daytime/'+('maariv'if mode=='baseline'else'arvit')+'@'+owner;assert target==expected
root=E.parse(str(P/owner/'index.xml')).getroot();root.xpath('.//tei:publicationStmt/tei:idno',namespaces=N)[0].text='urn:x-opensiddur:text:siddur:yom_kippur/daytime/compatibility_review@'+owner;text=root.find(T+'text');text.clear();body=E.SubElement(text,T+'body');E.SubElement(body,J+'transclude',type='external',target=target);(base/owner/'index.xml').write_bytes(E.tostring(root,encoding='utf-8'))
settings=P.parent/'settings'/owner/'documentary_hebrew.yaml';(D/'documentary_hebrew.yaml').write_bytes(settings.read_bytes())
import opensiddur.common.constants as K
K.PROJECT_DIRECTORY=base;K.INDEX_DB_DIRECTORY=D/'database';K.INDEX_DB_DIRECTORY.mkdir(exist_ok=True)
seed=C/'torah_factoring_20261215/final_checks/reference.db'
with sqlite3.connect(seed)as a,sqlite3.connect(D/'database/reference.db')as b:a.backup(b)
from opensiddur.exporter.refdb import ReferenceDatabase
with ReferenceDatabase(D/'database/reference.db')as db:db.sync_project(owner,base)
from opensiddur.exporter.compiler import main as compile_book
from opensiddur.exporter.html.html import main as render_html
from opensiddur.exporter.pdf.pdf import export_to_pdf
for destination in['print','electronic']:
 compiled=D/('documentary_hebrew_'+destination+'.xml');compile_book(['-p',owner,'-f','index.xml','-s',str(D/'documentary_hebrew.yaml'),'--project-directory',str(base),'--destination',destination,'-o',str(compiled)]);assert compiled.exists()
 if destination=='electronic':render_html([str(compiled),str(D/'documentary_hebrew.html'),'-s',str(D/'documentary_hebrew.yaml'),'--project-directory',str(base)])
 else:assert export_to_pdf(compiled,D/'documentary_hebrew.pdf',settings_file=D/'documentary_hebrew.yaml',project_directory=base,build_dir=D/'tex')
(D/'scope.json').write_text(json.dumps({'mode':mode,'actual_service_target':target,'source_file':'maariv_after_yom_kippur_service.xml','settings_exact_original_sha256':sha(settings),'no_English_parallel_profile':True,'affected_frozen_files':{r['path']:sha(overrides[r['path']])for r in records}},indent=2)+'\n');print('RENDER_PASS',mode,flush=True)
