from pathlib import Path
from copy import deepcopy
import json,yaml
from lxml import etree as E
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');B=C/'audit_completion_20261215/batch_1';D=B/'works_baseline';base=D/'project';base.mkdir(parents=True,exist_ok=True);P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');REAL=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');T='http://www.tei-c.org/ns/1.0';J='http://jewishliturgy.org/ns/jlptei/2';N={'tei':T,'j':J};owners={'he':'prayerbook_for_the_day_of_atonement-heidenheim-1965-he','en':'prayerbook_for_the_day_of_atonement-marmorstein-1965-en'};identity='urn:x-opensiddur:text:siddur:yom_kippur/daytime/review_completion_1';records=[{'path':r['path'],'proposed_provider_path':tx['providers'][lang]['path'],'full_scope_part':r['source_part']}for tx in json.loads((C/'audit_completion_20261215/ownership/approved_14_whole_work_records.json').read_text())['specifications']for lang,r in tx['callers'].items()];evidence={}
for lang,owner in owners.items():
 dest=base/owner;dest.mkdir(exist_ok=True)
 for r in records:
  if Path(r['path']).parent.name!=owner:continue
  for name in [Path(r['path']).name,Path(r['proposed_provider_path']).name]:
   path=dest/name
   if not path.exists() and (P/owner/name).exists():path.symlink_to(P/owner/name)
 root=E.parse(str(REAL/owner/'index.xml')).getroot()
 for node in root.xpath('.//tei:publicationStmt/tei:idno',namespaces=N):node.text=identity+'@'+owner
 text=root.find('{'+T+'}text');text.clear();body=E.SubElement(text,'{'+T+'}body');div=E.SubElement(body,'{'+T+'}div',corresp=identity);E.SubElement(div,'{'+T+'}head').text='וידוי ותפילות סדר היום'if lang=='he'else'Confession and service prayers'
 targets={r['full_scope_part']+'@'+owner for r in records if Path(r['path']).parent.name==owner};service=E.parse(str(REAL/owner/'shacharit_close_torah_service.xml'));rows=[]
 for call in service.xpath('.//j:transclude',namespaces=N):
  if call.get('target')not in targets:continue
  row=next(a for a in call.iterancestors()if a.tag=='{'+T+'}div');rows.append(row);div.append(deepcopy(row))
 assert len(rows)==14,(lang,len(rows));evidence[lang]={'retained_actual_service_rows':len(rows),'calls':div.xpath('.//j:transclude/@target',namespaces=N),'provider_paths':[r['proposed_provider_path']for r in records if Path(r['path']).parent.name==owner]}
 (dest/'index.xml').write_bytes(E.tostring(root,encoding='utf-8'))
for variant in['documentary_hebrew','documentary_parallel']:
 settings=yaml.safe_load((REAL.parent/'settings'/owners['he']/(variant+'.yaml')).read_text());settings['book']['title']='וידוי ותפילות סדר היום';(D/(variant+'.yaml')).write_text(yaml.safe_dump(settings,allow_unicode=True,sort_keys=False))
import opensiddur.common.constants as K
K.PROJECT_DIRECTORY=base;K.INDEX_DB_DIRECTORY=D/'database';K.INDEX_DB_DIRECTORY.mkdir(exist_ok=True)
from opensiddur.exporter.refdb import ReferenceDatabase
with ReferenceDatabase(D/'database/reference.db')as db:
 for owner in owners.values():
  for path in(base/owner).glob('*.xml'):db.sync_file(path.name,owner,base)
from opensiddur.exporter.compiler import main as compile_book
from opensiddur.exporter.html.html import main as render_html
from opensiddur.exporter.pdf.pdf import export_to_pdf
for variant in['documentary_hebrew','documentary_parallel']:
 settings=D/(variant+'.yaml')
 for destination in['electronic']:
  compiled=D/(variant+'_'+destination+'.xml');compile_book(['-p',owners['he'],'-f','index.xml','-s',str(settings),'--project-directory',str(base),'--destination',destination,'-o',str(compiled)]);assert compiled.exists()
  if destination=='electronic':render_html([str(compiled),str(D/(variant+'.html')),'-s',str(settings),'--project-directory',str(base)])
  else:assert export_to_pdf(compiled,D/(variant+'.pdf'),settings_file=settings,project_directory=base,build_dir=D/(variant+'_tex'))
(D/'scope.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n');print('Rendered actual14service rows with bilingual headings/role labels intact.')
