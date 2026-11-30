"""Generate the Shabbat Teshuvah source candidate in staging only."""
from stage_minchah import *
from collate_readings import read,flattened,text,clear_markups,blocktype
from collections import defaultdict
import unicodedata

readings={}
inv={i['scan_page']:i for i in json.loads((W/'inventory_candidate.json').read_bytes())}
sh=u+'siddur:shabbat/shacharit/shuvah'
shx=u+'siddur:machzor_expanded/shabbat_shuvah'
ms=u+'siddur:shabbat/musaf/shuvah'
mn=u+'siddur:shabbat/minchah/shuvah'
catalog={}
warnings=[]
bindings={}
for n in range(316,357):
 for reader in ('blind','astra_blind','primary_assist'):
  if (r:=read(n,reader)) is not None:
   readings[(reader,n)]=flattened(r)
folio=lambda s:inv[s]['printed_page']
def data(n,i,reader='p'):
 reader={'b':'blind','a':'astra_blind','p':'primary_assist'}.get(reader,reader)
 b=readings[(reader,n)][i]
 return b
def line(n,i,reader='p',sub=None):
 b=data(n,i,reader)
 s=clear_markups(text(b))
 if sub is not None:s=sub(s)
 assert s and not s.startswith('['),(n,i,s)
 return n,s
def marker(e,unit,corresp=None,n=None):
 attrs={'unit':unit}
 if corresp:attrs['corresp']=corresp
 if n is not None:attrs['n']=str(n)
 return child(e,'milestone',**attrs)
def clear_head(e):
 for k in xpath(e,'./tei:head'):e.remove(k)
def prov(e,scan,front=False):
 z=E.Element(f'{{{TEI}}}pb',ed='1965',n=folio(scan),facs=base+f'n{scan-1}.jpg')
 if front:
  z.tail=e.text;e.text=None;e.insert(0,z)
 else:e.append(z)
 return z
def lit(e,s,language=None):
 if language:
  e=lang(child(e,'seg'),language)
 if '‘blessed’,.and' in s:
  e.text, tail=s.split('‘blessed’,.and',1)
  c=child(e,'choice');child(c,'sic','‘blessed’,.');child(c,'corr','‘blessed’,')
  c.tail=' and'+tail
  return e
 if s.startswith('Ture and firm'):
  c=child(e,'choice');child(c,'sic','Ture');child(c,'corr','True')
  c.tail=s[4:]
  return e
 if not s:return e
 # Match the printed semantic Name, not a bare substring of ordinary words.
 marks=r'[֑-ׇֽֿׁׂׅׄ͏]*'
 letters=r'א-תײ'
 prefix=r'(?:[וכלמשב]'+marks+r'){0,2}'
 name=r'(?:י'+marks+'ה'+marks+'ו'+marks+'ה'+marks+'|י'+marks+'י'+marks+'|ײ'+marks+')'
 matches=list(re.finditer(r'(?<!['+letters+marks[1:-2]+'])'+prefix+'(?P<name>'+name+r')(?!['+letters+'])',s))
 if not matches:e.text=s;return e
 e.text=s[:matches[0].start('name')]
 for i,m in enumerate(matches):
  c=child(e,'divineName',m.group('name'),ns=J)
  c.tail=s[m.end('name'):matches[i+1].start('name') if i+1<len(matches) else len(s)]
 return e

def append_literal(container,fragment):
 item=E.Element('scratch')
 lit(item,fragment)
 if len(container):container[-1].tail=(container[-1].tail or '')+(item.text or '')
 else:container.text=(container.text or '')+(item.text or '')
 for child_ in list(item):container.append(child_)

def q(e,canon,s,discr):
 ns=canon.split(':')[-1].split('/')
 assert len(ns)==3,canon
 b,c,v=ns
 uri=discr+'/quotation/'+b+'/'+c+'_v'+v
 d=child(e,'seg',type='quotation',source=canon)
 marker(d,'chapter',uri,c)
 vs=marker(d,'verse',uri+'/'+v,v);append_literal(d,s)
 marker(d,'verse');marker(d,'chapter')
 define(uri,'Quotation chapter for '+canon,(canon.rsplit('/',1)[0],))
 define(uri+'/'+v,'Bounded biblical source quotation',(canon,))
 return d

def note(s,language='he',kind='instruction'):
 return ('note',s,language,kind)
def quote(s,reference):
 return ('quote',s,u+'bible:'+reference)
def cite(s,ref):
 return ('cite',s,u+'bible:'+ref)
def mar(s):
 return ('role',s)
roleforms={'קו״ח':('reader_and_congregation','קהל וחזן'),'ח׳':('reader','חזן'),
           'ש״ץ':('reader','שליח ציבור'),'לחזן':('reader',None),'ק׳':('congregation','קהל'),'חזן':('reader','חזן')}
def record(parent,row,rid,data_):
 # Each row has one or more source-bound fragments; the row milestone belongs
 # to the text meaning rather than to the physical scan boundary.
 p=None; last_scan=None
 for x in data_:
  if not x:continue
  scan,item=x
  if isinstance(item,tuple) and item[0]=='note':
   n=direction(parent,item[1],item[2],type_=item[3])
   if scan==318 and item[3]=='description' and 'דרשי ה׳' in item[1]:
    n.text, tail=item[1].split('דרשי',1)
    ch=child(n,'choice');child(ch,'sic','דרשי');child(ch,'corr','דרשו');ch.tail=tail
   prov(n,scan,True);continue
  if isinstance(item,tuple) and item[0]=='role':
   f=item[1].replace('"','״').replace("'",'׳')
   kind,exp=roleforms.get(f,(None,None))
   n=direction(parent,'','he',type_='description')
   prov(n,scan)
   if kind:
    n.set('corresp','urn:x-opensiddur:instruction:role/'+kind)
    if exp and f!=exp:
     c=child(n,'choice');child(c,'abbr',f);child(c,'expan',exp)
    else:n[-1].tail=f
   else:n[-1].tail=f
   continue
  if isinstance(item,tuple) and item[0]=='cite':
   n=child(parent,'note',type='citation')
   prov(n,scan);child(n,'ref',item[1],target=item[2]);continue
  if p is None:
   p=child(parent,'p')
   if rid:marker(p,'prayer-part',rid)
  if last_scan!=scan:prov(p,scan)
  last_scan=scan
  if isinstance(item,tuple):
   if item[0]=='stanza':
    marker(p,'stanza',item[2])
    lit(child(p,'seg'),item[1])
   else:
    assert item[0]=='quote',item
    q(p,item[2],item[1],(rid or row)+'/s'+str(scan))
  else:
   lit(child(p,'seg'),item)
  p[-1].tail='' if (item[1] if isinstance(item,tuple) else item).endswith('־') else ' '
 if p is not None and xpath(p,'./tei:milestone[@unit="stanza"]'):marker(p,'stanza')
 if p is not None and rid:marker(p,'prayer-part')

def build(slug,he_title,en_title,rows,*,root=sh,refs=(),show_heading=False):
 file_kind=root.split('/')[-2]
 if root.endswith('/torah'):file_kind='torah'
 root=root+'/'+slug
 define(root,en_title,refs)
 seen={'he':False,'en':False}
 def alignable(data):
  return any(not isinstance(item,tuple) or item[0] in ('quote','stanza') for _,item in data)
 for i,row in enumerate(rows,1):
  if all(alignable(row.get(a,[])) for a in seen):
   define(root+f'/part_{i}',en_title+f' — alignment paragraph {i}')
 for idioma,proj in [('he',lang_he),('en',lang_en)]:
  pages=[p for row in rows for p,_ in row.get(idioma,[])]
  if not pages:continue
  h,b=header(proj,he_title if idioma=='he' else en_title,root,folio(min(pages)),folio(max(pages)))
  z=child(b,'div',corresp=root)
  z.set('facs',base+f'n{min(pages)-1}.jpg')
  if len(refs)==1:z.set('source',refs[0])
  if show_heading:heading(z,he_title if idioma=='he' else en_title)
  for i,row in enumerate(rows,1):
   rid=root+f'/part_{i}' if all(alignable(row.get(a,[])) for a in seen) else None
   record(z,root,rid,row.get(idioma,[]))
  catalog.setdefault(root,{})[idioma]=str(out(h,proj,'shuvah_'+file_kind+'_'+slug))
  seen[idioma]=True
  bindings[root]=[n for n in sorted(set(x for row in rows for seq in row.values() for x,_ in seq))]
 return root
def row(h=None,e=None):
 if isinstance(h,tuple):h=[h]
 if isinstance(e,tuple):e=[e]
 return {'he':h or [],'en':e or []}
def r(n,i,reference=None,reader='p',transform=None):
 l=line(n,i,reader,transform)
 return l if not reference else (l[0],quote(l[1],reference))
def u0(s):return u+'prayer:'+s
def discard_cues(z):
 return re.sub(r'^[\u0590-\u05ff][\u0590-\u05ff\s]*\s+(?=[A-Z‘])','',z)
def clean_english(n,i,reader='p',transform=None):
 def fix(s):
  s=discard_cues(' '.join(s.split()))
  for a,b in [('great-ness','greatness'),('crea- tures','creatures'),('ex- tended','extended'),('abun- dantly','abundantly'),('up- right','upright'),('upright- ness','uprightness'),('genera- tions','generations'),('upright- ness','uprightness'),('exul- tation','exultation')]:
   s=s.replace(a,b)
  return transform(s) if transform else s
 return r(n,i,reader=reader,transform=fix)

morning=[]
add=lambda slug,h,en,rows,**k: morning.append(build(slug,h,en,rows,**k))
add('morn_open','שַׁחֲרִית לְשַׁבַּת תְּשׁוּבָה','Morning Prayer for Sabbath Teshuvah',[
 row((316,note('מאַן בעטעט דאַ: מאָרגענגעבעט ביז שׁוֹכֵן עַד אונד בעגיננט דאַנן היער.',language='de-Hebr')),
     (317,note('The Sabbath morning prayer continues as usual until שוכן עד','en'))),
 row([r(316,1),r(316,2)],clean_english(317,1)),
 row(r(316,3),clean_english(317,2)),
 row(r(316,4),clean_english(317,3)),
 row((316,note('הש״ץ אומר חצי קדיש.'))),
],refs=(u0('shokhen_ad'),u0('yishtabbach')))
add('barekhu','ברכו','Barekhu',[
 row((316,note('פֿאָרבעטער:',language='de-Hebr',kind='description')),(317,note('Reader:','en','description'))),
 row(r(316,8),clean_english(317,5)),
 row((316,mar('קו״ח')),(317,note('Congregation:','en','description'))),
 row(r(316,10),clean_english(317,7,transform=lambda s:s.split('Blessed art Thou')[0].strip())),
],refs=(u0('barekhu'),))
bk_supp=build('barekhu_yitbarakh','יתברך','Congregational Yitbarakh',[
 row((316,note('געמיינדע:',language='de-Hebr',kind='description')),(317,note('Congregation:','en','description'))),
 row([r(316,i) for i in (12,13,14)],clean_english(317,9)),
],refs=(u0('barekhu/yitbarakh'),))
morning.append(bk_supp)
add('yotzer_opening','יוצר אור','Yotzer Or',[
 row(r(316,11),clean_english(317,7,transform=lambda s:'Blessed art Thou'+s.split('Blessed art Thou')[1])),
],refs=(u0('yotzer_or/opening'),))
or_olam_rows={(318,3):1,(318,5):2,(318,6):3,(318,7):4,(318,8):5,
              (320,3):5,(320,4):6,(320,5):7,(320,6):8}
or_olam_review=json.loads((W/'or_olam_independent_collation.json').read_bytes())['corrections']
def or_olam_row(n,i):
 def apply(s):
  for c in or_olam_review:
   if c['scan']!=n or c['part']!=or_olam_rows[(n,i)]:continue
   assert s.count(c['old'])==1,(n,i,c,s)
   s=s.replace(c['old'],c['new'],1)
  return s
 return r(n,i,transform=apply)
add('or_olam_opening','אור עולם באוצר חיים','Or Olam Beotzar Chayyim',[
 row(or_olam_row(318,3),clean_english(319,0)),
],refs=(u+'poem:or_olam_beotzar_chayyim',))
add('or_olam','אור עולם קראו','Or Olam Qerau',[
 row((318,note('ע״ס א״ב כפול וחתום בתוכו אליעזר ברבי נתן חזק ואמץ. וכל חרוז מסיים על לשון הכתוב דרשי ה׳ בהמצאו וגו׳ בישעיה סי׳ נ״ה.',kind='description'))),
 *[row(or_olam_row(318,i),clean_english(319,j)) for i,j in ((5,1),(6,2),(7,3))],
 row([or_olam_row(318,8),or_olam_row(320,3)],[clean_english(319,4),clean_english(321,1,transform=lambda s:s.replace('you, I will banish you, I will banish','you, I will banish'))]),
 *[row(or_olam_row(320,i),clean_english(321,j)) for i,j in ((4,2),(5,3),(6,4))],
])
add('hakol_el_adon','הכל יודוך ואל אדון','Hakol Yodukha and El Adon',[
 row(r(322,0)),row(r(322,1))
],refs=(u0('yotzer_or/hakol_yodukha'),u+'poem:el_adon'))
add('lael_titbarakh','לאל אשר שבת','Lael Asher Shavat and Titbarakh',[
 row(r(323,0,transform=lambda t:t.replace('כַּיּוֹם','בַּיּוֹם'))),row(r(323,1)),row(r(323,2)),row(r(323,3,'isaiah/6/3'))
],refs=(u0('yotzer_or/lael_asher_shavat'),u0('yotzer_or/titbarakh')))
ofan_review=json.loads((W/'ofan_independent_collation.json').read_bytes())
def apply_ofan(s):
 for c in ofan_review['hebrew_corrections']:
  if c['candidate'] in s:s=s.replace(c['candidate'],c['source'],1)
 return s
def ofan_english(s):
 return s.replace('‘blessed’,,and','‘blessed’,.and').replace('rejoice,. the','rejoice, the')
he_stanzas=apply_ofan(r(324,2)[1].removeprefix('אופן. '))
en_stanzas=ofan_english(clean_english(325,0)[1])
def stanzas(text,openings,scan):
 starts=[text.index(v) for v in openings]+[len(text)]
 assert sorted(set(starts[:-1]))==starts[:-1] and starts[0]==0
 result=[]
 for number,(a,b) in enumerate(zip(starts,starts[1:]),1):
  key=sh+'/ofan/stanza_'+str(number)
  define(key,'Ofan for Shabbat Teshuvah — stanza '+str(number))
  result.append((scan,('stanza',text[a:b].strip(),key)))
 return result
add('ofan','אופן לשבת תשובה','Ofan for Shabbat Teshuvah',[
 row((324,note('בראש סיעות החרוזים חתום אליעזר בר נתן חזק, אלא שהקדים בראש כל חרוז תיבה אחת מפסוק כי שם ה׳ אקרא הבו גודל לאלהינו, ובראש הסיעה השלישית תיבה ואני, והסיעה הרביעית מסיימת על לשון הכתוב.',kind='description'))),
 row((324,note('אופן.',kind='description'))),
 row(stanzas(he_stanzas,[x['hebrew_open'] for x in ofan_review['alignment']['stanzas']],324),
     stanzas(en_stanzas,[x['english_open'] for x in ofan_review['alignment']['stanzas']],325)),
 row((324,mar('קו״ח'))),
 row(r(324,4,transform=apply_ofan),clean_english(325,1)),
 row(r(324,5,transform=apply_ofan),clean_english(325,2,transform=ofan_english)),
 row(r(324,6,'ezekiel/3/12',transform=apply_ofan),
     (325,quote(clean_english(325,3)[1],'ezekiel/3/12')))
])
add('yotzer_close_ahavah','לאל ברוך ואהבה רבה','End of Yotzer and Ahavah Rabbah',[
 row(r(326,1)),row(r(326,2)),
],refs=(u0('yotzer_or/lael_barukh'),u0('ahavah_rabbah')))
add('shema','קריאת שמע','Shema',[
 row((326,note('יחיד אומר'))),row(r(326,4)),
 row((326,cite('דברים ו׳ ד׳','deuteronomy/6/4'))),row(r(326,6,'deuteronomy/6/4')),
 row((326,note('בלחש'))),row(r(326,8)),
 row([(326,quote(r(326,9)[1], 'deuteronomy/6/5')),r(327,1)]),
 *[row(r(327,i,f'deuteronomy/6/{i+4}')) for i in range(2,6)],
 row((327,cite('דברים י״א י״ג','deuteronomy/11/13'))),
 *[row(r(327,i,f'deuteronomy/11/{i+6}')) for i in range(7,16)],
 row((327,cite('במדבר ט״ו ל״ז','numbers/15/37'))),
 row(r(327,17,'numbers/15/37')),row(r(327,18,'numbers/15/38')),
 row([r(327,19,'numbers/15/39'),r(328,3)]),
 row(r(328,4,'numbers/15/40')),row(r(328,5,'numbers/15/41')),
 row((328,note('יש לצרף אלהיכם לאמת, אכן יתן רוח מעט שלא יבולע הא׳.'))),
],refs=(u0('shema'),))
shema_file=X/catalog[morning[-1]]['he']
shema_doc=E.parse(str(shema_file)).getroot()
shema_div=xpath(shema_doc,'./tei:text/tei:body/tei:div')[0]
condition(shema_div,'shuvah_individual_shema',[('quorum','minyan',True)],negate=True)
shema_div.insert(0,shema_div[-1])
close(shema_div,'shuvah_individual_shema');shema_div.insert(3,shema_div[-1])
out(shema_doc,lang_he,shema_file.stem)
add('emet_veyatziv','אמת ויציב','Emet Veyatziv',[
 row(r(328,7),clean_english(329,1)),row(r(328,8),clean_english(329,3))
],refs=(u0('emet_veyatziv/emet'),u0('emet_veyatziv/al_harishonim')))
zulat_review=json.loads((W/'zulat_independent_collation.json').read_bytes())
def zulat_row(n,i):
 def apply(s):
  for c in zulat_review['corrections']:
   if c['scan']!=n:continue
   assert s.count(c['old'])==1,(n,i,c,s)
   s=s.replace(c['old'],c['new'],1)
  return s.replace('כְּהִתְעַטֵּף','בְּהִתְעַטֵּף').replace('מְעַנֵּנוּ','מְעַנֵּינוּ')
 return r(n,i,transform=apply)
zulat_alignment=json.loads((W/'zulat_alignment.json').read_bytes())
def split_zulat(page_rows,who):
 offsets={}; total=0
 for scan,words in page_rows:
  offsets[scan]=(total,total+len(words))
  total+=len(words)+1
 flat=' '.join(words for _,words in page_rows)
 def plain_with_pos(s):
  indexed=[(i,c) for i,c in enumerate(s) if not unicodedata.category(c).startswith('M')]
  return ''.join(c for _,c in indexed),[i for i,_ in indexed]
 starts=[]
 for n,needle in zulat_alignment[who]:
  a,b=offsets[n]
  plain,idx=plain_with_pos(flat[a:b])
  found=plain.find(needle)
  if found<0:
   raise ValueError((n,needle,plain))
  starts.append(a+idx[found])
 assert starts[0]==0 and starts==sorted(set(starts)),starts
 result=[]
 for i,(start,stop) in enumerate(zip(starts,[*starts[1:],len(flat)]),1):
  key=sh+'/zulat/stanza_'+str(i)
  define(key,'Zulat for Shabbat Teshuvah — aligned recitation unit '+str(i))
  started=False
  for n,(a,b) in offsets.items():
   piece=flat[max(a,start):min(b,stop)].strip()
   if max(a,start)>=min(b,stop) or not piece:continue
   result.append((n,piece if started else ('stanza',piece,key)))
   started=True
  assert started,(start,stop)
 return result
add('zulat','זולת לשבת תשובה','Zulat for Shabbat Teshuvah',[
 row((328,note('זולת.',kind='description'))),
 row((328,note('ע״ס א״ב ובסוף חתום שם המחבר אליעזר בר נתן.',kind='description'))),
 row(split_zulat([zulat_row(328,10),zulat_row(330,1)],'he'),
     split_zulat([clean_english(329,5),clean_english(331,3)],'en')),
])
add('redemption','עזרת אבותינו','Ezrat Avoteinu and redemption blessing',[
 row(r(332,0,reader='a')),row((332,quote(json.loads((W/'dedicated_s332_mi_khamokha.json').read_bytes())['verse'],'exodus/15/11'))),
 row(r(332,2,reader='a')),row(r(332,3,'exodus/15/18',reader='a')),row(r(332,4,reader='a')),
],refs=(u0('emet_veyatziv/ezrat'),u0('emet_veyatziv/tzur_yisrael')))

(W/'shuvah_stage_progress.json').write_text(json.dumps({'progress':'early modules are draft, no scan accepted','catalog':catalog,'scan_bindings':bindings},indent=2)+'\n')

def rb(n,i,reference=None,trim=None):
 return r(n,i,reference,reader='b',transform=trim)
def ra(n,i,reference=None,trim=None):
 return r(n,i,reference,reader='a',transform=trim)
def labels(n,list_,reader='b'):
 result=[]
 for i in list_:
  m=data(n,i,reader)
  s=clear_markups(text(m));k=blocktype(m)
  assert s,(n,i,k)
  role=any(t in k for t in ('role_', 'rubric_tiny')) and s in roleforms
  result.append(row((n,mar(s)) if role else (n,note(s)) if 'rubric' in k else (n,s)))
 return result
def vparts(n,i,book,chap,start,end):
 frag,raw=rb(n,i)
 # Both modern sof-pasuq and regular colon appear in independent transcriptions.
 ss=re.findall(r'[^:׃]+(?:[:׃]|$)',raw)
 ss=[' '.join(s.strip().split()) for s in ss if s.strip()]
 assert len(ss)==end-start+1,(n,i,ss,end-start+1)
 return [(frag,quote(t,f'{book}/{chap}/{v}')) for v,t in zip(range(start,end+1),ss)]
def rows_b(n,range_):
 return [row(rb(n,i)) for i in range_]

def bind(out_,root,slug,he,en,rows,refs=()):
 u_=build(slug,he,en,rows,root=root,refs=refs)
 out_.append(u_)
 return u_
shacharit_amidah=[]
bh=lambda slug,h,e,rows,refs=():bind(shacharit_amidah,sh,slug,h,e,rows,refs=refs)
sh_adonai=bh('amidah_start','תפלה לשבת תשובה','Shabbat Teshuvah morning Amidah',[
 row(rb(333,1,'psalms/51/17')), *rows_b(333,[2,3,4,6,7])
],(u0('amidah/avot'),u0('amidah/gevurot')))
sh_silent=bh('silent_qedushat_hashem','אתה קדוש','Silent Kedushat HaShem', [row(rb(333,9))])
sh_qedushah=bh('repetition_qedushah','קדושת נקדש','Kedushah in the repetition',[
 *labels(333,[10,11,12]),row(rb(333,13,'isaiah/6/3')),
 *labels(333,[14,15,16]),row(rb(333,17,'ezekiel/3/12')),
 *labels(333,[18]),row(rb(333,19,trim=lambda t:t.replace('יְרוּשָׁלַיִם','יְרוּשָׁלַֽיִם'))),row(rb(334,1)),
 row((334,cite('קמ״ו','psalms/146/10'))),row(rb(334,3,'psalms/146/10')),
 *labels(334,[4,5,6]),
])
sh_middle=bh('amidah_middle','ישמח משה','Yismach Moshe and Retzeh',[
 row(rb(334,7)),*[row(v) for v in vparts(334,8,'exodus',31,16,17)],*rows_b(334,[9,10,11]),*rows_b(335,[1,2])
],(u0('amidah/yismach_mosheh_bemattenat'),u0('amidah/avodah')))
sh_modim=bh('modim_start','מודים','Modim', [row(rb(335,4))],(u0('amidah/hodaah'),))
sh_derabbanan=bh('modim_derabbanan','מודים דרבנן','Modim Derabbanan',[
 row((335,note('מודים דרבנן.',kind='description'))),row(rb(335,6)),
],(u0('amidah/hodaah/modim_derabbanan'),))
sh_modim_tail=bh('modim_tail','נסיך ועל כולם','Continuation of Modim', rows_b(335,[8,9,10,11]))
sh_kohanim=bh('cantor_blessing','ברכה משולשת','The cantor’s threefold blessing',[
 row((335,mar('לחזן'))),row(rb(335,14)),
 *[row(rb(335,i,f'numbers/6/{i+9}')) for i in range(15,18)]
])
sh_shalom=bh('sim_shalom','שים שלום','Sim Shalom',rows_b(336,[1,2]),(u0('amidah/shalom/sim_shalom'),))
sh_close=bh('closing_amidah','אלהי נצור','Prayers at the end of the Amidah',[
 *rows_b(336,[3,4,5]),row(rb(336,6,'malachi/3/4',trim=lambda z:z.replace('וִירוּשָׁלָםִ','וִירוּשָׁלָֽ͏ִם')))
])

# Torah preliminaries are a single fixture of fragment positions. The blind
# model omitted scores of clearly printed accents on these eight scans.
# These are not a release transcription. The literal source review can replace
# individual verse fragments without remodeling the layout.
def torah_group(slug,h,e,rows):
 return build(slug,h,e,rows,root=sh+'/torah')
define(sh+'/torah','Shabbat Teshuvah Torah service')
# A continuous chapter scope sits outside its verses, not inside each
# quoted row. One bounded canonical verse segment crosses the physical
# turn even when its text is distributed between source scans.
tora=json.loads((W/'torah_review_337_339.json').read_bytes())
torb=json.loads((W/'torah_review_340_342.json').read_bytes())
tparts=tora['records']+[
 {'scan':int(key[1:]),'chapter':32,'verse':record['verse'],'text':record['text'],'portion':record['fragment']}
 for key,data_ in sorted(torb['pages'].items()) for record in data_['verses']]
def exact_shema():
 """The source's own layout, with one chapter scope and a delimited verse at each boundary."""
 d6,d11,n15=(json.loads((W/f).read_bytes()) for f in (
  'shema_deut6_s326_s327_exact.json','shema_deut11_s327_exact.json','shema_num15_s327_s328_exact.json'))
 key=sh+'/shema'
 f,b=header(lang_he,'קריאת שמע',key,163,165)
 d=child(b,'div',corresp=key,facs=base+'n325.jpg')
 scoped='shuvah_individual_shema'
 condition(d,scoped,[('quorum','minyan',True)],negate=True)
 record(d,key,None,[(326,note('יחיד אומר')),r(326,4)])
 close(d,scoped)
 stanza=None
 for book, chapter, verses, scope_scan, label in [
  ('deuteronomy',6,d6['verses'],326,'דברים ו:ד'),
  ('deuteronomy',11,d11['verses'],327,'דברים יא:יג'),
  ('numbers',15,n15['verses'],327,'במדבר טו:לז')]:
  base_ref=f'{book}/{chapter}'
  canon=u+'bible:'+base_ref
  ch_scope=key+'/reading/'+book+'/'+str(chapter)
  define(ch_scope,'Shabbat Teshuvah Shema — '+base_ref,(canon,))
  record(d,key,None,[(scope_scan,cite(label,base_ref+'/'+next(iter(verses))))])
  for v,words in sorted(verses.items(),key=lambda kv:int(kv[0])):
   v=int(v)
   if stanza is None:
    stanza=child(d,'p')
    prov(stanza,scope_scan)
    chapter_marker=ch_scope
    if chapter==6 and v==4:
     chapter_marker=ch_scope+'_opening'
     define(chapter_marker,'Chapter reference at Shema declaration',(canon,))
    marker(stanza,'chapter',chapter_marker,chapter)
   vr=ch_scope+'/'+str(v)
   reference=canon+'/'+str(v)
   define(vr,'Shabbat Teshuvah Shema — '+base_ref+'/'+str(v),(reference,))
   marker(stanza,'verse',vr,v)
   seg=child(stanza,'seg',source=reference)
   if chapter==6 and v==5:
    before=d6['page_break']['s326_text']; after=d6['page_break']['s327_text']
    assert before+after==words
    append_literal(seg,before)
    prov(seg,327)
    append_literal(seg,after)
   elif chapter==15 and v==39:
    before=n15['page_break']['last_text_on_327'];after=n15['page_break']['verse_remainder_on_328']
    assert before+' '+after==words
    append_literal(seg,before+' ')
    prov(seg,328)
    append_literal(seg,after)
   else:append_literal(seg,words)
   seg.tail=' '
   if chapter==6 and v==4:
    marker(stanza,'verse');marker(stanza,'chapter');stanza=None
    record(d,key,None,[(326,note('בלחש')),r(326,8)])
  marker(stanza,'verse')
  marker(stanza,'chapter');stanza=None
 record(d,key,None,[(328,note('יש לצרף אלהיכם לאמת, אכן יתן רוח מעט שלא יבולע הא׳.'))])
 # Replace the provisional single-page OCR before compiling and reviewing.
 out(f,lang_he,Path(catalog[key]['he']).stem)

if all((W/filename).exists() for filename in (
 'shema_deut6_s326_s327_exact.json','shema_deut11_s327_exact.json','shema_num15_s327_s328_exact.json')):
 # Do not register abandoned OCR slicing identities.
 for identity in list(context):
  if identity.startswith(sh+'/shema/') and '/quotation/' in identity:del context[identity]
 exact_shema()

def continuous_lesson(slug,title,title_en,book,chapters,groups,notes=()):
 key=sh+'/torah/'+slug
 define(key,title_en)
 spans=[(ch,v,runs) for ch,verses in chapters.items() for v,runs in verses.items()]
 scans=sorted({n for _,_,runs in spans for n,_ in runs})
 h,b=header(lang_he,title,key,folio(scans[0]),folio(scans[-1]))
 z=child(b,'div',corresp=key,facs=base+f'n{scans[0]-1}.jpg')
 active=None; prev_page=None; p=None
 for ch,v,runs in spans:
  ref=u+f'bible:{book}/{ch}/{v}'
  chapter_key=key+f'/quotation/{book}/{ch}'
  verse_key=chapter_key+'/'+str(v)
  if p is not None and v in groups and groups[v]:
   marker(p,'verse')
   direction(z,groups[v])
   p=None
  if p is None:p=child(z,'p')
  if active!=ch:
   if active is not None:marker(p,'verse');marker(p,'chapter')
   marker(p,'chapter',chapter_key,ch);active=ch
   define(chapter_key,title_en+' — chapter '+str(ch),(u+f'bible:{book}/{ch}',))
  marker(p,'verse',verse_key,v)
  define(verse_key,title_en+' — verse '+str(v),(ref,))
  seg=child(p,'seg',source=ref)
  for page,words in runs:
   if page!=prev_page:prov(seg,page)
   append_literal(seg,words)
   prev_page=page
   if words and not words.endswith('־'):
    if len(seg):seg[-1].tail=(seg[-1].tail or '')+' '
    else:seg.text=(seg.text or '')+' '
  seg.tail=' '
 marker(p,'verse');marker(p,'chapter')
 if notes:
  st=E.Element(f'{{{TEI}}}standOff',type='notes');h.insert(1,st)
  for ch,v,value in notes:
   note_=child(st,'note',type='textual',target=key+f'/quotation/{book}/{ch}/{v}')
   child(note_,'p',value)
 catalog[key]={'he':out(h,lang_he,'shuvah_torah_'+slug)}
 bindings[key]=scans
 return key
def group_tora(ch):
 by={}
 for record in tparts:
  if record['chapter']==ch:
   words=record['text']
   if record['scan']==339 and ch==32 and record['verse']==6:
    assert 'לִיהֹוָה֙' in words,words
   if ch==32 and record['scan']==340 and record['verse']==10:
    corrected=json.loads((W/'dedicated_s340_yesovevenhu.json').read_bytes())['text']
    assert words.count('יְסֹֽבְבֶ֙נְהוּ֙')==1
    words=words.replace('יְסֹֽבְבֶ֙נְהוּ֙',corrected)
   if ch==32 and record['scan']==341 and record['verse']==45:
    found=json.loads((W/'dedicated_s341_ledabber.json').read_bytes())['text']
    assert unicodedata.normalize('NFC',found)==unicodedata.normalize('NFC','לְדַבֵּ֛ר')
   by.setdefault(record['verse'],[]).append((record['scan'],words))
 assert list(by)==list(range(1,(31 if ch==31 else 53)))
 return {ch:by}
vayelekh=continuous_lesson('vayelekh','וילך','Vayelekh','deuteronomy',group_tora(31),{
 4:'שני.',7:'שלישי.',10:'רביעי.',14:'חמישי.',20:'ששי.',25:'שביעי.',28:'מפטיר.'})
haazinu=continuous_lesson('haazinu','האזינו','Haazinu','deuteronomy',group_tora(32),{
 7:'שני.',13:'שלישי.',19:'רביעי.',29:'חמישי.',40:'ששי.',44:'שביעי.',48:'מפטיר.'},
 notes=[(32,6,'ה רבתי, והיא מלה לעצמה.'),(32,13,'יתיר ו׳.'),(32,18,'י׳ זעירא.')])
ha_doc=json.loads((W/'haftarah_review_343_344.json').read_bytes())
def haft_groups():
 own={}
 for v in ha_doc['verses']:
  book,c,num=v['id'].split('/')
  c,num=int(c),int(num)
  s=v['reading']
  if book=='hosea' and v['id'] in ('hosea/14/2','hosea/14/3'):
   reviewed=json.loads((W/'dedicated_s343_avon.json').read_bytes())['words']
   old='בַּעֲוֹנֶֽךָ' if num==2 else 'עָוֹן֙'
   assert s.count(old)==1
   s=s.replace(old,reviewed['Hosea 14:'+str(num)])
  if v['id']=='hosea/14/8':
   assert s.startswith(json.loads((W/'dedicated_s343_yashuvu.json').read_bytes())['word']+' ')
  if v['id']=='joel/2/20':
   assert json.loads((W/'dedicated_s344_taal.json').read_bytes())['reading'] in s
  if len(v['scans'])==1:args=[(v['scans'][0],s)]
  else:
   assert v['id']=='joel/2/21'
   ending=ha_doc['page_turn']['343_end']
   a,b=s.split(ending,1)
   args=[(343,a+ending),(344,b)]
  own.setdefault(book,{}).setdefault(c,{})[num]=args
 return own
hgroups=haft_groups()
haft=continuous_lesson('haftarah_hosea','שובה ישראל','Shuvah Yisrael — Hosea','hosea',hgroups['hosea'],{})
haft_joel=continuous_lesson('haftarah_joel','תקעו שופר','Shabbat Teshuvah — Joel','joel',hgroups['joel'],{})
for targ,cite_bibl in ((haft,'בהושע סמן י״ד'),(haft_joel,'ויואל סמן ב׳')):
 f_=X/catalog[targ]['he']; d_=E.parse(str(f_)).getroot(); div_=xpath(d_,'./tei:text/tei:body/tei:div')[0]
 b_=xpath(div_,'.//tei:seg[@source]')[0].get('source')
 a_=E.Element(f'{{{TEI}}}standOff',type='notes'); d_.insert(1,a_)
 n_=child(a_,'note',type='citation',target=targ)
 child(child(n_,'p'),'ref',cite_bibl,target=b_)
 out(d_,lang_he,f_.stem)
sh_torah_half_direction=torah_group('half_kaddish_direction','חצי קדיש','Half Kaddish direction',[
 row((342,note(text(data(342,6,'b'))))),
])
sh_hagbah=torah_group('hagbah','הגבהה וגלילה','Lifting and rolling the Torah',[
 row((342,note('מי שברך. ומגביהין וגוללין. כשמגביהין הס״ת מביטין נגד הכתב של ס״ת ואומרין:'))),
 row((342,torb['pages']['s342']['following'][2]['text'])),
])
blessing_review=json.loads((W/'haftarah_blessings_independent_collation.json').read_bytes())['corrections']
def corrected_blessings(n,strings):
 strings=list(strings)
 for c in blessing_review:
  if c['scan']!=n:continue
  for i,value in enumerate(strings):
   if c['candidate'] in value:
    strings[i]=value.replace(c['candidate'],c['source'],1)
    break
  else:raise ValueError((n,c,strings))
 return strings
haf342=corrected_blessings(342,[torb['pages']['s342']['following'][i]['text'] for i in (3,4)])
haf344=corrected_blessings(344,ha_doc['blessings'])
haf345=corrected_blessings(345,[rb(345,1)[1]])[0]
sh_haft_before=build('haftarah_before','אשר בחר בנביאים','Blessing before the haftarah',[
 row((342,note(haf342[0]))),
 row((342,haf342[1]))
],root=sh+'/torah',refs=(u0('birkhot_haftarah/asher_bachar'),))
sh_after_haft=torah_group('after_haftarah','ברכות אחרונות','After the haftarah',[
 row((344,note('המפטיר יברך ברכות אחרונות.'))),
 *[row((344,t)) for t in haf344],row((345,haf345)),
])
sh_torah_closing=torah_group('congregation_prayers','יקום פורקן ומי שברך','Yequm Purqan and congregational prayers',[
 *rows_b(345,[2,3]),
 row((346,note(text(data(346,1,'b'))))),
 row(rb(346,2)),row((346,' '.join([rb(346,3)[1],'פלוני',rb(346,5)[1]]))),
])
f347,root347=remap_minhah('rh_minchah_ashrei',{'153':347})
for mark in xpath(f347,'.//tei:pb[@n]'):mark.set('n','182')
# The margin-link renderer attaches scan markers to a paragraph. This incipit
# starts at a physical page turn, not on a preceding service-heading line.
div347=xpath(f347,'./tei:text/tei:body/tei:div')[0]
div347.set('source',u0('ashrei'))
for old_mark in xpath(div347,'./tei:pb'):
 xpath(div347,'.//tei:p')[0].insert(0,old_mark)
for cell in div347.iter():
 for part in ('text','tail'):
  g=getattr(cell,part)
  if g:setattr(cell,part,g.replace('עֵינֵי','עֵֽינֵי').replace('פּוֹתֵחַ','פּוֹתֵֽחַ'))
for scope in xpath(f347,'.//tei:biblScope[@unit="pages"]'):scope.attrib.update({'from':'182','to':'182'})
re347=sh+'/torah/ashrei'
for cell in f347.iter():
 for key,v in list(cell.items()):
  if local['rh_minchah_ashrei'] in v:cell.set(key,v.replace(local['rh_minchah_ashrei'],re347))
 if cell.text and local['rh_minchah_ashrei'] in cell.text:cell.text=cell.text.replace(local['rh_minchah_ashrei'],re347)
for rm in xpath(f347,'.//tei:*[@corresp]'):
 a=rm.get('corresp')
 if a.startswith(re347):define(a,'Ashrei — Shabbat Teshuvah Torah service printing')
define(re347,'Ashrei — Shabbat Teshuvah Torah service printing',(u0('ashrei'),))
catalog[re347]={'he':out(f347,lang_he,'shuvah_ashrei')}
bindings[re347]=[347]
sh_return=torah_group('torah_return','סדר הכנסת ספר התורה','Returning the Torah scroll',[
 row((348,note('Reader:','en','description'))),row(rb(348,2,'psalms/148/13')),
 row((348,note('Congregation:','en','description'))),row(rb(348,4,'psalms/148/14')),
 row((348,cite('כט','psalms/29/1'))),
 *[row(v) for v in vparts(348,6,'psalms',29,1,11)],
 row((348,note('On returning the Torah scrolls into the Holy Ark.','en'))),row(rb(348,8))
])
(W/'shuvah_stage_progress.json').write_text(json.dumps({'progress':'draft, no scan accepted; Torah/haftarah accent recollation under way','catalog':catalog,'scan_bindings':bindings},indent=2)+'\n')

musaf=[]
bm=lambda slug,h,e,rs,refs=():bind(musaf,ms,slug,h,e,rs,refs=refs)
ms_half=bm('half_kaddish','חצי קדיש','Half Kaddish',[
 row((349,note('The Reader says half Kaddish.','en'))),
 row(rb(349,4,'numbers/14/17')),row(rb(349,5,'psalms/25/6')),
 row((349,mar('חזן'))),*rows_b(349,[7,8,9]),
])
ms_start=bm('amidah_start','תפלת מוסף','Musaf Amidah opening',[
 row(rb(349,11,'psalms/51/17')),*rows_b(349,[12,13,14,15]),row(rb(350,1)),
],(u0('amidah/avot'),u0('amidah/gevurot')))
ms_silent=bm('silent_qedushat_hashem','אתה קדוש','Silent Kedushat HaShem',[row(rb(350,2))])
ms_qedushah=bm('repetition_qedushah','נעריצך ונקדישך','Kedushah in the Musaf repetition',[
 *labels(350,[3,4,5]),row(rb(350,6,'isaiah/6/3')),
 *labels(350,[7,8,9]),row(rb(350,10,'ezekiel/3/12')),
 *labels(350,[11,12,13]),row(rb(350,14,'deuteronomy/6/4')),
 *labels(350,[15,16,17]),row(rb(350,18,'numbers/15/41')),
])
ms_poem=bm('eloheikhem_shofet','אלהיכם שופט צדק','Eloheikhem Shofet Tzedek',[
 row(rb(350,20))
])
omit_eloheikhem='urn:x-opensiddur:condition:siddur:shabbat/musaf/shuvah/omit_eloheikhem'
define(omit_eloheikhem,'Other congregations that omit Eloheikhem Shofet at Shabbat Teshuvah')
def ms_poem_choice(parent,key,proj=None,documentary=False):
 rubric='בפֿפֿר״מ ובהרבה קהלות אין אומרים אלהיכם.' if documentary else 'לפי מנהג המקום'
 condition(parent,key,[('rite','frankfurt_am_main',True),('variant',omit_eloheikhem,True)],
           he=rubric,en=None if documentary else 'Depending on congregational custom',negate=True)
 emit(parent,[ms_poem],proj)
 close(parent,key)

ms_qedushah_close=bm('repetition_qedushah_close','ובדברי קדשך','Conclusion of Musaf Kedushah',[
 *labels(350,[21,22,23]),row(rb(350,24,'psalms/146/10')),
 *labels(350,[25,26]),
])
ms_middle=bm('amidah_middle','תכנת שבת','Tiqqanta Shabbat and Retzeh',[
 row([rb(350,27),rb(351,1)]),
 *[row(v) for v in vparts(351,2,'numbers',28,9,10)],
 *rows_b(351,[3,4]),row([rb(351,5),rb(352,1)])
],(u0('amidah/tiqqanta_shabbat'),u0('amidah/avodah')))
ms_modim=bm('modim_start','מודים','Modim',[row(rb(352,2))])
ms_derabbanan=bm('modim_derabbanan','מודים דרבנן','Modim Derabbanan',[
 row((352,note('מודים דרבנן.',kind='description'))),row(rb(352,4))
],(u0('amidah/hodaah/modim_derabbanan'),))
ms_modim_tail=bm('modim_tail','נסיך ועל כולם','Continuation of Modim',rows_b(352,[5,6,7,8]))
ms_kohanim=bm('cantor_blessing','ברכה משולשת','The cantor’s threefold blessing',[
 row((352,mar('לחזן'))),row(rb(352,10)),
 *[row(v) for v in vparts(352,11,'numbers',6,24,26)]
])
ms_shalom=bm('sim_shalom','שים שלום','Sim Shalom',[row([rb(352,12),rb(353,0)]),row(rb(353,1))],(u0('amidah/shalom/sim_shalom'),))
ms_close=bm('closing_amidah','אלהי נצור','Prayers at the end of the Amidah',[
 row(rb(353,2)), row(rb(353,3,'psalms/60/7')),row(rb(353,4,'psalms/19/15')),
 *rows_b(353,[5,6,7]),row(rb(353,8,'malachi/3/4',trim=lambda z:z.replace('וִירוּשָׁלָםִ','וִירוּשָׁלָֽ͏ִם')))
])
ms_direction=bm('closing_direction','סיום מוסף','Conclusion of Musaf',[
 row((353,note('The Reader repeats the Tephilah; then follows קדיש תתקבל, קדיש יתום, עלינו, אין כאלהינו.','en')))
])
minhah=[]
bn=lambda slug,h,e,rs,refs=():bind(minhah,mn,slug,h,e,rs,refs=refs)
mn_pre=bn('opening_direction','סדר מנחה','Minḥah instructions',[row((354,note(text(data(354,1,'a')))))])
mn_vaani=bn('vaani_tefillati','ואני תפלתי','Vaani Tefillati',[row(ra(354,2,'psalms/69/14'))])
mn_torah=bn('torah_direction','הוצאת ספר תורה','Minḥah Torah instructions',[row((354,note(text(data(354,3,'a')))))])
mn_start=bn('amidah_start','תפלת מנחה','Minḥah Amidah opening',[
 row(ra(354,4,'psalms/51/17')),row(ra(354,5)),row(ra(354,6))
],(u0('amidah/avot'),u0('amidah/gevurot')))
mn_silent=bn('silent_qedushat_hashem','אתה קדוש','Silent Kedushat HaShem',[row(ra(354,7))])
roles354=data(354,9,'a')['passages']
mn_qedushah=bn('repetition_qedushah','קדושת נקדש','Kedushah in the Minḥah repetition',[
 row((354,note(text(data(354,8,'a'))))),
 *[rr for i,b in enumerate(roles354) for rr in ([row((354,mar(b['role'])))] if b.get('role') else [])+
    [row((354,quote(clear_markups(text(b)),{1:'isaiah/6/3',3:'ezekiel/3/12',5:'psalms/146/10'}[i])
          if i in (1,3,5) else clear_markups(text(b))))]]
])
mn_main=bn('amidah_middle','אתה אחד','Attah Echad and Retzeh',[
 *[row(ra(355,i)) for i in (1,2,3)]
],(u0('amidah/attah_echad'),u0('amidah/avodah')))
mn_modim=bn('modim_start','מודים','Modim', [row(ra(355,4))])
mn_shalom=bn('modim_tail_and_shalom','מודים ושים שלום','Continuation of Modim and Sim Shalom',[
 *[row(ra(356,i)) for i in (1,2,3)]
])
mn_close=bn('closing_amidah','אלהי נצור','Prayers at the end of Minḥah Amidah',[
 row(ra(356,4)),row(ra(356,5))
])
mn_direction=bn('closing_direction','סיום מנחה','Conclusion of Minḥah',[
 row((356,note(text(data(356,6,'a'))))),row((356,note(text(data(356,8,'a'))))),
])

# Documentary sequence. Translation exists for the morning opening and three
# poems only; counterpart spines skip all unprinted material.
def emit(par,targets,proj=None,check_lang='he'):
 for k in targets:
  if check_lang not in catalog.get(k,{check_lang:True}):continue
  trans(par,k,proj)
repeat=[('recitation','repetition',True),('quorum','minyan',True)]
def qedushah_pair(parent,id_,silent,other,proj=None):
 condition(parent,id_+'_silent',[('recitation','repetition',False)])
 emit(parent,[silent],proj);close(parent,id_+'_silent')
 condition(parent,id_+'_repeat',repeat)
 emit(parent,other,proj);close(parent,id_+'_repeat')
def document_sequence(lang_,proj):
 f,b=header(proj,'שבת תשובה' if lang_=='he' else 'Sabbath Teshuvah',sh,157,191 if lang_=='he' else 166)
 z=child(b,'div',corresp=sh)
 if lang_=='he':
  lang(heading(z,'שַׁחֲרִית לְשַׁבַּת תְּשׁוּבָה'),'he')
  # One bilingual heading declaration prevents the compiler from printing a
  # second column-local copy of the translated heading on the next baseline.
  lang(heading(z,'Morning Prayer for Sabbath Teshuvah'),'en')
 define(sh,'Shabbat Teshuvah — morning prayer')
 emit(z,morning,proj,lang_)
 if lang_=='he':
  d=child(z,'div');heading(d,'תְּפִלָּה לְשַׁבַּת תְּשׁוּבָה')
  emit(d,[sh_adonai],proj)
  qedushah_pair(d,'shuvah_printed_qedushah_shacharit',sh_silent,[sh_qedushah],proj)
  emit(d,[sh_middle,sh_modim],proj)
  condition(d,'shuvah_printed_modim_shacharit',repeat)
  emit(d,[sh_derabbanan],proj);close(d,'shuvah_printed_modim_shacharit')
  emit(d,[sh_modim_tail],proj)
  condition(d,'shuvah_printed_cantor_shacharit',repeat)
  emit(d,[sh_kohanim],proj);close(d,'shuvah_printed_cantor_shacharit')
  emit(d,[sh_shalom,sh_close],proj)
  n=direction(d,'The reader repeats the Tephilah; then follows the reading from the Torah. The prayers that precede these will be found','en')
  page_pointer(n,' on p. ',u+'siddur:chol/shacharit/torah/vayehi_binsoa','').tail='.'
  d=child(z,'div',corresp=sh+'/torah');heading(d,'קְרִיאַת הַתּוֹרָה לְשַׁבַּת תְּשׁוּבָה')
  for dest,k,cap in [
    (vayelekh,'vayeilech','אם חל יום א׳ של ר״ה ביום ב׳ או ג׳ קוראים בשבת תשובה פ׳ וילך.'),
    (haazinu,'haazinu','אם חל ר״ה ביום ה׳ או בשבת קורא׳ בשבת תשובה פ׳ האזינו.')
  ]:
   condition(d,'shuvah_printed_torah_'+k,[('torah-reading','diaspora-parsha',k)],he=cap)
   emit(d,[dest],proj);close(d,'shuvah_printed_torah_'+k)
  emit(d,[sh_torah_half_direction,sh_hagbah,sh_haft_before,haft,haft_joel,sh_after_haft,sh_torah_closing,re347,sh_return],proj)
 return f
files=[]
for id_,proj in [('he',lang_he),('en',lang_en)]:
 files.append(out(document_sequence(id_,proj),proj,'shuvah_shacharit'))
 if id_=='he':
  m,b=header(proj,'תפלת מוסף לשבת תשובה',ms,184,188)
  d=child(b,'div',corresp=ms);heading(d,'תְּפִלַּת מוּסָף לְשַׁבַּת תְּשׁוּבָה')
  define(ms,'Shabbat Teshuvah — Musaf')
  emit(d,[ms_half,ms_start],proj)
  condition(d,'shuvah_printed_qedushah_musaf_silent',[('recitation','repetition',False)])
  emit(d,[ms_silent],proj);close(d,'shuvah_printed_qedushah_musaf_silent')
  condition(d,'shuvah_printed_qedushah_musaf_repeat',repeat)
  emit(d,[ms_qedushah],proj)
  ms_poem_choice(d,'shuvah_printed_musaf_poem',proj,True)
  emit(d,[ms_qedushah_close],proj);close(d,'shuvah_printed_qedushah_musaf_repeat')
  emit(d,[ms_middle,ms_modim],proj)
  condition(d,'shuvah_printed_modim_musaf',repeat)
  emit(d,[ms_derabbanan],proj);close(d,'shuvah_printed_modim_musaf')
  emit(d,[ms_modim_tail],proj)
  condition(d,'shuvah_printed_cantor_musaf',repeat)
  emit(d,[ms_kohanim],proj);close(d,'shuvah_printed_cantor_musaf')
  emit(d,[ms_shalom,ms_close,ms_direction],proj)
  files.append(out(m,proj,'shuvah_musaf'))
  m,b=header(proj,'תפלת מנחה לשבת תשובה',mn,189,191)
  d=child(b,'div',corresp=mn);heading(d,'תְּפִלַּת מִנְחָה לְשַׁבַּת תְּשׁוּבָה')
  define(mn,'Shabbat Teshuvah — Minḥah')
  emit(d,[mn_pre,mn_vaani,mn_torah,mn_start],proj)
  qedushah_pair(d,'shuvah_printed_qedushah_minchah',mn_silent,[mn_qedushah],proj)
  emit(d,[mn_main,mn_modim,mn_shalom,mn_close,mn_direction],proj)
  files.append(out(m,proj,'shuvah_minchah'))
 # Minḥah is integrated first by stage_minchah.py. Append the supplemental service.
 index=E.parse(str(X/proj/'index.xml')).getroot() if id_=='he' else tree(proj,'index')
 d=xpath(index,'./tei:text/tei:body/tei:div')[0]
 for k in ([sh,ms,mn] if id_=='he' else [sh]):trans(d,k,proj)
 files.append(out(index,proj,'index'))

# Supply one shared canonical identity for Modim Derabbanan in the Hebrew
# project. The other printing relates its own words to the same identity
# through @source without replacing them or creating ambiguous providers.
modfile=X/catalog[sh_derabbanan]['he']
moddoc=E.parse(str(modfile)).getroot()
md=xpath(moddoc,'./tei:text/tei:body/tei:div/tei:p')[0]
md.set('corresp',u0('amidah/hodaah/modim_derabbanan'))
out(moddoc,lang_he,modfile.stem)

# Citation notes attach to the already bounded passage, not to a place in the
# line. Their outgoing biblical reference is separate from the lemma anchor.
for unit,languages in catalog.items():
 for _,rel in languages.items():
  path=X/rel
  d=E.parse(str(path)).getroot()
  inline=xpath(d,'.//tei:body//tei:note[@type="citation"][@xml:lang or not(@target)]')
  if not inline:continue
  st=xpath(d,'./tei:standOff[@type="notes"]')
  if st:stand=st[0]
  else:
   stand=E.Element(f'{{{TEI}}}standOff',type='notes');d.insert(1,stand)
  for note_ in inline:
   pointer=xpath(note_,'./tei:ref')[0]
   t=pointer.get('target')
   hit=d.xpath('.//tei:body//tei:seg[@source=$tar]',namespaces=names,tar=t)[0]
   anchor=xpath(hit,'./tei:milestone[@unit="verse"][@corresp]')
   if not anchor:anchor=xpath(hit,'preceding-sibling::tei:milestone[@unit="verse"][@corresp][1]')
   assert anchor,(path,t)
   item=child(stand,'note',type='citation',target=anchor[0].get('corresp'))
   child(item,'p').append(pointer)
   note_.getparent().remove(note_)
  out(d,path.parent.name,path.stem)

for k in catalog.values():files.extend(k.values())
(W/'shuvah_stage_progress.json').write_text(json.dumps({
 'status':'draft_unaccepted', 'files':sorted(set(files)),
 'minchah_files':produced, 'registry':context, 'catalog':catalog,'scan_bindings':bindings,
 'remaining':['Torah & haftarah exact cantillation review','word-by-word source differences',
 'formal calendar and ritual conditions and assembly of expanded Shabbat Teshuvah','exact export build and independent presentation review'],
},ensure_ascii=False,indent=2)+'\n')

# Draft expanded route. Source-only lines remain in the documentary spines,
# in particular page-number directions and role/range instructions.
bir='hasiddur_hashalem-birnbaum-1949-he'
h1='prayerbook_for_the_new_year-heidenheim-1965-he'
f,b=header(ep,'Expanded Shabbat Teshuvah',shx)
dz=child(b,'div',corresp=shx)
define(shx,'Expanded maḥzor — Shabbat Teshuvah')
heading(dz,'שַׁבַּת תְּשׁוּבָה','Shabbat Teshuvah')

def repeat_part(parent,key,start,only_public,quiet,first,mod,othermod,tail,cantor,last,priv):
 # This models the book’s juxtaposed individual and public forms, without
 # reciting both versions of Kedushat HaShem in either Amidah.
 q=child(parent,'div');heading(q,'תפלת לחש','Silent Amidah')
 emit(q,[start,quiet,first,mod,tail,last,priv])
 c=child(parent,'div');heading(c,'חזרת הש״ץ','Cantor’s repetition')
 condition(c,key,repeat)
 emit(c,[start])
 for k in only_public:
  if k==ms_poem:ms_poem_choice(c,'shuvah_expanded_musaf_poem')
  else:emit(c,[k])
 emit(c,[first,mod])
 if othermod:emit(c,[othermod])
 emit(c,[tail])
 if cantor:emit(c,[cantor])
 emit(c,[last]);close(c,key)
def expand_kaddish(par,key,form):
 condition(par,key,[('quorum','minyan',True)])
 for k in ('yitgaddal','yehe_shemeh','yitbarakh'):
  trans(par,u0('kaddish/'+k))
 if form=='full':trans(par,u0('kaddish/titqabbal'))
 if form!='half':
  for k in ('yehe_shelama','oseh_shalom'):trans(par,u0('kaddish/yatom/'+k))
 close(par,key)
def init_birnbaum_scope(parent):
 context_=tree(bir,'shabbat_shacharit_pesuqei_dezimrah')
 blessings=xpath(tree(bir,'all_shacharit_birkhot_hashachar'),'./tei:text/tei:body/tei:div')[0]
 pieces=list(blessings)
 study_start=next(i for i,x in enumerate(pieces) if x.get('target','').endswith('birkhot_hatorah/laasoq'))
 study_end=next(i for i,x in enumerate(pieces) if x.get('target','').endswith('prayer:ellu_devarim'))
 def clone_content(item):
  nm=E.QName(item).localname
  if nm in ('declare','endDeclare') and (item.get('{http://www.w3.org/XML/1998/namespace}id') or item.get('target')) in ('unit_service','#unit_service'):return
  if nm=='note' and xpath(item,'.//tei:ref[@type="page"]'):return
  c=deepcopy(item)
  for cell in c.iter():
   for att,value in list(cell.items()):
    if att.endswith('}id'):cell.set(att,'shuvah_prelim_'+value)
    if att=='target' and value.startswith('#'):cell.set(att,'#shuvah_prelim_'+value[1:])
    if cell.tag==f'{{{J}}}transclude' and att=='target' and '@' not in value:
     cell.set(att,value+'@'+bir)
  parent.append(c)
 def study_group(late):
  key='shuvah_torah_study_'+('late' if late else 'early')
  condition(parent,key,[('rite','german',True)],
            'כמנהג אשכנז' if late else 'שלא כמנהג אשכנז',
            'In the German rite' if late else 'Outside the German rite',negate=not late)
  for item in pieces[study_start:study_end+1]:clone_content(item)
  close(parent,key)
 for i,item in enumerate(pieces):
  if i==study_start:study_group(False)
  if study_start<=i<=study_end:continue
  clone_content(item)
  if item.get('target','').endswith('attah_hu/bashamayim'):study_group(True)
 trans(parent,u+'siddur:shabbat/shacharit/opening',bir)
 for k in xpath(context_,'.//j:transclude'):
  uri=k.get('target')
  if uri.endswith(('/nishmat','/kaddish')):continue
  # In an unprinted Hebrew-only range, use the documented compatible ritual
  # witness rather than forcing a holiday-specific translational counterpart.
  move=deepcopy(k);move.set('target',uri.split('@')[0]+'@'+bir);parent.append(move)
 for k in ('nishmat','hael_betaatzumot'):trans(parent,u0(k),bir)

ds=child(dz,'div',corresp=shx+'/shacharit')
define(shx+'/shacharit','Expanded Shabbat Teshuvah morning prayer')
def service_scope(parent,key,service):
 declare(parent,key,'service-time',{v:v==service for v in ('shaharit','minha','maariv','musaf','neila','slihot')})
heading(ds,'שַׁחֲרִית','Morning Prayer')
service_scope(ds,'shuvah_time_shacharit','shaharit')
init_birnbaum_scope(ds)
emit(ds,morning[0:1])
expand_kaddish(ds,'shuvah_exp_half_before_barekhu','half')
condition(ds,'shuvah_barekhu_minyan',[('quorum','minyan',True)])
emit(ds,morning[1:3]);close(ds,'shuvah_barekhu_minyan')
emit(ds,morning[3:])
repeat_part(ds,'shuvah_exp_shacharit_repeat',sh_adonai,[sh_qedushah],sh_silent,
            sh_middle,sh_modim,sh_derabbanan,sh_modim_tail,sh_kohanim,sh_shalom,sh_close)
d=child(ds,'div',corresp=shx+'/shacharit/torah')
define(shx+'/shacharit/torah','Expanded Shabbat Teshuvah Torah service')
heading(d,'קריאת התורה','Torah reading')
condition(d,'shuvah_exp_torah_minyan',[('quorum','minyan',True)])
direction(d,'מוציאים את ספר התורה.')
procession=deepcopy(xpath(tree(bir,'shabbat_torah_opening'),'./tei:text/tei:body/tei:div')[0])
procession.set('corresp',shx+'/shacharit/torah/procession')
define(shx+'/shacharit/torah/procession','Expanded Shabbat Teshuvah opening of the ark',
       (u+'siddur:shabbat/shacharit/torah/opening',))
for sp in xpath(procession,'.//j:transclude'):
 uri=sp.get('target')
 sp.set('target',uri+'@'+(lang_he if uri.endswith(('/vayehi_binsoa','/gaddelu','/lekha_adonai')) else bir))
 if uri.endswith('/vayehi_binsoa'):
  after=E.Element(f'{{{J}}}transclude',type='external',target=rh+'day_two/torah/torah_barukh_shenatan@'+lang_he)
  sp.addnext(after)
d.append(procession)
# Calendar-side values come from the established weekly reading feature.
def torah_aliyah(parent,key,first,last):
 trans(parent,u+'siddur:chol/shacharit/torah/barekhu/call',lang_he)
 trans(parent,u+'siddur:chol/shacharit/torah/barekhu/response',lang_he)
 trans(parent,rh+'torah/before_blessing',lang_he)
 t=trans(parent,key+'/'+str(first),lang_he)
 if first!=last:t.set('targetEnd',key+'/'+str(last))
 trans(parent,rh+'torah/after_blessing',lang_he)
for k,select,caption,en,chapter,starts,last,maftir in [
 (vayelekh,'vayeilech','פרשת וילך','Vayelekh',31,(1,4,7,10,14,20,25),30,28),
 (haazinu,'haazinu','פרשת האזינו','Haazinu',32,(1,7,13,19,29,40,44),52,48),
]:
 a='shuvah_exp_torah_'+select
 condition(d,a,[('torah-reading','diaspora-parsha',select)],caption,en)
 key=k+'/quotation/deuteronomy/'+str(chapter)
 ends=tuple(v-1 for v in starts[1:])+(last,)
 for ali,(first,end_) in enumerate(zip(starts,ends),1):
  ad=child(d,'div');heading(ad,('ראשון','שני','שלישי','רביעי','חמישי','ששי','שביעי')[ali-1],f'Aliyah {ali}')
  torah_aliyah(ad,key,first,end_)
 expand_kaddish(d,a+'_half_kaddish','half')
 ad=child(d,'div');heading(ad,'מפטיר','Maftir');torah_aliyah(ad,key,maftir,last)
 close(d,a)
emit(d,[sh_hagbah,sh_haft_before])
emit(d,[haft,haft_joel,sh_after_haft,sh_torah_closing])
close(d,'shuvah_exp_torah_minyan')
emit(d,[re347])
condition(d,'shuvah_exp_torah_return_minyan',[('quorum','minyan',True)])
emit(d,[sh_return]);close(d,'shuvah_exp_torah_return_minyan')
end(ds,'shuvah_time_shacharit')

dd=child(dz,'div',corresp=shx+'/musaf')
define(shx+'/musaf','Expanded Shabbat Teshuvah Musaf')
heading(dd,'מוּסָף','Musaf')
service_scope(dd,'shuvah_time_musaf','musaf')
condition(dd,'shuvah_exp_musaf_half_kaddish',[('quorum','minyan',True)])
emit(dd,[ms_half]);close(dd,'shuvah_exp_musaf_half_kaddish')
repeat_part(dd,'shuvah_exp_musaf_repeat',ms_start,[ms_qedushah,ms_poem,ms_qedushah_close],ms_silent,
            ms_middle,ms_modim,ms_derabbanan,ms_modim_tail,ms_kohanim,ms_shalom,ms_close)
expand_kaddish(dd,'shuvah_exp_musaf_complete_kaddish','full')
expand_kaddish(dd,'shuvah_exp_musaf_mourners_kaddish','mourners')
trans(dd,u+'siddur:chol/shacharit/conclusion/aleinu')
trans(dd,u+'poem:ein_keloheinu')
end(dd,'shuvah_time_musaf')
dn=child(dz,'div',corresp=shx+'/minchah')
define(shx+'/minchah','Expanded Shabbat Teshuvah Minḥah')
heading(dn,'מִנְחָה','Minḥah')
service_scope(dn,'shuvah_time_minchah','minha')
emit(dn,[local['rh_minchah_ashrei'],local['rh_minchah_uva_letziyyon'],mn_vaani])
# Render the Torah reading requested by the printed next-portion direction.
# When the following Shabbat has a special festival reading, use the morning
# portion to distinguish the next Torah portion, not a skipped weekly date.
condition(dn,'shuvah_exp_minha_torah_minyan',[('quorum','minyan',True)])
t=child(dn,'div');heading(t,'קריאת התורה','Torah reading at Minḥah')
direction(t,'מוציאים את ספר התורה.')
trans(t,u+'siddur:chol/shacharit/torah/vayehi_binsoa')
for select,port,ed,ranges in [
 ('vayeilech','האזינו',h1,['32/1-3','32/4-6','32/7-12']),
 ('haazinu','וזאת הברכה','tanakh-miqra_al_pi_hamasorah-he',['33/1-7','33/8-12','33/13-17']),
]:
 k='shuvah_exp_minha_'+select
 condition(t,k,[('torah-reading','diaspora-parsha',select)],'פרשת '+port,'Next Torah portion')
 for index,extent in enumerate(ranges,1):
  h=child(t,'div');heading(h,('כהן','לוי','ישראל')[index-1],('First aliyah','Second aliyah','Third aliyah')[index-1])
  trans(h,u+'siddur:chol/shacharit/torah/barekhu/call',lang_he)
  trans(h,u+'siddur:chol/shacharit/torah/barekhu/response',lang_he)
  trans(h,rh+'torah/before_blessing',lang_he)
  if ed==h1:
   first_v,last_v=extent.split('/')[1].split('-')
   key=haazinu+'/quotation/deuteronomy/32'
   tr=trans(h,key+'/'+first_v,lang_he)
   tr.set('targetEnd',key+'/'+last_v)
  else:trans(h,u+'bible:deuteronomy/'+extent,ed)
  trans(h,rh+'torah/after_blessing',lang_he)
 close(t,k)
direction(t,'מחזירים את ספר התורה להיכל.')
trans(t,u+'siddur:shabbat/minchah/torah/uvenuchoh',bir)
close(dn,'shuvah_exp_minha_torah_minyan')
expand_kaddish(dn,'shuvah_exp_minha_half_kaddish','half')
d0=child(dn,'div');heading(d0,'תפלת לחש','Silent Amidah');emit(d0,[mn_start,mn_silent,mn_main,mn_modim,mn_shalom,mn_close])
d0=child(dn,'div');heading(d0,'חזרת הש״ץ','Cantor’s repetition')
condition(d0,'shuvah_exp_minha_repeat',repeat)
emit(d0,[mn_start,mn_qedushah,mn_main,mn_modim,sh_derabbanan,mn_shalom]);close(d0,'shuvah_exp_minha_repeat')
expand_kaddish(dn,'shuvah_exp_minha_complete_kaddish','full')
trans(dn,u+'siddur:chol/shacharit/conclusion/aleinu')
direction(dn,'ואין אומרים פרקים ולא ברכי נפשי במנחה דשבת זו:')
direction(dn,text(data(356,8,'a')))
end(dn,'shuvah_time_minchah')

files.append(out(f,ep,'shabbat_shuvah'))
y=safe_load((Q/'settings'/ep/'second_day_morning.yaml').read_text())
y['book'].update(file_name='shabbat_shuvah.xml',title='Prayerbook for the New Year — Shabbat Teshuvah')
y['declarations']={'opensiddur:day-of-week': {'hebrew-day': 7},
                   'opensiddur:holiday-aggregate': {'shabbat': True, 'aseret-ymei-tshuva': True},
                   'opensiddur:torah-reading': {'shabbat-shuva': True}}
y['description']='Expanded Shabbat Teshuvah from the second-day volume, with a compatible opening and the applicable Torah readings.'
# Quoted chapter headings in the borrowed opening must not take over the
# running heads of the later prayers of this standalone supplement.
y['typography']['page_header']={'odd':{'left':'{page}','right':'שַׁבַּת תְּשׁוּבָה'},
                               'even':{'left':'שַׁבַּת תְּשׁוּבָה','right':'{page}'}}
y['priority']['transclusion'].insert(1,bir)
(O/'settings'/ep/'shabbat_shuvah.yaml').write_text(safe_dump(y,allow_unicode=True,sort_keys=False))
p=W/'shuvah_stage_progress.json';v=json.loads(p.read_text())
v.update(files=sorted(set(files)),registry=context,draft_expanded_dependencies={
 'torah_opening':{'printed_directive':336,'resolves_to':172,'documentary_folio':81},
 'unprinted_sabbath_opening':bir,
 'minchah_three_aliyot':{'scan':354,'text':'כסדר השבוע','state':'sourced draft, verify in final expanded review','edition_comparisons':['https://www.hebcal.com/sedrot/haazinu','https://www.hebcal.com/sedrot/vezot-haberakhah']},
 'regional_musaf_kedushah':{'scan':350,'state':'exact omit rubric and condition still pending'}})
p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
