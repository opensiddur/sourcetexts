from pathlib import Path
import json,hashlib
from lxml import etree
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.urn import UrnResolver
B=Path('/home/efeins/src/opensiddur-repos/output/marmorstein_rosh_hashanah_2/pesuqei_close_s64_s81/exports');old=Path('/home/efeins/src/opensiddur-repos/output/marmorstein_rosh_hashanah_2/pesuqei_s46_s63/exports');N={'t':'http://www.tei-c.org/ns/1.0','p':'http://jewishliturgy.org/ns/processing'};X='{http://www.w3.org/XML/1998/namespace}';report={'status':'prospective_compilation_checks_only','profiles':{},'night_regression':{}}
for name in ['documentary_hebrew','documentary_parallel','expanded']:
 root=etree.parse(str(B/name/'print.xml'));ns=[]
 for urn in ['urn:x-opensiddur:text:bible:psalms/150/6','urn:x-opensiddur:text:bible:exodus/15/19']:
  counts={'he':0,'en':0}
  for node in root.xpath('//*[@corresp=$urn]',urn=urn):
   lang=next((n.get(X+'lang')for n in [node,*node.iterancestors()]if n.get(X+'lang')),None)
   if lang in counts:counts[lang]+=1
  ns.append({'urn':urn,'counts':counts})
  if name=='expanded':assert counts==({'he':2,'en':1}if 'psalms' in urn else {'he':1,'en':0}),counts
 report['profiles'][name]=ns
for mode in ['print','electronic']:
 a=(old/'night_expanded'/f'{mode}.xml').read_bytes();b=(B/'night_expanded'/f'{mode}.xml').read_bytes();assert a==b,'Night regression changed '+mode;report['night_regression'][mode]={'sha256':hashlib.sha256(b).hexdigest(),'byte_identical':True}
with ReferenceDatabase(B/'references.sqlite')as db:
 res=UrnResolver(db);en='prayerbook_for_the_new_year_second_day-marmorstein-1965-en'
 assert not res.resolve('urn:x-opensiddur:text:bible:exodus/15/19@'+en)
 assert not res.resolve('urn:x-opensiddur:text:bible:psalms/136/25@'+en)
 report['english_gap_providers_zero']=['exodus/15/19','psalms/136/25']
Path('/home/efeins/src/opensiddur-repos/output/marmorstein_rosh_hashanah_2/pesuqei_close_s64_s81/compilation_qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,indent=2))
