from pathlib import Path
import json, sys, os
from lxml import etree as E
from opensiddur.exporter.linear import LinearData
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.settings import load_settings
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
from opensiddur.exporter.compiler import drop_empty_scopes, close_up_whitespace, join_split_paragraphs, merge_credits
from opensiddur.exporter.html.html import build_book
from opensiddur.exporter.pdf.pdf import export_to_pdf
from opensiddur.importer.marmorstein_yom_kippur_day import PROJECTS
from yaml import safe_dump, safe_load
r=Path(__file__).parent
p=Path(os.environ.get('YK_RELEASE_PROJECT',r/'staged/project')).resolve()
he,en=PROJECTS['he'],PROJECTS['en']
kind=sys.argv[1]
if kind=='compile':
 with ReferenceDatabase(r/'release_references.sqlite') as db:
  for name in PROJECTS.values():db.sync_project(name,p)
  for prof in ('documentary_hebrew','documentary_parallel'):
   cfg=safe_load((r/'frozen_settings'/he/(prof+'.yaml')).read_text())
   setting=r/'release_settings'/he/(prof+'.yaml')
   setting.parent.mkdir(parents=True,exist_ok=True)
   setting.write_text(safe_dump(cfg,allow_unicode=True,sort_keys=False),encoding='utf-8')
   o=r/'exports_release'/prof;o.mkdir(parents=True,exist_ok=True)
   for mode in ('print','electronic'):
    ld=LinearData(defer_reader_settings=mode=='electronic')
    load_settings(setting,linear_data=ld,project_directory=p)
    d=ExternalCompilerProcessor(he,'index.xml',linear_data=ld,reference_database=db).process()[0]
    drop_empty_scopes(d);close_up_whitespace(d);join_split_paragraphs(d);merge_credits(d,ld)
    if mode=='electronic':d.set('{http://jewishliturgy.org/ns/processing}destination','electronic')
    (o/(mode+'.xml')).write_bytes(E.tostring(d,encoding='UTF-8',pretty_print=True))
   (o/'book.html').write_text(build_book(o/'electronic.xml',setting,p),encoding='utf-8')
else:
 setting=r/'release_settings'/he/(kind+'.yaml')
 o=r/'exports_release'/kind
 assert export_to_pdf(o/'print.xml',o/'book.pdf',settings_file=setting,tex_output=o/'book.tex',build_dir=o/'build',project_directory=p)
