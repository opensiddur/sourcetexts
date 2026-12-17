from pathlib import Path
from copy import deepcopy
import json,yaml,sqlite3
from lxml import etree as E
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');B=C/'audit_completion_20261215/batch_1';D=B/'caption_baseline';base=D/'project';base.mkdir(parents=True,exist_ok=True);P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');REAL=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');T='http://www.tei-c.org/ns/1.0';J='http://jewishliturgy.org/ns/jlptei/2';N={'tei':T,'j':J};X='{http://www.w3.org/XML/1998/namespace}';owners={'he':'prayerbook_for_the_day_of_atonement-heidenheim-1965-he','en':'prayerbook_for_the_day_of_atonement-marmorstein-1965-en'};review=json.loads((C/'audit_completion_20261215/roles/role_semantic_review.json').read_text());identity='urn:x-opensiddur:text:siddur:yom_kippur/daytime/review_caption_1';selected=[];seen=set()
for row in review['approved_exact_role_corrections']+review['approved_exact_type_corrections']:
 tree=E.parse(str(P/row['path'].removeprefix('project/')));node=tree.xpath(row['xpath'],namespaces=N)[0];div=next(a for a in node.iterancestors()if a.tag=='{'+T+'}div');key=(Path(row['path']).name,tree.getpath(div))
 if key in seen:continue
 seen.add(key);marker=div.xpath('.//tei:milestone[@corresp]',namespaces=N)[0].get('corresp');selected.append((key[0],marker))
 assert not tree.xpath('./tei:TEI/tei:standOff',namespaces=N)
 nodes=list(tree.getroot().iter());active={}
 for n in nodes[:nodes.index(div)]:
  if n.tag in ['{'+J+'}declare','{'+J+'}conditional']:active[n.get(X+'id')]=n
  elif n.tag in['{'+J+'}endDeclare','{'+J+'}endConditional']:active.pop(n.get('target','').lstrip('#'),None)
 assert not active,(key,active)
for project in P.iterdir():
 if not project.is_dir():continue
 dest=base/project.name
 if project.name not in owners.values():
  if not dest.exists():dest.symlink_to(project,target_is_directory=True)
 else:
  dest.mkdir(exist_ok=True)
  for p in project.iterdir():
   if p.name=='index.xml':continue
   q=dest/p.name
   if not q.exists():q.symlink_to(p,target_is_directory=p.is_dir())
evidence={}
for lang,owner in owners.items():
 root=E.parse(str(REAL/owner/'index.xml')).getroot()
 for n in root.xpath('.//tei:publicationStmt/tei:idno',namespaces=N):n.text=identity+'@'+owner
 text=root.find('{'+T+'}text');text.clear();body=E.SubElement(text,'{'+T+'}body');div=E.SubElement(body,'{'+T+'}div',corresp=identity);E.SubElement(div,'{'+T+'}head').text='הוראות חזן וקהל'if lang=='he'else'Reader and congregation captions';retained=[]
 for filename,marker in selected:
  tree=E.parse(str(P/owner/filename));found=tree.xpath('.//tei:milestone[@corresp=$marker]',namespaces=N,marker=marker);assert len(found)==1,(lang,marker,len(found));row=next(a for a in found[0].iterancestors()if a.tag=='{'+T+'}div');div.append(deepcopy(row));retained.append({'source_file':filename,'marker':marker,'source_xpath':tree.getpath(row)})
 (base/owner/'index.xml').write_bytes(E.tostring(root,encoding='utf-8'));evidence[lang]=retained
for variant in['documentary_hebrew','documentary_parallel']:
 settings=yaml.safe_load((REAL.parent/'settings'/owners['he']/(variant+'.yaml')).read_text());settings['book']['title']='הוראות חזן וקהל';(D/(variant+'.yaml')).write_text(yaml.safe_dump(settings,allow_unicode=True,sort_keys=False))
import opensiddur.common.constants as K
K.PROJECT_DIRECTORY=base;K.INDEX_DB_DIRECTORY=D/'database';K.INDEX_DB_DIRECTORY.mkdir(exist_ok=True)
with sqlite3.connect(C/'torah_factoring_20261215/final_checks/reference.db')as a,sqlite3.connect(D/'database/reference.db')as b:a.backup(b)
from opensiddur.exporter.refdb import ReferenceDatabase
with ReferenceDatabase(D/'database/reference.db')as db:
 for owner in owners.values():
  for filename in {n[0]for n in selected}:db.sync_file(filename,owner,base)
  db.sync_file('index.xml',owner,base)
from opensiddur.exporter.compiler import main as compile_book
from opensiddur.exporter.html.html import main as render_html
from opensiddur.exporter.pdf.pdf import export_to_pdf
for variant in['documentary_hebrew','documentary_parallel']:
 settings=D/(variant+'.yaml')
 for destination in['electronic']:
  compiled=D/(variant+'_'+destination+'.xml');compile_book(['-p',owners['he'],'-f','index.xml','-s',str(settings),'--project-directory',str(base),'--destination',destination,'-o',str(compiled)]);assert compiled.exists()
  if destination=='electronic':render_html([str(compiled),str(D/(variant+'.html')),'-s',str(settings),'--project-directory',str(base)])
  else:assert export_to_pdf(compiled,D/(variant+'.pdf'),settings_file=settings,project_directory=base,build_dir=D/(variant+'_tex'))
(D/'scope.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n');print('Captionexcerpt7completeactualoccurrences;nooutsideactivecontrolsorstandOffdiscarded')
