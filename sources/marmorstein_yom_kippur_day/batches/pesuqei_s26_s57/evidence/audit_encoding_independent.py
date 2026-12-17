import json,hashlib,re,unicodedata
from pathlib import Path
from collections import defaultdict
from lxml import etree as E
b=Path('/tmp/yk-day/pesuqei_s26_s57');f=json.loads((b/'encoding_freeze.json').read_text());recipe=json.loads((b/'encoding_recipe.json').read_text());resolved=json.loads((b/'adjudication/resolved.json').read_text());ns={'t':'http://www.tei-c.org/ns/1.0','j':'http://jewishliturgy.org/ns/jlptei/2'};T='{'+ns['t']+'}';XML='{http://www.w3.org/XML/1998/namespace}';project=b/'staged/project';maps=defaultdict(lambda:defaultdict(list));errors=[]
checks={'freeze_files':len(f['files']),'freeze_mismatches':[p for p,h in f['files'].items() if hashlib.sha256(Path(p).read_bytes()).hexdigest()!=h],'source_units':len(resolved['units']),'recipe_units_equal_resolved':recipe['units']==resolved['units'],'literal_comparisons':[],'duplicate_corresp':{},'old_donor_strings':[],'invented_numbers':[],'choices':[],'scope_errors':[]}
def clean(s):return unicodedata.normalize('NFD',re.sub(r'\s+',' ',s).strip())
def words(n):
 if n.tag in (T+'note',T+'corr'):return ''
 return (n.text or '')+''.join(words(c)+(c.tail or '') for c in n)
for p in project.glob('*/*.xml'):
 r=E.parse(str(p));lang=r.getroot().get(XML+'lang');text=p.read_text()
 if 'rosh_hashanah' in text or 'mahzor-lyom-rishon' in text:checks['old_donor_strings'].append(str(p))
 for n in r.xpath('//*[@corresp]'):
  for u in n.get('corresp').split():maps[lang][u].append(str(p))
 for n in r.xpath('//t:milestone[(@unit="chapter" or @unit="verse") and @n]',namespaces=ns):checks['invented_numbers'].append([str(p),dict(n.attrib)])
 for n in r.xpath('//t:choice[t:sic]',namespaces=ns):checks['choices'].append([str(p),n.findtext(T+'sic'),n.findtext(T+'corr')])
for lang,m in maps.items():checks['duplicate_corresp'][lang]={u:ps for u,ps in m.items() if len(ps)>1}
for u in recipe['units']:
 for lang,segments in u['languages'].items():
  p=next(project.glob('*-'+lang+'/'+u['stem']+'.xml'));r=E.parse(str(p));body=r.find('.//'+T+'body');actual=clean(words(body));expected=clean(' '.join(fr['text'] for s in segments for fr in s.get('fragments',[])));checks['literal_comparisons'].append({'unit':u['stem'],'lang':lang,'equal':actual==expected,'actual_sha':hashlib.sha256(actual.encode()).hexdigest(),'expected_sha':hashlib.sha256(expected.encode()).hexdigest()})
  if actual!=expected:
   checks['literal_comparisons'][-1]['actual']=actual;checks['literal_comparisons'][-1]['expected']=expected
  milestones=r.xpath('//t:milestone',namespaces=ns)
  for i,n in enumerate(milestones):
   if n.get('unit')=='chapter' and n.get('corresp') and ':bible:' not in n.get('corresp') and not n.get('source'):checks['scope_errors'].append([str(p),'context chapter missing source',dict(n.attrib)])
  for s in segments:
   for fr in s.get('fragments',[]):
    leaf='page/n'+str(int(fr['scan'][1:])-1)+'.jpg'
    if not any(leaf in n.get('facs','') for n in r.xpath('//*[@facs]')):checks['scope_errors'].append([str(p),'missing target facs',fr['scan']])
(b/'encoding_independent_audit.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n');print({k:v for k,v in checks.items() if k not in ['literal_comparisons','choices']});print('literal failed',[(x['unit'],x['lang']) for x in checks['literal_comparisons'] if not x['equal']]);print('choices',checks['choices'])
