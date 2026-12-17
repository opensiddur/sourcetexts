from pathlib import Path
import json,unicodedata,yaml
from lxml import etree as E
from opensiddur.exporter.linear import LinearData
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.settings import load_settings
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
from opensiddur.exporter.compiler import drop_empty_scopes,close_up_whitespace,join_split_paragraphs,merge_credits
r=Path('/tmp/yk-day');project='prayerbook_for_the_day_of_atonement-heidenheim-1965-he';settings=yaml.safe_load((r/'staged/settings'/project/'documentary_parallel.yaml').read_text(encoding='utf-8'));out=r/'morning-review/condition-settings';out.mkdir(exist_ok=True);report={}
def plain(s):return ''.join(c for c in unicodedata.normalize('NFD',s) if not unicodedata.combining(c)).replace(' ','')
with ReferenceDatabase(r/'opening.sqlite') as db:
 for key,value in [('unknown',None),('shabbat',True),('weekday',False)]:
  cfg=json.loads(json.dumps(settings))
  if value is not None:cfg.setdefault('declarations',{}).setdefault('opensiddur:holiday-aggregate',{})['shabbat']=value
  path=out/(key+'.yaml');path.write_text(yaml.safe_dump(cfg,allow_unicode=True,sort_keys=False),encoding='utf-8')
  ld=LinearData();load_settings(path,linear_data=ld,project_directory=r/'staged/project')
  tree=ExternalCompilerProcessor(project,'index.xml',linear_data=ld,reference_database=db).process()[0]
  drop_empty_scopes(tree);close_up_whitespace(tree);join_split_paragraphs(tree);merge_credits(tree,ld)
  (out/(key+'.xml')).write_bytes(E.tostring(tree,encoding='UTF-8'))
  text=plain(''.join(tree.itertext()));present='וביוםהשבת' in text
  assert present==(value is not False),(key,present)
  nodes=tree.xpath('//*[@corresp="urn:x-opensiddur:text:prayer:qorbanot/musaf/shabbat"]')
  report[key]={'offering_present':present,'section_nodes':len(nodes),'condition_wrappers':[E.QName(a).localname for n in nodes for a in n.iterancestors() if 'conditional' in E.QName(a).localname.lower()]}
(r/'morning-review/condition_print.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(report)
