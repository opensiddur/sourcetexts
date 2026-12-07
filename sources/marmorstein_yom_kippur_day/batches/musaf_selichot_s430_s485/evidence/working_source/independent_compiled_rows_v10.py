from pathlib import Path
from lxml import etree as E
import json,re,hashlib,unicodedata,collections
B=Path(__file__).parent;F=B/'presentation_candidate';P=F/'project';T='{http://www.tei-c.org/ns/1.0}';PROC='{http://jewishliturgy.org/ns/processing}';XML='{http://www.w3.org/XML/1998/namespace}';prefix='urn:x-opensiddur:text:siddur:yom_kippur/daytime/musaf/selichot/rows/'
def text(n):
 name=E.QName(n).localname
 if name in {'note','standOff','head','fs','f','all','any','none','one','condition','teiHeader','conditional'}:return ''
 if name=='choice':
  for tag in ['abbr','sic','orig','written','read','corr','expan']:
   child=next((q for q in n if E.QName(q).localname==tag),None)
   if child is not None:return text(child)
  raise ValueError('Unclassifiedchoice')
 out=n.text or ''
 for c in n:out+=text(c)+(c.tail or '')
 return out
def norm(s):return ' '.join(unicodedata.normalize('NFKD',s).split())
def lang(n):return next((x.get(XML+'lang')for x in [n,*n.iterancestors()]if x.get(XML+'lang')),None)
expected={};rowfiles={};members=json.loads((B/'private_candidate_v10/row_membership.json').read_text(encoding='utf-8'));cache={}
for m in members:
 l=m['language'];proj='prayerbook_for_the_day_of_atonement-'+('heidenheim-1965-he'if l=='he'else'marmorstein-1965-en');file=m['pure_source']+'_service_rows.xml';key=(proj,file)
 if key not in cache:cache[key]=E.parse(str(P/proj/file))
 hits=cache[key].xpath('//*[@corresp=$row]',row=m['row']);assert len(hits)==1
 expected[(m['row'],l)]=norm(text(hits[0]));rowfiles[(m['row'],l)]=file
assert len(expected)==895
report={};errors=[]
for profile in ['documentary_hebrew','documentary_parallel']:
 p=F/'exports'/profile/'print.xml';tree=E.parse(str(p));pages={int(re.search(r'/page/n(\d+)',v).group(1))+1 for v in tree.xpath('//@facs')if re.search(r'/page/n(\d+)',v)};required=(set(range(430,476,2))|set(range(476,486)))if profile=='documentary_hebrew'else set(range(430,486));assert required<=pages,(profile,sorted(required-pages));actual={};checks=[];pairs=set();unpaired=[]
 for n in tree.xpath('//*[@corresp]'):
  row=n.get('corresp')
  if not(row.startswith(prefix)and re.search(r'/row_\d+$',row)):continue
  l=lang(n);key=(row,l);assert key not in actual,('duplicaterow',key);actual[key]=norm(text(n));assert key in expected,('unexpectedrow',key);match=actual[key]==expected[key];checks.append({'row':row,'language':l,'source_file':rowfiles[key],'word_count':len(expected[key].split()),'matches':match})
  if not match:errors.append({'profile':profile,'row':row,'language':l,'expected':expected[key],'actual':actual[key]})
  if profile!='documentary_parallel':continue
  wanted={q for u,q in expected if u==row};par=next((x for x in n.iterancestors()if x.tag==PROC+'parallel'),None)
  if wanted=={'he','en'}:
   assert par is not None and len(par)==2,('pairedrowlostparallel',row)
   for child in par:
    same=child.xpath('.//*[@corresp=$row]',row=row);assert len(same)==1,('drift',row,lang(child))
   pairs.add(row)
  else:
   assert wanted=={'he'}
   if par is not None:
    for child in par:
     if lang(child)=='en':assert not norm(text(child)),('untranslatedrowfilled',row,text(child))
   unpaired.append(row)
 wantedkeys=set(expected)if profile=='documentary_parallel'else{k for k in expected if k[1]=='he'};assert set(actual)==wantedkeys,(profile,len(actual),len(wantedkeys),list(wantedkeys-set(actual))[:3]);report[profile]={'compiled_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'new_source_scans':sorted(pages&set(range(430,486))),'checked_language_rows':len(actual),'paired_rows':len(pairs),'honest_hebrew_only_rows':len(unpaired),'checks':checks}
assert len(pairs)==367 and len(unpaired)==161
report['status']='pass'if not errors else'changes_required';report['errors']=errors;(B/'independent_compiled_row_qa_v10.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('528HE+367EN exactrowstreams;367 actualsharedpairs;161 honestuntranslatedrows;errors',len(errors));assert not errors,errors[:2]
