from pathlib import Path
from copy import deepcopy
import json,yaml,sqlite3,tarfile,hashlib,sys
from lxml import etree as E
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');Q=Path(__file__).parent;G=Q.parent/'restoration_candidate';P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');mode=sys.argv[1];D=Q/mode;base=D/'project';base.mkdir(parents=True,exist_ok=True);T='{http://www.tei-c.org/ns/1.0}';J='{http://jewishliturgy.org/ns/jlptei/2}';N={'tei':T[1:-1],'j':J[1:-1]};X='{http://www.w3.org/XML/1998/namespace}';HE='prayerbook_for_the_day_of_atonement-heidenheim-1965-he';EN='prayerbook_for_the_day_of_atonement-marmorstein-1965-en';owners=[HE,EN];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();files=list((G/'project').rglob('*.xml'));paths=[str(f.relative_to(G/'project'))for f in files];over={}
if mode=='baseline':
 with tarfile.open(G/'preimages.tar.gz')as tar:
  for p in paths:
   dst=D/'preimages'/p;dst.parent.mkdir(parents=True,exist_ok=True);ms=[m for m in tar.getmembers()if m.name.endswith(p)];assert len(ms)==1;dst.write_bytes(tar.extractfile(ms[0]).read());over[p]=dst
else:over={p:G/'project'/p for p in paths}
for project in P.iterdir():
 if not project.is_dir():continue
 dest=base/project.name
 if project.name not in owners:
  if not dest.exists():dest.symlink_to(project,target_is_directory=True)
 else:
  dest.mkdir(exist_ok=True)
  for p in project.iterdir():
   if p.name=='index.xml':continue
   q=dest/p.name
   if not q.exists():q.symlink_to(over.get(str(p.relative_to(P)),p),target_is_directory=p.is_dir())
rolefirst={}
for f in sorted(files):
 for n in E.parse(str(f)).xpath('.//tei:note[starts-with(@corresp,"urn:x-opensiddur:instruction:role")]',namespaces=N):rolefirst.setdefault(n.get('corresp'),f.name)
selected=set(rolefirst.values());selected.update(['minchah_repetition_elohim_al_domi_ledami_service_rows.xml','musaf_conclusion_addir_venaor_service_rows.xml','musaf_conclusion_kohanim_responses_service_rows.xml']);selected.discard('neilah_hayom_yifneh_service_rows.xml');selected=sorted(selected);identity='urn:x-opensiddur:text:siddur:yom_kippur/daytime/restoration_review';coverage={}
for owner in owners:
 root=E.parse(str(P/owner/'index.xml')).getroot();root.xpath('.//tei:publicationStmt/tei:idno',namespaces=N)[0].text=identity+'@'+owner;text=root.find(T+'text');text.clear();body=E.SubElement(text,T+'body');div=E.SubElement(body,T+'div',corresp=identity);E.SubElement(div,T+'head').text='Caption restoration review';records=[]
 decl=E.SubElement(div,J+'declare');decl.set(X+'id','review_performance');fs=E.SubElement(decl,T+'fs',type='opensiddur:paratext');f=E.SubElement(fs,T+'f',name='performance-rubrics');E.SubElement(f,T+'binary',value='true')
 for i,name in enumerate(selected):
  section=E.SubElement(div,T+'div');E.SubElement(section,T+'head').text=str(i+1)+' '+name;E.SubElement(section,T+'milestone',unit='review-context',corresp=identity+'/'+str(i+1));p=base/owner/name
  if p.exists():
   tr=E.parse(str(p));target=tr.xpath('.//tei:publicationStmt/tei:idno/text()',namespaces=N)[0];E.SubElement(section,J+'transclude',type='external',target=target);records.append({'file':name,'sha256':sha(p),'full_real_file_target':target})
  else:records.append({'file':name,'counterpart':'genuinely absent; no translation supplied'})
  E.SubElement(section,T+'milestone',unit='review-context')
 # Full contiguous actual optional AzLifnotErev/HayomYifneh service scopes, including each source conditional and original occurrence alignment markers.
 src=E.parse(str(base/owner/'neilah_service.xml'));parents=src.xpath('.//j:transclude[contains(@target,"/rows/neilah_az_lifnot_erev/") or contains(@target,"/rows/neilah_hayom_yifneh/")]/parent::*',namespaces=N);assert parents
 common=parents[0].getparent();start=common.index(parents[0]);end=common.index(parents[-1]);assert all(p.getparent()is common for p in parents)
 if start>0 and common[start-1].tag==J+'conditional':start-=1
 if end+1<len(common)and common[end+1].tag==J+'endConditional':end+=1
 section=E.SubElement(div,T+'div');E.SubElement(section,T+'head').text='Optional prelude and Hayom Yifneh actual service slice'
 for n in list(common)[start:end+1]:section.append(deepcopy(n))
 records.append({'file':'neilah_service.xml','exact_contiguous_children':[start,end],'slice_C14N_sha256':hashlib.sha256(b''.join(E.tostring(n,method='c14n')for n in list(common)[start:end+1])).hexdigest()})
 E.SubElement(div,J+'endDeclare',target='#review_performance');(base/owner/'index.xml').write_bytes(E.tostring(root,encoding='utf-8'));coverage[owner]=records
for profile in['documentary_hebrew','documentary_parallel']:(D/(profile+'.yaml')).write_bytes((P.parent/'settings'/HE/(profile+'.yaml')).read_bytes())
expanded=P.parent/'settings/machzor_expanded-opensiddur-he/yom_kippur_conclusion_maariv.yaml';(D/'expanded_closing.yaml').write_bytes(expanded.read_bytes())
import opensiddur.common.constants as K
K.PROJECT_DIRECTORY=base;K.INDEX_DB_DIRECTORY=D/'database';K.INDEX_DB_DIRECTORY.mkdir(exist_ok=True)
with sqlite3.connect(C/'torah_factoring_20261215/final_checks/reference.db')as a,sqlite3.connect(D/'database/reference.db')as b:a.backup(b)
from opensiddur.exporter.refdb import ReferenceDatabase
with ReferenceDatabase(D/'database/reference.db')as db:
 for o in owners+['machzor_expanded-opensiddur-he','hasiddur_hashalem-birnbaum-1949-he','prayerbook_for_the_new_year-heidenheim-1965-he']:db.sync_project(o,base)
from opensiddur.exporter.compiler import main as compile_book
from opensiddur.exporter.html.html import main as render_html
from opensiddur.exporter.pdf.pdf import export_to_pdf
for profile in['expanded_closing']:
 settings=D/(profile+'.yaml');cfg=yaml.safe_load(settings.read_text());owner=cfg['book']['project'];filename=cfg['book'].get('file_name','index.xml')
 for dest in['print','electronic']:
  compiled=D/(profile+'_'+dest+'.xml');compile_book(['-p',owner,'-f',filename,'-s',str(settings),'--project-directory',str(base),'--destination',dest,'-o',str(compiled)]);assert compiled.exists()
  if dest=='electronic':render_html([str(compiled),str(D/(profile+'.html')),'-s',str(settings),'--project-directory',str(base)])
  else:assert export_to_pdf(compiled,D/(profile+'.pdf'),settings_file=settings,project_directory=base,build_dir=D/(profile+'_tex'))
(D/'scope.json').write_text(json.dumps({'mode':mode,'role_representatives':rolefirst,'coverage':coverage,'candidate142_sha256':{p:sha(G/'project'/p)for p in paths},'settings_original_exact':True,'synthetic_context_slots_are_only_review_grouping_not_canonical_alignment_proof':True,'expanded_is_actual_accepted_closing_only':True},ensure_ascii=False,indent=2)+'\n');print('RENDER_PASS',mode,flush=True)
