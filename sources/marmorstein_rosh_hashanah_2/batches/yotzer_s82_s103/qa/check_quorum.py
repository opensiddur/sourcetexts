"""Test source-scope quorum behavior in an isolated prospective project."""
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import product
import json,shutil,yaml
from opensiddur.exporter.linear import LinearData
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.settings import load_settings,read_settings
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
r=Path('/tmp/day2-yotzer-review')
P='{http://jewishliturgy.org/ns/processing}'
roots='urn:x-opensiddur:text:siddur:rosh_hashanah/'
gated=[roots+x for x in ('morning_numbers_14_17','morning_psalm_25_6','morning_kaddish','morning_barekhu')]
individual=roots+'day_two/shacharit/el_melekh_neeman'
unrelated=['urn:x-opensiddur:text:prayer:yotzer_or/opening',roots+'shacharit/shema_yisrael','urn:x-opensiddur:text:prayer:emet_veyatziv']
cases=[]
with TemporaryDirectory(prefix='day2-quorum-') as temp:
 t=Path(temp)
 p=t/'project'
 shutil.copytree(r/'prospective_project',p)
 for group in ('draft_roles','draft_spine','draft_condition'):
  shutil.copytree(r/group,p,dirs_exist_ok=True)
 with ReferenceDatabase(t/'references.sqlite') as db:
  for path in p.iterdir():db.sync_project(path.name,p)
  for profile,minyan in product(['expanded','documentary_parallel'],[False,True,None]):
   source=r/'settings'/('machzor_expanded-opensiddur-he/second_day_morning.yaml' if profile=='expanded' else 'prayerbook_for_the_new_year_second_day-heidenheim-1965-he/documentary_parallel.yaml')
   config=yaml.safe_load(source.read_text())
   config.setdefault('declarations',{}).setdefault('opensiddur:quorum',{})['minyan']=minyan
   f=t/'settings.yaml';f.write_text(yaml.safe_dump(config,allow_unicode=True))
   ld=LinearData();load_settings(f,linear_data=ld,project_directory=p);bk=read_settings(f,project_directory=p,resolve_fonts=False).book
   tree=ExternalCompilerProcessor(bk.project,bk.file_name,linear_data=ld,reference_database=db).process()[0]
   found=[n.get('target','').split('@')[0] for n in tree.iter(P+'transclude')]
   calls={x:found.count(x) for x in gated+unrelated+[individual]}
   expected={**{x:int(minyan is not False) for x in gated},**{x:1 for x in unrelated},individual:int(minyan is not True)}
   assert calls==expected,(profile,minyan,calls,expected)
   cases.append({'profile':profile,'minyan':minyan,'calls':calls})
(r/'draft_quorum_check.json').write_text(json.dumps({'status':'passed_prospective_quorum_scope','cases':cases},indent=2)+'\n')
