from pathlib import Path
from collections import Counter
from lxml import etree as E
import json
import yaml
from opensiddur.exporter.linear import LinearData
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.settings import load_settings,read_settings
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
from opensiddur.exporter.compiler import drop_empty_scopes,close_up_whitespace,join_split_paragraphs
r=Path(__file__).parent; project=r/'staging/project'
prefix='urn:x-opensiddur:text:'
scope=prefix+'siddur:shabbat/shacharit/shuvah/'
dest=prefix+'siddur:machzor_expanded/shabbat_shuvah/'
tmp=r/'route_checks';tmp.mkdir(exist_ok=True)
cases=[
 ('vayeilech', '2025-09-27', True, 'vayelekh', 'haazinu'),
 ('haazinu', '2026-09-19', True, 'haazinu','vezot'),
 ('private', '2026-09-19',False,None,None),
 ('friday', '2024-10-04', True, None,None),
 ('wednesday', '2025-09-24', True,None,None),
]
p='{http://jewishliturgy.org/ns/processing}'
def checks(case):
 name,date,minyan,portion,next_=case
 sh=name not in ('friday','wednesday')
 key='shabbat_shuvah' if sh else 'second_day_afternoon'
 profile=r/'staging/settings/machzor_expanded-opensiddur-he'/(key+'.yaml')
 y=yaml.safe_load(profile.read_text())
 d=y['declarations']
 d['opensiddur:gregorian-date']=dict(zip(('year','month','day'),map(int,date.split('-'))))
 d['opensiddur:location']={'latitude':40.7,'longitude':-74,'timezone':'America/New_York'}
 d['opensiddur:time']={'hour':10 if sh else 16,'minute':30,'second':0}
 d['opensiddur:quorum']={'minyan':minyan}
 if sh:d['opensiddur:recitation']={'repetition':True}
 if sh:d['opensiddur:rite']={'german':name=='haazinu','frankfurt_am_main':name=='haazinu'}
 if sh:d['opensiddur:variant']={'urn:x-opensiddur:condition:siddur:shabbat/musaf/shuvah/omit_eloheikhem':False}
 f=tmp/(name+'.yaml')
 f.write_text(yaml.safe_dump(y,allow_unicode=True,sort_keys=False))
 ld=LinearData()
 load_settings(f,linear_data=ld,project_directory=project)
 b=read_settings(f,project_directory=project,resolve_fonts=False).book
 with ReferenceDatabase(r/'compile/review.sqlite') as db:
  t=ExternalCompilerProcessor(b.project,b.file_name,linear_data=ld,reference_database=db).process()[0]
 drop_empty_scopes(t); close_up_whitespace(t); join_split_paragraphs(t)
 (tmp/(name+'.xml')).write_bytes(E.tostring(t,encoding='UTF-8'))
 values=t.xpath('//@target|//@corresp')
 def seen(urn): return any(k==urn or k.startswith(urn+'@') for k in values)
 if not sh:
  res={'avinu_malkenu':(seen(prefix+'prayer:avinu_malkenu'),name!='friday')}
 else:
  children=list(t.xpath('//*[local-name()="body"]')[0].iter())
  ix=lambda suffix:next(i for i,d in enumerate(children) if d.get('corresp')==dest+suffix)
  morning=list(children)[ix('shacharit/torah'):ix('musaf')]
  aft=list(children)[ix('minchah'):]
  targets=[d.get('target') for d in morning if E.QName(d).localname=='transclude' and d.get('target')]
  cnt=Counter(v.get('source') for v in morning if v.get('source','').startswith(prefix+'bible:deuteronomy/'))
  expected_ch={'vayelekh':31,'haazinu':32}.get(portion)
  wanted={}
  if portion:
   stop,maftir=(30,28) if portion=='vayelekh' else (52,48)
   wanted={prefix+f'bible:deuteronomy/{expected_ch}/{n}':1+(n>=maftir) for n in range(1,stop+1)}
  verses={k:v for k,v in cnt.items() if k.split('/')[-2] in ('31','32')}
  source_hits=sorted({v.split('@')[0] for v in (q.get('target','') for q in aft if E.QName(q).localname=='transclude') if 'deuteronomy/' in v})
  res={
   'torah_verses_with_maftir':(verses,wanted),
   'aliquot_blessings':(sum(v.startswith(prefix+'siddur:rosh_hashanah/torah/before_blessing') for v in targets),8 if minyan else 0),
   'before_haftarah':(sum(v.startswith(scope+'torah/haftarah_before') for v in targets),int(minyan)),
   'barekhu':(seen(scope+'barekhu'),minyan),
   'ashrei':(seen(scope+'torah/ashrei'),True),
   'no_tefillin':(seen(prefix+'prayer:tefillin/lehanniach'),False),
   'expanded_printed_page_navigation':(len(t.xpath('//*[local-name()="ref"][@type="page"]')),0),
   'next_portion':(len(source_hits),3 if minyan else 0),
  }
  study_markers=[v.split('@')[0] for v in t.xpath('//*[local-name()="transclude"]/@target')
     if v.startswith((prefix+'prayer:birkhot_hatorah/laasoq',prefix+'prayer:elohai_neshamah'))]
  first_time=['study' if z.endswith('/laasoq') else 'neshamah' for z in study_markers]
  res['german_birkhot_hatorah_slot']=(first_time,['neshamah','study'] if name=='haazinu' else ['study','neshamah'])
  barukh=next((i for i,v in enumerate(targets) if v.startswith(prefix+'siddur:rosh_hashanah/day_two/torah/torah_barukh_shenatan')),-1)
  vayehi=next((i for i,v in enumerate(targets) if v.startswith(prefix+'siddur:chol/shacharit/torah/vayehi_binsoa')),-1)
  res['vayehi_followed_by_barukh_shenatan']=(vayehi>=0 and barukh==vayehi+1,minyan)
  res['regional_elohaychem']=(seen(prefix+'siddur:shabbat/musaf/shuvah/eloheikhem_shofet'),minyan and name!='haazinu')
  if minyan:
   res['next_portion_source']=(all(('shuvah/torah/haazinu/' if next_=='haazinu' else 'bible:deuteronomy/33/') in v for v in source_hits),True)
 return {'case':name,'checks':res,'failures':[k for k,(v,w) in res.items() if v!=w]}
out=[checks(case) for case in cases]
(tmp/'results.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
print([(x['case'],x['failures']) for x in out])
assert not any(c['failures'] for c in out)
