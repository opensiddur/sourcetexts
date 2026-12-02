"""Compile structurally staged witnesses for QA; never update acceptance."""
from pathlib import Path
from opensiddur.exporter.linear import LinearData
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.settings import load_settings,read_settings
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
from opensiddur.exporter.compiler import drop_empty_scopes,close_up_whitespace,join_split_paragraphs,merge_credits
from lxml import etree as E
import json,sys
r=Path(__file__).parent; s=r/'staging';p=s/'project'
out=r/'compile';out.mkdir(exist_ok=True)
he='prayerbook_for_the_new_year_second_day-heidenheim-1965-he'
en='prayerbook_for_the_new_year_second_day-marmorstein-1965-en'
ex='machzor_expanded-opensiddur-he'
book_settings={
 'documentary_hebrew':s/'settings'/he/'documentary_hebrew.yaml',
 'documentary_parallel':s/'settings'/he/'documentary_parallel.yaml',
 'expanded_minchah':s/'settings'/ex/'second_day_afternoon.yaml',
 'expanded_shuvah':s/'settings'/ex/'shabbat_shuvah.yaml',
}
q=['prayerbook_for_the_new_year-heidenheim-1965-he','hasiddur_hashalem-birnbaum-1949-he','tanakh-miqra_al_pi_hamasorah-he',he,en,ex]
with ReferenceDatabase(out/'review.sqlite') as db:
 for k in q:db.sync_project(k,p)
 for n in sys.argv[1:]:
  setting=book_settings[n];(out/n).mkdir(exist_ok=True)
  manifest={}
  for mode in ('print','electronic'):
   ld=LinearData(defer_reader_settings=mode=='electronic')
   load_settings(setting,linear_data=ld,project_directory=p)
   spec=read_settings(setting,project_directory=p,resolve_fonts=False).book
   root=ExternalCompilerProcessor(spec.project,spec.file_name,linear_data=ld,reference_database=db).process()[0]
   drop_empty_scopes(root);close_up_whitespace(root);join_split_paragraphs(root);merge_credits(root,ld)
   if mode=='electronic':root.set('{http://jewishliturgy.org/ns/processing}destination','electronic')
   f=out/n/(mode+'.xml');f.write_bytes(E.tostring(root,encoding='UTF-8',pretty_print=True))
   manifest[mode]=str(f); print(f,flush=True)
  (out/n/'manifest.json').write_text(json.dumps({'settings':str(setting),**manifest},indent=2)+'\n')
