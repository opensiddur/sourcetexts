"""Compile the source alternative for three Shabbat selections in a scratch copy."""
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import product
import json,shutil,yaml
from opensiddur.exporter.linear import LinearData
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.settings import load_settings,read_settings
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
from opensiddur.exporter.compiler import close_up_whitespace,drop_empty_scopes,join_split_paragraphs
ROOT=Path('/tmp/day2-yotzer-review')
base=ROOT/'prospective_project'
P='{http://jewishliturgy.org/ns/processing}'
target='urn:x-opensiddur:text:poem:khevodo_ihel'
checks=[]
with TemporaryDirectory(prefix='day2-ofan-') as temporary:
 root=Path(temporary)
 projects=root/'project'
 shutil.copytree(base,projects)
 shutil.copytree(ROOT/'draft_condition',projects,dirs_exist_ok=True)
 forms=('Heed the sound of the blast','heed the memory of the Shofar blast')
 with ReferenceDatabase(root/'refs.sqlite') as db:
  for path in sorted(projects.iterdir()):db.sync_project(path.name,projects)
  for shabbat in [False,True,None]:
   settings=ROOT/'settings/machzor_expanded-opensiddur-he/second_day_morning.yaml'
   c=yaml.safe_load(settings.read_text())
   c.setdefault('declarations',{}).setdefault('opensiddur:holiday-aggregate',{})['shabbat']=shabbat
   f=root/'condition.yaml'
   f.write_text(yaml.safe_dump(c,sort_keys=False,allow_unicode=True))
   ld=LinearData();load_settings(f,linear_data=ld,project_directory=projects)
   book=read_settings(f,project_directory=projects,resolve_fonts=False).book
   tree=ExternalCompilerProcessor(book.project,book.file_name,linear_data=ld,reference_database=db).process()[0]
   drop_empty_scopes(tree);close_up_whitespace(tree);join_split_paragraphs(tree)
   found=[n for n in tree.iter(P+'transclude') if n.get('target')==target]
   assert len(found)==1,len(found)
   p=' '.join(' '.join(found[0].itertext()).split())
   counts=tuple(p.count(x) for x in forms)
   expected=(int(shabbat is not True),int(shabbat is not False))
   assert counts==expected,(shabbat,counts,expected)
   checks.append({'shabbat':shabbat,'english_weekday_phrase':counts[0],'english_shabbat_phrase':counts[1],'expected':list(expected),'has_parenthesis_on_shabbat_wording':'(heed the memory' in p})
report={'status':'passed_prospective_ofan_translation_conditions','checks':checks,'scope':'Prospective effective settings only. Day-two recitation and missing Hebrew variant still require independent review. Actual calendar dates are not changed.'}
(ROOT/'draft_ofan_conditions_check.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
