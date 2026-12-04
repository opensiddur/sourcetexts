from pathlib import Path
import json, sys
from lxml import etree as E
from opensiddur.exporter.linear import LinearData
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.settings import load_settings
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
from opensiddur.exporter.compiler import drop_empty_scopes, close_up_whitespace, join_split_paragraphs, merge_credits
from opensiddur.exporter.html.html import build_book
from opensiddur.exporter.pdf.pdf import export_to_pdf
from opensiddur.importer.marmorstein_yom_kippur_day import PROJECTS
from yaml import safe_dump
r=Path(__file__).parent
p=r/'staged/project'
he,en=PROJECTS['he'],PROJECTS['en']
kind=sys.argv[1]
if kind=='compile':
 with ReferenceDatabase(r/'opening.sqlite') as db:
  for name in PROJECTS.values():db.sync_project(name,p)
  for prof in ('documentary_hebrew','documentary_parallel'):
   cfg={'requires_processor': '>=0.9.0.dev0','book':{'project':he,'file_name':'index.xml','title':'Prayerbook for the Day of Atonement'},
      'declarations': {'opensiddur:paratext': {'include':True,'title-page':True}},
      'electronic':{'day':'none'},'priority':{'instructions':[he],'transclusion':[he]},
      'readings':{'errors':'printed'},'typography':{'line_numbers':{'enabled':False},'markers':{'scan_links':{'placement':'margin'}},'notes':{'anchor':'superscript'}}}
   cfg['annotations']=[he]
   if prof=='documentary_parallel':
    cfg['parallel']={'projects':[en]}
    cfg['annotations'].append(en)
   setting=r/'staged/settings'/he/(prof+'.yaml')
   setting.parent.mkdir(parents=True,exist_ok=True)
   setting.write_text(safe_dump(cfg,allow_unicode=True,sort_keys=False),encoding='utf-8')
   o=r/'exports'/prof;o.mkdir(parents=True,exist_ok=True)
   for mode in ('print','electronic'):
    ld=LinearData(defer_reader_settings=mode=='electronic')
    load_settings(setting,linear_data=ld,project_directory=p)
    d=ExternalCompilerProcessor(he,'index.xml',linear_data=ld,reference_database=db).process()[0]
    drop_empty_scopes(d);close_up_whitespace(d);join_split_paragraphs(d);merge_credits(d,ld)
    if mode=='electronic':d.set('{http://jewishliturgy.org/ns/processing}destination','electronic')
    (o/(mode+'.xml')).write_bytes(E.tostring(d,encoding='UTF-8',pretty_print=True))
   (o/'book.html').write_text(build_book(o/'electronic.xml',setting,p),encoding='utf-8')
else:
 setting=r/'staged/settings'/he/(kind+'.yaml')
 o=r/'exports'/kind
 assert export_to_pdf(o/'print.xml',o/'book.pdf',settings_file=setting,tex_output=o/'book.tex',build_dir=o/'build',project_directory=p)
