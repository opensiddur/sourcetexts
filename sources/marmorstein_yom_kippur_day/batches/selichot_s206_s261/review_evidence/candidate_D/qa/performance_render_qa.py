"""Independent actual reprise targets and new Bible book-name QA, private SQLite."""
from pathlib import Path
import json,tempfile,hashlib,re,unicodedata,logging
from copy import deepcopy
from lxml import etree as E
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.urn import UrnResolver
from opensiddur.exporter.linear import LinearData,ErrorReading,ConditionalSettingEntry
from opensiddur.exporter.cache import XMLCache
from opensiddur.exporter.settings import load_default_settings
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
logging.disable(logging.WARNING)
Q=Path(__file__).parent;B=Q.parent;S=B/'staged/project';R=json.loads((B/'evidence/recipe_draft.json').read_text());T='{http://www.tei-c.org/ns/1.0}';J='{http://jewishliturgy.org/ns/jlptei/2}';NS={'t':T[1:-1]};units={u['stem']:u for u in R['units']};report={'status':'running','errors':[],'reprises':[],'Bible_books':[]};norm=lambda s:re.sub(r'\s+([.,:;!?])',r'\1',re.sub(r'\s+',' ',unicodedata.normalize('NFKD',s)).strip())
def words(n):
 n=deepcopy(n)
 for x in n.xpath('.//t:teiHeader|.//t:standOff|.//t:note|.//t:head|.//t:fs',namespaces=NS):
  p=x.getparent();prev=x.getprevious();tail=x.tail or '';p.remove(x)
  if prev is None:p.text=(p.text or '')+tail
  else:prev.tail=(prev.tail or '')+tail
 return norm(''.join(n.itertext()))
manifest=json.loads((B/'frozen_xml_manifest.json').read_text())['files'];docs={};projs={}
with tempfile.TemporaryDirectory(prefix='D-reprise-private-') as temp:
 with ReferenceDatabase(Path(temp)/'private.sqlite') as db:
  for f in manifest:
   rel=f['path'];project,name=rel.split('/',1);path=S/rel;db.index_file(path,project,name);docs[(project,name)]=E.parse(str(path)).getroot()
  resolver=UrnResolver(db)
  for lang in ['he','en']:
   project=next(p for p,n in docs if p.endswith('-'+lang));service=docs[(project,'selichot_opening_service.xml')];refs=[n for n in service.iter(T+'ref') if '/reprises/' in n.get('target','')];projs[lang]=project
   for n in refs:
    m=resolver.resolve(n.get('target'))
    if len(m)!=1:report['errors'].append({'kind':'cue_target_count','target':n.get('target'),'count':len(m)})
   for c in R['documentary_cycles']:
    (m,)=resolver.resolve(c['corresp']+'@'+project);state=load_default_settings(project,m.file_name,linear_data=LinearData(xml_cache=XMLCache(S),error_reading=ErrorReading.PRINTED),project_directory=S);out=E.Element('out');out.extend(ExternalCompilerProcessor(project,m.file_name,m.element_path,m.end_element_path or m.element_path,include_tail_after_end=m.end_includes_tail,linear_data=state,reference_database=db).process());expected=[]
    for key in c['keys']:
     for item in R['order']:
      if item['key']!=key:continue
      for rr in item['ranges']:
       for part in rr['parts']:
        if lang not in part['witnesses'] or c.get('parts') and part['target'] not in c['parts']:continue
        take=False
        for seg in units[key]['languages'][lang]:
         if seg.get('corresp'):take=seg['corresp']==part['target']
         if not take:continue
         for f in seg['fragments']:
          text=f['text'];text=text.removeprefix('(').removesuffix(')') if seg.get('marked') else text;expected.append(text)
    want=norm(' '.join(expected));actual=words(out);ok=actual==want
    if not ok:report['errors'].append({'kind':'reprise_words','lang':lang,'identity':c['corresp'],'expected':want,'actual':actual})
    report['reprises'].append({'lang':lang,'identity':c['corresp'],'words_exact':ok,'referring_cues':sum(n.get('target').split('@')[0]==c['corresp'] for n in refs)})
  report['book_role_label_counts']=[]
  for lang,project in projs.items():
   service_id='urn:x-opensiddur:text:siddur:yom_kippur/daytime/shacharit/selichot_opening';(m,)=resolver.resolve(service_id+'@'+project);state=load_default_settings(project,m.file_name,linear_data=LinearData(xml_cache=XMLCache(S),error_reading=ErrorReading.PRINTED),project_directory=S)
   for ft,key in [('opensiddur:holiday-aggregate','shabbat'),('opensiddur:rite','frankfurt_am_main'),('opensiddur:variant','urn:x-opensiddur:condition:siddur:yom_kippur/daytime/full_selichot'),('opensiddur:override','brit-milah')]:state.conditional_settings.append(ConditionalSettingEntry(declare_id='book_label_qa',fs_type=ft,feature_name=key,value=True,source='init'))
   out=E.Element('out');out.extend(ExternalCompilerProcessor(project,m.file_name,m.element_path,m.end_element_path or m.element_path,include_tail_after_end=m.end_includes_tail,linear_data=state,reference_database=db).process());notes=out.xpath('.//t:note[starts-with(@corresp,"urn:x-opensiddur:instruction:role/")]',namespaces=NS);want=sum(s['language']==lang for s in R['source_performance_labels']);ok=len(notes)==want;report['book_role_label_counts'].append({'lang':lang,'expected':want,'actual':len(notes),'pass':ok})
   if not ok:report['errors'].append({'kind':'book_role_label_count','lang':lang,'expected':want,'actual':len(notes)})
  wlc=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project/tanakh-wlc-he');names={p.stem for p in wlc.glob('*.xml')};newnames={u['stem']+'.xml' for u in R['units']}|{x['stem']+'.xml' for x in R.get('canonical_verse_projections',[])};books=set()
  for (project,name),doc in docs.items():
   if name not in newnames:continue
   for value in doc.xpath('//@source|//@corresp'):
    for match in re.finditer(r'urn:x-opensiddur:text:bible:([^/\s]+)',value):books.add(match[1])
  for book in sorted(books):
   ok=book in names;report['Bible_books'].append({'book':book,'actual_WLC_file_exists':ok})
   if not ok:report['errors'].append({'kind':'non_WLC_book_name','book':book})
report['status']='pass_reprise_and_book_name_QA' if not report['errors'] else 'changes_required';report['script_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest();report['manifest_sha256']=hashlib.sha256((B/'frozen_xml_manifest.json').read_bytes()).hexdigest();(Q/'performance_render_qa_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':report['status'],'errors':report['errors'],'reprises':len(report['reprises']),'books':len(report['Bible_books'])},ensure_ascii=False))
