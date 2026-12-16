from pathlib import Path
import sys,json,hashlib,logging,copy,sqlite3,tarfile
from lxml import etree as E
R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');sys.path.insert(0,str(R))
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.urn import UrnResolver
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
from opensiddur.exporter.linear import LinearData,ConditionalSettingEntry
from opensiddur.exporter.cache import XMLCache
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');O=C/'yigdal_executable_review_20261215'/'attempt_v2';O.mkdir(parents=True,exist_ok=True);(O/'compiled').mkdir(exist_ok=True)
BASE='urn:x-opensiddur:text:poem:yigdal';T='{http://www.tei-c.org/ns/1.0}';J='{http://jewishliturgy.org/ns/jlptei/2}';NS={'tei':T[1:-1],'j':J[1:-1],'p':'http://jewishliturgy.org/ns/processing'};sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
logging.basicConfig(level=logging.ERROR)
report=json.loads((C/'yigdal_stage_v1/report.json').read_text());providers=[]
for x in report['project_files']:
 p=P.parent/x['path'];tree=E.parse(str(p));ms=tree.xpath('//tei:milestone[@corresp=$u]',namespaces=NS,u=BASE+'/1')
 if ms:providers.append({'project':p.parent.name,'file':p.name,'path':str(p),'sha256':sha(p),'language':tree.getroot().get('{http://www.w3.org/XML/1998/namespace}lang')})
assert len(providers)==10
before={x['path']:x['sha256']for x in providers}
# Fresh private DB needs only providers and related witness files, no shared cache/DB.
db=ReferenceDatabase(O/'reference.db');sync=[]
for x in report['project_files']:sync.append({'path':x['path'],'result':db.sync_file(Path(x['path']).name,Path(x['path']).parent.name,P)})
for proj,file in [('hasiddur_hashalem-birnbaum-1949-he','poem_yigdal.xml'),('metsudah_siddur_weekday-davis-1981-he','yigdal.xml')]:db.sync_file(file,proj,P)
resolver=UrnResolver(db)
def state(he=None,en=None,route='morning',translated=True):
 s=LinearData(xml_cache=XMLCache(P),project_priority=[he]if he else[],parallel_projects=[en]if en else[])
 for name,val in [('urn:x-opensiddur:condition:poem:yigdal/second_day_night_printing',route=='night'),('urn:x-opensiddur:condition:poem:yigdal/second_day_morning_printing',route=='morning'),('urn:x-opensiddur:condition:siddur:rosh_hashanah/day_two/morning_translations',translated)]:
  if route!='unknown' or 'morning_translations'in name:s.conditional_settings.append(ConditionalSettingEntry(declare_id='review',fs_type='opensiddur:variant',feature_name=name,value=val,source='init'))
 return s

def render_source(path,route):
 root=E.parse(str(path));out={i:[]for i in range(1,14)};active=None
 def walk(n):
  nonlocal active
  if not isinstance(n.tag,str):return
  if n.tag in[T+'teiHeader',T+'note',T+'head']:return
  if n.tag==T+'milestone'and n.get('unit')=='stanza':
   c=n.get('corresp','');active=int(c.rsplit('/',1)[1])if c.startswith(BASE+'/')else None
  if n.tag==T+'choice':
   opts=n.findall(J+'option')
   if opts:
    selected=[x for x in opts if x.get('corresp','').endswith('/second_day_'+route+'_printing')]
    for x in selected if route!='unknown' else opts:walk(x)
    return
   for a,b in [('sic','corr'),('abbr','expan')]:
    if n.find(T+a)is not None and n.find(T+b)is not None:walk(n.find(T+(b if a=='sic'else a)));return
  if active and n.text:out[active].append(n.text)
  for child in n:
   walk(child)
   if active and child.tail:out[active].append(child.tail)
  if active and n.tag in[T+'l',T+'p',T+'lg']:out[active].append(' ')
 walk(root.getroot());return {k:''.join(v)for k,v in out.items()}
def normalized(s):return ' '.join(s.split())
def lexical(n):
 n=copy.deepcopy(n)
 for x in n.xpath('.//tei:teiHeader|.//tei:note|.//tei:head|.//tei:standOff',namespaces=NS):
  tail=x.tail;parent=x.getparent();prev=x.getprevious();parent.remove(x)
  if tail:
   if prev is not None:prev.tail=(prev.tail or'')+tail
   else:parent.text=(parent.text or'')+tail
 return normalized(''.join(n.itertext()))
# Exact directresolver does not perform ancestorcoarsening. Every endpoint must be its own article.
articles=[];findings=[]
for x in providers:
 routes=['night','morning']if x['project'].startswith('prayerbook_for_the_new_year_second_day-heidenheim')else['morning']
 for route in routes:
  expected=render_source(x['path'],route)
  for i in range(1,14):
   urn=BASE+'/'+str(i);rs=resolver.resolve(urn+'@'+x['project']);assert len(rs)==1,(urn,x,rs);q=rs[0];assert q.file_name==x['file'] and q.urn==urn
   s=state(x['project'],route=route);parts=ExternalCompilerProcessor(q.project,q.file_name,from_start=q.element_path,to_end=q.end_element_path,include_tail_after_end=q.end_includes_tail,linear_data=s,reference_database=db).process();compiled=E.Element('review_range');compiled.extend(copy.deepcopy(parts))
   text=lexical(compiled);want=normalized(expected[i]);ok=''.join(text.split())==''.join(want.split());rec={**x,'article':i,'route':route,'resolution':q.model_dump(),'compiled_text':text,'independent_source_text':want,'same_exact_nonwhitespace':ok,'same_normalized_whitespace':text==want};articles.append(rec)
   fn=O/'compiled'/f'{x["project"]}__{route}__{i:02}.xml';fn.write_bytes(E.tostring(compiled,pretty_print=True));rec['compiled_file']=str(fn);rec['compiled_sha256']=sha(fn)
   if not ok:findings.append({'kind':'article_extent','provider':x['project'],'article':i,'actual':text,'expected':want})
(O/'article_ranges.json').write_text(json.dumps(articles,ensure_ascii=False,indent=2)+'\n');print('ARTICLES',len(articles),'findings',len(findings),flush=True)
# Synthetic spine injected only into the private in-memory XMLCache, not production P.
def compile_spine(he,en,route='morning',translated=True):
 s=state(he,en,route,translated);r=E.parse(str(P/he/next(x['file']for x in providers if x['project']==he)));[setattr(n,'text','urn:x-opensiddur:text:review:yigdal_executable_spine')for n in r.findall('.//'+T+'idno')];body=r.find('.//'+T+'body');body.clear();div=E.SubElement(body,T+'div')
 for i in range(1,14):E.SubElement(div,J+'transclude',target=BASE+'/'+str(i))
 s.xml_cache.cache[(P,he,'__independent_yigdal_spine.xml')]=r
 return ExternalCompilerProcessor(he,'__independent_yigdal_spine.xml',linear_data=s,reference_database=db).process()[0]
he=[x['project']for x in providers if x['language']=='he'];en=[x['project']for x in providers if x['language']=='en'];pairs=[]
for hp in he:
 for ep in en:
  r=compile_spine(hp,ep);fn=O/'compiled'/f'parallel__{hp}__{ep}.xml';fn.write_bytes(E.tostring(r,pretty_print=True));rows=r.xpath('.//p:parallel',namespaces=NS);pairs.append({'he':hp,'en':ep,'parallel_blocks':len(rows),'parallel_items':len(r.xpath('.//p:parallelItem',namespaces=NS)),'file':str(fn),'sha256':sha(fn)})
(O/'parallel_pairs.json').write_text(json.dumps(pairs,indent=2)+'\n');print('PAIRS',len(pairs),[(x['parallel_blocks'],x['parallel_items'])for x in pairs],flush=True)
rhhe='prayerbook_for_the_new_year_second_day-heidenheim-1965-he';rhen='prayerbook_for_the_new_year_second_day-marmorstein-1965-en';routes=[]
for route,trans in [('night',False),('morning',True),('morning',False),('unknown',False),('unknown',True)]:
 r=compile_spine(rhhe,rhen,route,trans);fn=O/'compiled'/f'rh2__{route}__translation_{trans}.xml';fn.write_bytes(E.tostring(r,pretty_print=True));routes.append({'route':route,'translated':trans,'file':str(fn),'sha256':sha(fn),'parallel_blocks':len(r.xpath('.//p:parallel',namespaces=NS)),'english_items':len(r.xpath('.//p:parallelItem[@xml:lang="en"]',namespaces={**NS,'xml':'http://www.w3.org/XML/1998/namespace'})),'lexical':lexical(r)})
(O/'rh2_routes.json').write_text(json.dumps(routes,ensure_ascii=False,indent=2)+'\n')
# Preserved suffixfamilies and parent-only providers are not exactarticleproviders.
families=[]
for x in json.loads((C/'yigdal_refresh_20261215/providers.json').read_text()):
 if any(z['corresp'].startswith(BASE+'_')and not z['corresp'].startswith(BASE+'_daniel/')and z['corresp']!=BASE+'_daniel'for z in x['correspondences']):
  p=P.parent/x['path'];families.append({'path':str(p),'snapshot_sha256':x['sha256'],'current_sha256':sha(p),'unchanged':sha(p)==x['sha256']})
parentonly=[]
for proj in['hasiddur_hashalem-birnbaum-1949-he','metsudah_siddur_weekday-davis-1981-he']:
 parentonly.append({'project':proj,'root_exact':len(resolver.resolve(BASE+'@'+proj)),'article1_exact':len(resolver.resolve(BASE+'/1@'+proj))})
assert all(sha(Path(k))==v for k,v in before.items())
(O/'execution_summary.json').write_text(json.dumps({'status':'REVIEW_EXECUTED_ADJUDICATION_REQUIRED','model':'Independent Codex child inherited runtime','private_db':str(O/'reference.db'),'private_db_no_R_shared_access':True,'sync':sync,'providers':providers,'article_count':len(articles),'article_findings':findings,'parallel_pairs':pairs,'rh2_routes':routes,'suffix_families':families,'parent_only_exact_probe':parentonly},ensure_ascii=False,indent=2)+'\n');db.close() if hasattr(db,'close')else None
print('DONE',len(findings),flush=True)
