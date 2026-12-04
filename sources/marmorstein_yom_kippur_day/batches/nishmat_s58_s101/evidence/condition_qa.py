from pathlib import Path
import json,hashlib,yaml,re,unicodedata
from lxml import etree as E
from opensiddur.exporter.linear import LinearData
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.settings import load_settings
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
b=Path(__file__).parent;p=b/'staged/project';project='prayerbook_for_the_day_of_atonement-heidenheim-1965-he';cfg=yaml.safe_load((b/'staged/settings'/project/'documentary_parallel.yaml').read_text());recipe=json.loads((b/'encoding_recipe.provisional.json').read_text());units={u['stem']:u for u in recipe['units']};out=b/'review/conditions';out.mkdir(exist_ok=True);report={}
ns={'j':'http://jewishliturgy.org/ns/jlptei/2','tei':'http://www.tei-c.org/ns/1.0'}
with ReferenceDatabase(b/'opening.sqlite') as db:
 for name in ['prayerbook_for_the_day_of_atonement-heidenheim-1965-he','prayerbook_for_the_day_of_atonement-marmorstein-1965-en']:db.sync_project(name,p)
 for name,shabbat,frankfurt in [('undecided',None,None),('shabbat_main',True,False),('weekday_main',False,False),('shabbat_frankfurt',True,True),('weekday_frankfurt',False,True)]:
  settings=json.loads(json.dumps(cfg))
  if shabbat is not None:settings['declarations'].setdefault('opensiddur:holiday-aggregate',{})['shabbat']=shabbat
  if frankfurt is not None:settings['declarations'].setdefault('opensiddur:rite',{})['frankfurt_am_main']=frankfurt
  path=out/(name+'.yaml');path.write_text(yaml.safe_dump(settings,allow_unicode=True),encoding='utf-8')
  ld=LinearData();load_settings(path,linear_data=ld,project_directory=p)
  root=ExternalCompilerProcessor(project,'index.xml',linear_data=ld,reference_database=db).process()[0]
  (out/(name+'.xml')).write_bytes(E.tostring(root,encoding='UTF-8'))
  statuses={}
  for stem,wanted in [('yotzer_hameir_weekday',shabbat is not True),('yotzer_hakol_yodukha',shabbat is not False),('el_adon',shabbat is not False),('yotzer_lael_asher_shavat',shabbat is not False),('silent_ordinary_penalties_1',frankfurt is not True),('silent_frankfurt_penalties_1',frankfurt is not False)]:
   present=bool(root.xpath('//*[@corresp=$urn]',urn=units[stem]['urn']))
   assert present==wanted,(name,stem,present,wanted)
   statuses[stem]=present
  # Local insertion conditions become ordinary words at a decided date, rather
  # than retaining marked selection wrappers. Deferred source90/91 events survive.
  q=root.xpath('//*[@corresp=$urn]',urn=units['silent_qaddeshenu']['urn']);assert q
  wrappers=sum(len(n.xpath('.//j:conditional|.//j:conditional-text',namespaces=ns)) for n in q)
  if shabbat is not None:assert wrappers==0,(name,wrappers)
  page_events=[n.get('facs') for unit in q for n in unit.xpath('.//tei:pb',namespaces=ns) if any('/page/n'+str(leaf)+'.' in n.get('facs','') for leaf in (89,90))]
  expected_events=2 if shabbat is False else 4
  assert len(page_events)>=expected_events,(name,len(page_events),expected_events)
  qtext=''.join(c for c in unicodedata.normalize('NFD',''.join(''.join(n.itertext()) for n in q)) if 'א'<=c<='ת')
  assert ('וינוחובהישראל' in qtext)==(shabbat is not False),(name,'Shabbat closing words')
  scans={n.get('facs') for n in root.xpath('//tei:pb',namespaces=ns)}
  for leaf in (89,90):assert any(re.search(r'/page/n'+str(leaf)+r'(?:[._]|$)',s) for s in scans if s),(name,leaf)
  report[name]={'routes':statuses,'qaddeshenu_unresolved_wrappers':wrappers,'source90_91_present':True,'qaddeshenu_page90_91_events':len(page_events),'xml_sha256':hashlib.sha256((out/(name+'.xml')).read_bytes()).hexdigest()}
(b/'review/condition_print.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report))
