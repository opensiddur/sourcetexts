"""Map the source blocks of scans 82–83 to existing first-day identities only."""
from copy import deepcopy
import json
from pathlib import Path
from lxml import etree
from opensiddur.importer.marmorstein_rosh_hashanah_2 import PROJECTS
from opensiddur.importer.marmorstein_rosh_hashanah_2.morning_witnesses import witness_document
from opensiddur.importer.scan.authoring import write_documents
from opensiddur.importer.util.validation import validate
r=Path('/tmp/day2-yotzer-review')
s=Path('/home/efeins/.codex/worktrees/marmorstein-day-two-sources/master/sources')
first={u['stem']:u for u in json.loads((s/'marmorstein_rosh_hashanah_1/readings.json').read_text())['units']}
pages={p['scan']:p for p in json.loads((r/'primary-82-83.json').read_text())['pages']}
blocks={n:[b['text'] for b in p['blocks']] for n,p in pages.items()}
def split_once(text,boundary):
 assert text.count(boundary)==1,(text,boundary)
 i=text.index(boundary)
 assert text[i-1]==' '
 return [text[:i-1],text[i:]]
verse_en=split_once(blocks[83][2],'Remember Thy mercy')
response_en=split_once(blocks[83][9],'Blessed art Thou')
sidebar_en=split_once(blocks[83][11],'Blessed be Him')
sidebar_en[1:]=split_once(sidebar_en[1],'Let the Lord’s Name')
contents=[
 ('yishtabbach',[blocks[82][0]],[blocks[83][0]]),
 ('morning_numbers_14_17',[blocks[82][2]],[verse_en[0]]),
 ('morning_psalm_25_6',[blocks[82][3]],[verse_en[1]]),
 ('morning_kaddish',blocks[82][5:8],blocks[83][3:6]),
 ('morning_barekhu',[blocks[82][9],blocks[82][11],*blocks[82][14:17]],[blocks[83][7],response_en[0],*sidebar_en]),
 ('yotzer_opening',[blocks[82][12]],[response_en[1]]),
 ('or_olam',[blocks[82][17]],[blocks[83][12]]),
]
by_stem={}
for stem,he,en in contents:
 original=first[stem]
 u={k:deepcopy(original[k]) for k in ('stem','urn','title','poetry','start','end','map_root') if k in original}
 u['languages']={}
 for lang,words,n in [('he',he,82),('en',en,83)]:
  parts=[]
  for i,(part,text) in enumerate(zip(original['languages'][lang],words,strict=True)):
   # The precedent supplies matching correspondence scopes only. Speaker and
   # translation alternatives are audited separately from the source payload.
   seg={k:deepcopy(part[k]) for k in ('paragraph','reference_unit','corresp','source','source_type','poetry') if k in part}
   seg['fragments']=[dict(scan=f's{n}',printed_page='34',page_start=(i==0),text=text)]
   parts.append(seg)
  u['languages'][lang]=parts
 by_stem[stem]=u
docs=[(r/'draft'/PROJECTS[lang]/(stem+'.xml'),witness_document(u,lang))
      for stem,u in by_stem.items() for lang in u['languages']]
for path in write_documents(docs,validator=validate):print(path)
(r/'draft_start_recipe.json').write_text(json.dumps({
 'status':'draft_only_pending_source_and_role_review',
 'units':list(by_stem.values()),
 'scope_notes':[
  'Neither documentary circulation nor expanded sequence is authorized by draft validation.',
  'The long congregation Barchu passage is printed in a facing sidebar. Reconcile its simultaneity and its relative position with cantor and short response before assembling expanded output.',
  'The German role labels and combined-speaker mark remain in primary and dedicated review evidence. Do not copy role labels from day one.',
  'Kaddish instructions on the facing leaves are similar but differ verbatim; the two texts are preserved in the source readings.',
 ]},ensure_ascii=False,indent=2)+'\n')
