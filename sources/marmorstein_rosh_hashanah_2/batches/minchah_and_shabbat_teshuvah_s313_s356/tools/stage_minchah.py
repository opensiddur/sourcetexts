"""Produce a review-only Day Two Minḥah integration; no worktree writes."""
from pathlib import Path
from lxml import etree as E
from copy import deepcopy
from shutil import copytree
import json,re

W=Path(__file__).parent
Q=Path('/home/efeins/.codex/worktrees/marmorstein-day-two-projects/master')
P=Path('/home/efeins/.codex/worktrees/marmorstein-day-two-processor/master')
O=W/'staging'
X=O/'project'
lang_he='prayerbook_for_the_new_year_second_day-heidenheim-1965-he'
lang_en='prayerbook_for_the_new_year_second_day-marmorstein-1965-en'
donor='prayerbook_for_the_new_year-heidenheim-1965-he'
ep='machzor_expanded-opensiddur-he'
if not X.exists():
 copytree(Q/'project',X)
 copytree(Q/'settings',O/'settings')
TEI='http://www.tei-c.org/ns/1.0'
J='http://jewishliturgy.org/ns/jlptei/2'
L='http://www.w3.org/XML/1998/namespace'
names={'tei':TEI,'j':J,'xml':L}
u='urn:x-opensiddur:text:'
rh=u+'siddur:rosh_hashanah/'
e2=u+'siddur:machzor_expanded/rosh_hashanah/day_two/minchah'
m2=rh+'day_two/minchah'
base='https://archive.org/download/mahzor-lyom-sheni-shel-rosh-hashanah-day-two-jenny-marmorstein-1965/page/'
context={}
def child(e,tag,text=None,*,ns=TEI,**kw):
 z=E.SubElement(e,f'{{{ns}}}{tag}',{k:str(v) for k,v in kw.items()})
 if text is not None:z.text=text
 return z
def lang(e,value):
 e.set(f'{{{L}}}lang',value); return e
def id_(e,value):
 e.set(f'{{{L}}}id',value); return e
def pmark(e,scan,at_start=False):
 z=E.Element(f'{{{TEI}}}pb',ed='1965',n=str(scan-159),facs=base+f'n{scan-1}.jpg')
 if at_start:e.insert(0,z)
 else:e.append(z)
 return z
def trans(e,target,project=None):
 return child(e,'transclude',ns=J,type='external',target=target+('@'+project if project else ''))
def tree(project,stem):
 return E.parse(str(Q/'project'/project/(stem+'.xml'))).getroot()
def body(root):
 return root.find('tei:text/tei:body',names)
def xpath(root,select):
 return root.xpath(select,namespaces=names)
def out(root,proj,stem):
 E.indent(root)
 path=X/proj/(stem+'.xml')
 path.write_bytes(E.tostring(root,encoding='UTF-8',xml_declaration=True,pretty_print=True))
 return str(path.relative_to(X))
def define(urn,label,ref=()):
 context[urn]={'urn':urn,'status':'context','label_en':label,
               'note':'Heidenheim–Marmorstein volume-two documentary or expanded service occurrence.',
               **({'references':list(ref)} if ref else {})}
def header(proj,title,urn,first=None,last=None):
 f=tree(lang_he,'musaf_half_kaddish')
 H=f.find('tei:teiHeader',names); xpath(H,'.//tei:title')[0].text=title
 xpath(H,'.//tei:idno[@type="urn"]')[0].text=urn+'@'+proj
 ptr=xpath(H,'.//tei:ptr[contains(@target,"index")]')[0];ptr.set('target','/'+proj+'/index#'+('project_source_bibl' if proj==ep else 'day_two_source_bibl'))
 sc=xpath(H,'.//tei:biblScope[@unit="pages"]')[0]
 if first is None:sc.getparent().remove(sc)
 else:sc.attrib.update({'from':str(first),'to':str(last or first)})
 for n in list(f):
  if n is not H:f.remove(n)
 lang(f,'en' if proj==lang_en else 'he')
 t=child(f,'text');b=child(t,'body')
 return f,b
def condition(parent,key,rules,he=None,en=None,negate=False):
 c=id_(child(parent,'conditional',ns=J),key)
 if negate:b=child(c,'none',ns=J)
 elif len(rules)>1:b=child(c,'all',ns=J)
 else:b=c
 for feature,key_name,value in rules:
  fs=child(b,'fs',type='opensiddur:'+feature); f=child(fs,'f',name=key_name)
  kind=('binary' if isinstance(value,bool) else 'numeric' if isinstance(value,int) else 'string')
  if kind=='string':child(f,kind,str(value))
  else:child(f,kind,value=str(value).lower())
 if he or en:
  n=child(c,'note',type='instruction')
  if he:lang(child(n,'seg',he),'he')
  if he and en:n[-1].tail=' '
  if en:lang(child(n,'seg',en),'en')
  c.insert(0,n)
 return c
def close(parent,key):
 child(parent,'endConditional',ns=J,target='#'+key)
def declare(parent,key,feature,val):
 d=id_(child(parent,'declare',ns=J),key)
 fs=child(d,'fs',type='opensiddur:'+feature)
 for k,v in val.items():
  f=child(fs,'f',name=k)
  child(f,'binary' if isinstance(v,bool) else 'numeric',value=str(v).lower())
def end(parent,key):
 child(parent,'endDeclare',ns=J,target='#'+key)
def heading(e,he,en=None):
 b=child(e,'head')
 if en:
  lang(child(b,'foreign',he),'he').tail=' '
  # Long bilingual titles need two coherent visual lines in an RTL stream.
  import unicodedata
  if sum(not unicodedata.combining(c) for c in he+en)>44:child(b,'lb')
  lang(child(b,'foreign',en),'en')
 else:b.text=he
 return b
def append_mixed_english(e,value):
 # An explicit inline language run is needed for LuaTeX bidi; an English
 # paragraph may contain printed Hebrew names without transliterating them.
 hebrew=r'[א-תװ-ײ][֑-ׇא-תװ-״]*'
 def tail(t):
  if len(e):e[-1].tail=(e[-1].tail or '')+t
  else:e.text=(e.text or '')+t
 index=0
 for run in re.finditer(hebrew+r'(?: '+hebrew+r')*',value):
  tail(value[index:run.start()])
  lang(child(e,'foreign',run.group()),'he')
  index=run.end()
 tail(value[index:])
def direction(e,text,language='he',type_='instruction'):
 n=lang(child(e,'note',type=type_),language)
 if language=='en':append_mixed_english(n,text)
 else:n.text=text
 return n
def page_pointer(n,lead,target,endtext):
 span=child(n,'seg',lead,type='optional-page-reference')
 child(span,'ref',type='page',target=target+'@'+lang_he).tail=endtext
 return span

def remap_minhah(stem,numbers):
 a=tree(donor,stem)
 h=a.find('tei:teiHeader',names)
 for e in xpath(h,'.//tei:edition'):
  if e.text:e.text=e.text.replace('sources/marmorstein_rosh_hashanah_1/','sources/marmorstein_rosh_hashanah_2/')
 for t in xpath(h,'.//tei:ptr'):
  t.set('target',t.get('target').replace('/'+donor+'/', '/'+lang_he+'/').replace('#project_source_bibl','#day_two_source_bibl'))
 for i in xpath(h,'.//tei:idno[@type="urn"]'):
  i.text=i.text.replace('@'+donor,'@'+lang_he)
 for s in xpath(h,'.//tei:biblScope[@unit="pages"]'):
  for attr in ('from','to'):
   if (n:=s.get(attr)) and n in numbers:s.set(attr,str(numbers[n]-159))
 for e in a.iter():
  facs=e.get('facs')
  if facs and 'day-one' in facs:
   m=re.search(r'/n(\d+)\.jpg',facs)
   if m:
    from_day1=str(int(m[1])-169)
    e.set('facs',base+f'n{numbers[from_day1]-1}.jpg')
    if e.get('n') in numbers:e.set('n',str(numbers[e.get('n')]-159))
 d=xpath(a,'./tei:text/tei:body/tei:div')[0]
 if not any(k.tag==f'{{{TEI}}}pb' for k in d):pmark(d,min(numbers.values()),True)
 return a,d.get('corresp')

produced=[]
local={}
for stem,numbers in [
 ('rh_minchah_ashrei',{'153':313}),
 ('rh_minchah_uva_letziyyon',{'154':314,'155':315}),
 ('rh_minchah_kaddish_preface',{'155':315}),
 ('rh_minchah_half_kaddish',{'155':315}),
]:
 xml, urn=remap_minhah(stem,numbers)
 produced.append(out(xml,lang_he,stem))
 local[stem]=urn
first='תְּפִלַּת מִנְחָה לְיוֹם שֵׁנִי שֶׁל רֹאשׁ הַשָּׁנָה'
f,b=header(lang_he,first,m2,154,156)
d=child(b,'div',corresp=m2)
heading(d,first);pmark(d,313)
for s in ('rh_minchah_ashrei','rh_minchah_uva_letziyyon'):trans(d,local[s],lang_he)
direction(d,'The Reader says half Kaddish.','en')
for s in ('rh_minchah_kaddish_preface','rh_minchah_half_kaddish'):trans(d,local[s],lang_he)
aft=xpath(tree(lang_he,'shacharit_adonai_sefatai'),'./tei:text/tei:body/tei:div')[0].get('corresp')
avinu=u+'prayer:avinu_malkenu'
n=direction(d,'Then the congregation says the תפלה','en')
page_pointer(n,' page ',aft,'')
append_mixed_english(n,'. The reader repeats the תפלה aloud together with the קדשה. It is followed by אבינו מלכנו (but not on Friday)')
page_pointer(n,' on page ',avinu,'')
append_mixed_english(n,', קדיש תתקבל, עלינו and קדיש יתום.')
direction(d,'לערבית מוצאי ר״ה מבדילים בתפלה ועל הכוס כבשאר מי״ט. ואם הוא שבת מתפללים כבשארי שבתות, ואומרים בברכה מעין שבע המלך הקדוש.')
define(m2,'Rosh ha-Shanah Day Two afternoon prayer')
produced.append(out(f,lang_he,'second_day_minchah'))
index=tree(lang_he,'index');div=xpath(index,'./tei:text/tei:body/tei:div')[0]
trans(div,m2,lang_he);produced.append(out(index,lang_he,'index'))
# This volume's direction uses the same pointed Amidah sequence as the day-one
# Minḥah template, but the canonical transclusions select day-two first at build
# time; no morning yotzer or piyyutim are imported into the afternoon.
from yaml import safe_load,safe_dump
old=tree(ep,'index')
f,b=header(ep,'Second-day afternoon prayer',e2)
d=child(b,'div',corresp=e2)
lang(heading(d,first),'he')
lang(heading(d,'Second-day afternoon prayer'),'en')
define(e2,'Expanded Rosh ha-Shanah Day Two afternoon prayer')
for s in ('rh_minchah_ashrei','rh_minchah_uva_letziyyon'):trans(d,local[s])
condition(d,'rh2_minha_half_qaddish',[('quorum','minyan',True)])
direction(d,'The reader says half Kaddish.','en')
for s in ('rh_minchah_kaddish_preface','rh_minchah_half_kaddish'):trans(d,local[s])
close(d,'rh2_minha_half_qaddish')
def earlier(key):
 a=deepcopy(xpath(old,f'//*[@xml:id="section_rh_minchah_{key}"]')[0])
 for z in a.iter():
  for att,v in list(z.attrib.items()):
   if 'section_rh_minchah_' in v:z.set(att,v.replace('section_rh_minchah_','rh2_minha_'))
 d.append(a)
for part in ('silent_amidah','repeated_amidah'):earlier(part)
# The printed p. 43 repetition direction has no Day Two Modim response
# of its own. Preserve the compatible holiday witness chosen before the
# separate Shabbat Teshuvah canonical provider was added.
for modim in xpath(d,'.//j:transclude[@target="urn:x-opensiddur:text:prayer:amidah/hodaah/modim_derabbanan"]'):
 modim.set('target',modim.get('target')+'@'+donor)
condition(d,'rh2_minha_avinu_not_friday',[('day-of-week','hebrew-day',6)],he='לא ביום ששי',en='Not on Friday',negate=True)
trans(d,avinu)
close(d,'rh2_minha_avinu_not_friday')
earlier('full_kaddish')
trans(d,u+'siddur:chol/shacharit/conclusion/aleinu')
earlier('mourner_kaddish')
mourner=d[-1]
for speaker in xpath(mourner,'.//tei:note[@corresp="urn:x-opensiddur:instruction:role/reader"]'):
 speaker.attrib.pop('corresp')
 speaker.text='אבלים'
direction(d,'לערבית מוצאי ר״ה מבדילים בתפלה ועל הכוס כבשאר מי״ט. ואם הוא שבת מתפללים כבשארי שבתות, ואומרים בברכה מעין שבע המלך הקדוש.')
produced.append(out(f,ep,'second_day_afternoon'))
y=safe_load((Q/'settings'/ep/'second_day_morning.yaml').read_text())
y['book'].update(file_name='second_day_afternoon.xml',title='Prayerbook for the New Year — second-day afternoon prayer')
y['declarations'].pop('opensiddur:variant',None)
y['declarations']['opensiddur:service-time'].update(shaharit=False,minha=True)
y['description']='Expanded Day Two Minḥah with the printed page directions realized inline.'
(O/'settings'/ep/'second_day_afternoon.yaml').write_text(safe_dump(y,allow_unicode=True,sort_keys=False))
(W/'minchah_staged_manifest.json').write_text(json.dumps({'status':'draft_unaccepted','files':produced,'registry':context},ensure_ascii=False,indent=2)+'\n')
