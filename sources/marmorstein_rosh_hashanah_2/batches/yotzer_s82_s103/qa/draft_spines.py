"""Build non-production structure preflight from the initial paired witnesses."""
from pathlib import Path
import json
from lxml import etree
from opensiddur.importer.marmorstein_rosh_hashanah_2 import PROJECTS, EXPANDED
from opensiddur.importer.marmorstein_rosh_hashanah_2.morning_witnesses import witness_document
from opensiddur.importer.scan.authoring import TEI, XML, element, write_documents, conditional_scope
from opensiddur.importer.util.validation import validate
r=Path('/tmp/day2-yotzer-review')
p=Path('/home/efeins/.codex/worktrees/marmorstein-day-two-projects/master/project')
s=Path('/home/efeins/.codex/worktrees/marmorstein-day-two-sources/master/sources/marmorstein_rosh_hashanah_2/batches/yotzer_s82_s103')
T='{'+TEI+'}'
plan=json.loads((s/'sequence_review_plan.json').read_text())
unit_map={}
for n in ('start','middle','shema','poems'):
 for u in json.loads((r/f'draft_{n}_recipe.json').read_text())['units']:unit_map[u['stem']]=u
u=json.loads((r/'draft_ahavah_recipe.json').read_text());unit_map[u['stem']]=u
el_name='shacharit_el_melekh_neeman'
canonical='urn:x-opensiddur:text:prayer:shema/el_melekh_neeman'
el_urn='urn:x-opensiddur:text:siddur:rosh_hashanah/day_two/shacharit/el_melekh_neeman'
el={'stem':el_name,'title':{'he':'אֵל מֶֽלֶךְ נֶאֱמָן'},'urn':el_urn,'languages':{'he':[{'paragraph':1,'source':canonical,'fragments':[{'scan':'s94','printed_page':'40','page_start':True,'text':'אֵל מֶֽלֶךְ נֶאֱמָן:'}]}]}}
unit_map[el_name]=el
order=plan['placements'][1]['ordered_stems']
order[order.index('el_melekh_neeman (morning occurrence, candidate)')]=el_name
boundary={
'yotzer_opening':('second_day_yotzer_and_shema','ברכות קריאת שמע','Blessings of the Shema'),
'shacharit_adonai_sefatai':('second_day_silent_amidah','תפילת העמידה בלחש','Silent Amidah'),
}
def load(slug,f):return etree.parse(str(p/slug/f)).getroot()
def one(root,q):
 selected=root.xpath(q);assert len(selected)==1,(q,len(selected));return selected[0]
def ident(n,id):n.set(XML+'id',id);return n
def call(parent,stem,slug=None):
 u=unit_map[stem]
 t=u.get('start',u['urn'])
 if u.get('end'):t+='-'+u['end']
 if slug:t+='@'+slug
 return element(parent,'j:transclude',type='external',target=t)
def rubric(parent,t,l,scan):
 f=f'https://archive.org/download/mahzor-lyom-sheni-shel-rosh-hashanah-day-two-jenny-marmorstein-1965/page/n{scan-1}.jpg'
 x=element(parent,'note',t,type='instruction',facs=f);x.set(XML+'lang',l)
def compose(parent,*,slug=None,lang=None):
 current=parent
 expanded=slug is None
 for stem in order:
  if expanded and stem in boundary:
   id,he,en=boundary[stem]
   current=ident(element(parent,'div'),id)
   for l,t in [('he',he),('en',en)]:
    h=element(current,'head',t,resp='urn:x-opensiddur:contributor:opensiddur.org/codex')
    h.set(XML+'lang',l)
  if stem=='morning_numbers_14_17':
   conditional_scope(current,'second_day_shacharit_quorum',True,fs_type='opensiddur:quorum',feature='minyan')
   if expanded or lang=='he':rubric(current,'The Reader says half Kaddish.','en',82)
   if expanded or lang=='en':rubric(current,'The reader recites half Kaddish.','en',83)
  if stem==el_name:
   if lang=='en':continue
   conditional=conditional_scope(current,'second_day_shema_individual',False,fs_type='opensiddur:quorum',feature='minyan')
   rubric(conditional,'יחיד אומר','he',94)
   note=conditional[-1]
   conditional.remove(note)
   conditional.insert(0,note)
   call(current,stem,slug)
   element(current,'j:endConditional',target='#second_day_shema_individual')
   continue
  if stem=='shacharit_barukh_shem' and lang!='en':
   rubric(current,'בלחש','he',94)
  if stem=='emet_veyatziv' and lang!='en':
   rubric(current,'יש לצרף אלהיכם לאמת, אכן יתן רוח מעט שלא יבולע הא׳.','he',98)
  call(current,stem,slug)
  if stem=='morning_barekhu':element(current,'j:endConditional',target='#second_day_shacharit_quorum')
out=r/'draft_spine'
docs=[(out/PROJECTS['he']/(el_name+'.xml'),witness_document(el,'he'))]
for l,slug in PROJECTS.items():
 pes=load(slug,'pesuqei_service.xml')
 sect=one(pes,'//*[local-name()="div" and @corresp="urn:x-opensiddur:text:siddur:rosh_hashanah/day_two/shacharit/pesuqei_dezimrah"]')
 call(sect,'yishtabbach',slug)
 docs.append((out/slug/'pesuqei_service.xml',pes))
 service=load(slug,'morning_prayers_service.xml')
 sew=one(service,'//*[@xml:id="morning_blessings"]')
 compose(sew,slug=slug,lang=l)
 docs.append((out/slug/'morning_prayers_service.xml',service))
expanded=load(EXPANDED,'second_day_morning.xml')
pes=one(expanded,'//*[@xml:id="second_day_pesuqei_dezimrah"]')
base=one(expanded,'//*[@xml:id="morning_blessings"]')
assert pes.getparent() is base
call(pes,'yishtabbach')
compose(base)
docs.append((out/EXPANDED/'second_day_morning.xml',expanded))
for path in write_documents(docs,validator=validate):print(path)
(r/'draft_spine_recipe.json').write_text(json.dumps({'status':'preflight_pending_source_and_ritual_audit','el_melekh_neeman':el,'order':order,'notes':['No production writes.','Barchu concurrent role placement and Ofan condition still require their own audit.','The shorter scan 94 Hebrew printing is a morning occurrence of the existing canonical prayer, with different pointing and unique facsimile. The earlier night witness must stay unchanged.','Headings in the shared expanded spine are editorial. Documentary files retain source order and no invented headings.']},indent=2,ensure_ascii=False)+'\n')
