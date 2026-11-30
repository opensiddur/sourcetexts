"""Preflight volume-two module boundaries. No production writes or approvals."""
from copy import deepcopy
import json,re,unicodedata
from pathlib import Path
from opensiddur.importer.marmorstein_rosh_hashanah_2 import PROJECTS
from opensiddur.importer.marmorstein_rosh_hashanah_2.morning_witnesses import witness_document
from opensiddur.importer.scan.authoring import write_documents
from opensiddur.importer.util.validation import validate
r=Path('/tmp/day2-yotzer-review')
s=Path('/home/efeins/.codex/worktrees/marmorstein-day-two-sources/master/sources')
first={u['stem']:u for u in json.loads((s/'marmorstein_rosh_hashanah_1/readings.json').read_text())['units']}
pages={p['scan']:p for f in r.glob('primary-*.json') for p in json.loads(f.read_text())['pages']}
def block(n,i):
 return (n,pages[n]['blocks'][i]['text'])
def letters(text):
 return ''.join(c.casefold() for c in unicodedata.normalize('NFD',text) if c.isalpha())
def separate(row,*anchors):
 n,text=row
 words=text.split()
 keys=[letters(w) for w in words]
 indices=[0]
 for a in anchors:
  test=[letters(w) for w in a.split()]
  matches=[i for i in range(indices[-1]+1,len(keys)) if keys[i:i+len(test)]==test]
  if len(matches)!=1: raise ValueError(f'Ambiguous or missing boundary s{n}: {a}, {matches}')
  indices.append(matches[0])
 indices.append(len(words))
 return [(n,' '.join(words[a:b])) for a,b in zip(indices,indices[1:])]
def labels(row,lang,book,reference):
 n,t=row
 out=dict(text=t.strip('()'),language=lang,source='urn:x-opensiddur:text:bible:'+book+'/'+reference)
 return out
def f_parts(rows):
 return [dict(scan=f's{n}',printed_page=pages[n]['printed_page'],page_start=(i==0 or n!=rows[i-1][0]),text=t) for i,(n,t) in enumerate(rows)]
def make(stem,he,en,*,use_parts=True,map_root=None):
 orig=first[stem]
 u={k:deepcopy(orig[k]) for k in ('stem','urn','title','poetry','start','end','map_root') if k in orig}
 u['languages']={}
 if map_root is not None: u['map_root']=map_root
 for lang,groups in [('he',he),('en',en)]:
  parts=[]
  metadata=orig['languages'][lang] if use_parts else [{} for _ in groups]
  for j,(sp,g) in enumerate(zip(metadata,groups,strict=True)):
   if isinstance(g,tuple): g=[g]
   seg={k:deepcopy(sp[k]) for k in ('paragraph','reference_unit','corresp','source','source_type','chapter_corresp') if k in sp}
   seg.setdefault('paragraph',j+1)
   seg['fragments']=f_parts(g)
   parts.append(seg)
  u['languages'][lang]=parts
 return u
h88=separate(block(88,8),'מה רבו','המלך')
e89=separate(block(89,5),'How numerous')
h90=separate(block(90,0),'אל ברוך')
e91=separate(block(91,0),'O King who alone','Blessed God')
h90t=separate(block(90,1),'את־שם האל')
e91t=separate(block(91,1),'the Name of God','And all accept')
h94=separate(block(94,0),'לעשה אורים','אור חדש')
e95=separate(block(95,0),'To the Creator','Let a new light')
def verified_verse(n,i,reading):
 return n,reading
h90_isa=verified_verse(90,3,'קָד֧וֹשׁ ׀ קָד֛וֹשׁ קָד֖וֹשׁ יְיָ֣ צְבָא֑וֹת מְלֹ֥א כָל־הָאָ֖רֶץ כְּבוֹדֽוֹ:')
h92_eze=verified_verse(92,12,'בָּר֥וּךְ כְּבוֹד־יְיָ֖ מִמְּקוֹמֽוֹ:')
pairs=[
 make('yotzer_hameir',[h88[0],h88[1],[h88[2],h90[0]]],[e89[0],[e89[1],e91[0]],e91[1]]),
 make('yotzer_el_barukh',[h90[1]],[e91[2]]),
 make('yotzer_titbarakh',[h90t[0]],[e91t[0]]),
 make('yotzer_et_shem',[h90t[1],block(90,2)],[e91t[1],e91t[2]]),
 make('yotzer_qadosh',[h90_isa],[block(91,2)]),
 make('yotzer_vehaofannim',[block(92,11)],[block(93,4)]),
 make('yotzer_barukh_kevod',[h92_eze],[block(93,5)]),
 make('yotzer_lael_barukh',[[block(92,13),h94[0]],h94[1]],[[block(93,6),e95[0]],e95[1]]),
 make('yotzer_or_chadash',[h94[2]],[e95[2]]),
 make('shacharit_shema_yisrael',[block(94,5)],[block(95,3)]),
 make('shacharit_barukh_shem',[block(94,7)],[block(95,4)]),
 make('shacharit_adonai_sefatai',[block(100,4)],[block(101,4)]),
]
pairs[-3]['languages']['he'][0]['fragments'][0]['enlarged_letters']=['ע','ד']
# End with source-specific localized review, never the day-one alternate.
pairs.append(make('shacharit_amidah_avot',
 [block(100,5),*separate(block(100,6),'מלך עוזר')],
 [block(101,5),*separate(block(101,6),'O King helper')]))
pairs.append(make('shacharit_amidah_gevurot',
 [block(100,7),[block(100,8),block(102,0)],*separate(block(102,1),'ונאמן אתה')],
 [block(101,7),[block(101,8),block(103,0)],block(103,1),block(103,2)]))
h102=separate(block(102,7),'כתוב ויגבה') if False else separate(block(102,7),'ויגבה','ברוך אתה')
e103=separate(block(103,8),'exalted is','Blessed art Thou')
# This unit's established span boundaries require detailed review of quotations
# and its conclusion. Preserve the eight printed blocks for alignment preflight.
pairs.append(make('shacharit_amidah_qedushat_hashem',
 [block(102,i) for i in range(2,8)],
 [block(103,i) for i in range(3,9)],use_parts=False))
docs=[(r/'draft'/PROJECTS[lang]/(u['stem']+'.xml'),witness_document(u,lang))
      for u in pairs for lang in u['languages']]
for path in write_documents(docs,validator=validate):print(path)
(r/'draft_middle_recipe.json').write_text(json.dumps({
 'status':'draft_only_pending_source_alignment_and_registry_review','units':pairs,
 'excluded_pending_boundary_work':['Melekh Amon','Khevodo Ihel','the three extended Shema scripture modules','Emet Veyatziv and its internal quotations'],
 'notes':['These drafts never load another edition’s text. The registered correspondence metadata is reused by proven or proposed extent and must be checked independently.',
          'This is not a service spine or a statement about weekday/Shabbat selection. Complete the English-only Ofan variant review first.',
          'Biblical chapter/verse and citation-note coverage remain gates.'],
},ensure_ascii=False,indent=2)+'\n')
