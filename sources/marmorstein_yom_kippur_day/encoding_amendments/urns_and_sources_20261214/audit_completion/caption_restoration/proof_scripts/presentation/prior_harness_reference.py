from pathlib import Path
from copy import deepcopy
import json,yaml,sqlite3,tarfile,hashlib,sys
from lxml import etree as E
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');B=C/'audit_completion_20261215/batch_2';REAL=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');mode,kind=sys.argv[1:3];D=B/(kind+'_'+mode+'_v3');base=D/'project';base.mkdir(parents=True,exist_ok=True);T='http://www.tei-c.org/ns/1.0';J='http://jewishliturgy.org/ns/jlptei/2';N={'tei':T,'j':J};X='{http://www.w3.org/XML/1998/namespace}';owners={'he':'prayerbook_for_the_day_of_atonement-heidenheim-1965-he','en':'prayerbook_for_the_day_of_atonement-marmorstein-1965-en'};report=json.loads((B/'candidate/report.json').read_text());paths=list(report['postimage_c14n_sha256']);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();overrides={}
if mode=='baseline':
 with tarfile.open(B/'candidate/preimages.tar.gz','r:gz')as tar:
  for p in paths:
   q=D/'preimage'/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(tar.extractfile('project/'+p).read());overrides[p]=q
else:overrides={p:B/'candidate/project'/p for p in paths}
for project in REAL.iterdir():
 if not project.is_dir():continue
 dest=base/project.name
 if project.name not in owners.values():
  if not dest.exists():dest.symlink_to(project,target_is_directory=True)
 else:
  dest.mkdir(exist_ok=True)
  for p in project.iterdir():
   if p.name=='index.xml':continue
   q=dest/p.name
   if not q.exists():q.symlink_to(overrides.get(str(p.relative_to(REAL)),p),target_is_directory=p.is_dir())
identity='urn:x-opensiddur:text:siddur:yom_kippur/daytime/review_batch_2_'+kind;selected=[]
if kind=='bible':
 filenames=sorted({Path(p).name for p in paths if not any(x in p for x in []) and (B/'candidate/project'/p).exists() and E.parse(str(B/'candidate/project'/p)).xpath('.//tei:milestone[starts-with(@corresp,"urn:x-opensiddur:text:bible:")]',namespaces=N)})
 assert len(filenames)==16,filenames
else:
 action=json.loads((C/'audit_completion_20261215/roles/action_placement_review.json').read_text());selected=action['exact_composite_operations'];assert len(selected)==24
coverage={};index_roots={}
for lang,owner in owners.items():
 root=E.parse(str(REAL/owner/'index.xml')).getroot()
 for n in root.xpath('.//tei:publicationStmt/tei:idno',namespaces=N):n.text=identity+'@'+owner
 text=root.find('{'+T+'}text');text.clear();body=E.SubElement(text,'{'+T+'}body');div=E.SubElement(body,'{'+T+'}div',corresp=identity);E.SubElement(div,'{'+T+'}head').text=('מקרא'if kind=='bible'else'הוראות חזן וקהל')if lang=='he'else('Scripture'if kind=='bible'else'Reader and congregation captions');records=[]
 if kind=='bible':
  for i,filename in enumerate(filenames):
   p=base/owner/filename
   if not p.exists():
    section=E.SubElement(div,'{'+T+'}div');E.SubElement(section,'{'+T+'}milestone',unit='review-sample',corresp=identity+'/'+str(i+1));E.SubElement(section,'{'+T+'}head').text=str(i+1);E.SubElement(section,'{'+T+'}milestone',unit='review-sample');records.append({'file':filename,'counterpart':'absent','synthetic_pair_slot':True});continue
   tree=E.parse(str(p));originalbody=tree.find('.//{'+T+'}body');section=E.SubElement(div,'{'+T+'}div');E.SubElement(section,'{'+T+'}milestone',unit='review-sample',corresp=identity+'/'+str(i+1));head=E.SubElement(section,'{'+T+'}head');head.text=tree.findtext('.//{'+T+'}title')or filename;head.set(X+'lang','he'if any('א'<=c<='ת'for c in head.text)else'en')
   # Exact source file transclusion (no ancestor resolver coarsening), canonical verse markers retained verbatim.
   E.SubElement(section,'{'+J+'}transclude',type='external',target=tree.findtext('.//{'+T+'}publicationStmt/{'+T+'}idno'))
   E.SubElement(section,'{'+T+'}milestone',unit='review-sample');records.append({'file':filename,'sha256':sha(p),'canonical_verse_corresps':originalbody.xpath('.//tei:milestone[@unit="verse"]/@corresp',namespaces=N)})
 else:
  for i,row in enumerate(selected):
   filename=Path(row['path']).name;p=base/owner/filename
   if not p.exists():records.append({'context':i+1,'file':filename,'counterpart':'absent'});continue
   tree=E.parse(str(p));found=tree.xpath(row['xpath'],namespaces=N)if lang=='he'else[]
   if lang=='he':
    assert len(found)==1,(filename,row['xpath']);node=found[0];block=next(a for a in node.iterancestors()if a.tag in['{'+T+'}p','{'+T+'}l']);markers=block.xpath('.//tei:milestone[@corresp]',namespaces=N);marker=markers[0].get('corresp')if markers else None;blockpath=tree.getpath(block)
   else:
    he=coverage['he'][i];marker=he['marker'];matches=tree.xpath('.//tei:milestone[@corresp=$m]',namespaces=N,m=marker)if marker else[]
    if not matches:
     ht=E.parse(str(base/owners['he']/filename));hb=ht.xpath(he['source_xpath'],namespaces=N)[0];targets={v.replace('@'+owners['he'],'@'+owner)for v in hb.xpath('.//j:transclude/@target',namespaces=N)};matches=[n for n in tree.xpath('.//j:transclude',namespaces=N)if n.get('target')in targets]
    if not matches:
     section=E.SubElement(div,'{'+T+'}div');E.SubElement(section,'{'+T+'}milestone',unit='review-sample',corresp=identity+'/'+str(i+1));E.SubElement(section,'{'+T+'}head').text=str(i+1);E.SubElement(section,'{'+T+'}milestone',unit='review-sample');records.append({'context':i+1,'file':filename,'counterpart':'no matching canonical recitation target in source counterpart','synthetic_pair_slot':True});continue
    block=next(a for a in matches[0].iterancestors()if a.tag in['{'+T+'}p','{'+T+'}l']);blockpath=tree.getpath(block)
   section=E.SubElement(div,'{'+T+'}div');E.SubElement(section,'{'+T+'}milestone',unit='review-sample',corresp=identity+'/'+str(i+1));E.SubElement(section,'{'+T+'}head').text=str(i+1)
   # Real performance-rubrics declaration semantically identical to actual source service declarations; all conditional nodes inside selected source block retained.
   decl=E.SubElement(section,'{'+J+'}declare');decl.set(X+'id','caption_review_'+str(i));fs=E.SubElement(decl,'{'+T+'}fs',type='opensiddur:paratext');f=E.SubElement(fs,'{'+T+'}f',name='performance-rubrics');E.SubElement(f,'{'+T+'}binary',value='true');section.append(deepcopy(block));E.SubElement(section,'{'+J+'}endDeclare',target='#caption_review_'+str(i));E.SubElement(section,'{'+T+'}milestone',unit='review-sample')
   records.append({'context':i+1,'file':filename,'sha256':sha(p),'source_xpath':blockpath,'marker':marker,'caption_source_facs':row['facs'],'actual_source_block_xml_sha256':hashlib.sha256(E.tostring(block,method='c14n')).hexdigest()})
 (base/owner/'index.xml').write_bytes(E.tostring(root,encoding='utf-8'));coverage[lang]=records;index_roots[lang]=root
for variant in ['documentary_hebrew','documentary_parallel']:
 settings=yaml.safe_load((REAL.parent/'settings'/owners['he']/(variant+'.yaml')).read_text());settings['book']['title']='מקרא'if kind=='bible'else'הוראות חזן וקהל';(D/(variant+'.yaml')).write_text(yaml.safe_dump(settings,allow_unicode=True,sort_keys=False))
import opensiddur.common.constants as K
K.PROJECT_DIRECTORY=base;K.INDEX_DB_DIRECTORY=D/'database';K.INDEX_DB_DIRECTORY.mkdir(exist_ok=True)
with sqlite3.connect(C/'torah_factoring_20261215/final_checks/reference.db')as a,sqlite3.connect(D/'database/reference.db')as b:a.backup(b)
from opensiddur.exporter.refdb import ReferenceDatabase
with ReferenceDatabase(D/'database/reference.db')as db:
 for owner in owners.values():db.sync_project(owner,base)
from opensiddur.exporter.compiler import main as compile_book
from opensiddur.exporter.html.html import main as render_html
from opensiddur.exporter.pdf.pdf import export_to_pdf
for variant in['documentary_hebrew','documentary_parallel']:
 settings=D/(variant+'.yaml')
 for destination in['print','electronic']:
  compiled=D/(variant+'_'+destination+'.xml');compile_book(['-p',owners['he'],'-f','index.xml','-s',str(settings),'--project-directory',str(base),'--destination',destination,'-o',str(compiled)]);assert compiled.exists()
  if destination=='electronic':render_html([str(compiled),str(D/(variant+'.html')),'-s',str(settings),'--project-directory',str(base)])
  else:assert export_to_pdf(compiled,D/(variant+'.pdf'),settings_file=settings,project_directory=base,build_dir=D/(variant+'_tex'))
(D/'scope.json').write_text(json.dumps({'mode':mode,'kind':kind,'coverage':coverage,'synthetic_pair_slots_are_review_only':True,'canonical_alignment_proof_separate':True,'candidate41_sha256':{p:sha(B/'candidate/project'/p)for p in paths}},ensure_ascii=False,indent=2)+'\n');print('RENDER_PASS',kind,mode,flush=True)
