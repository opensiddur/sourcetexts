"""Preflight the two source poems and their paired major recitation units."""
from pathlib import Path
import json,runpy
r=Path('/tmp/day2-yotzer-review')
# Load only the helper definitions and fixture setup, not other draft renders.
ns={'__name__':'draft_helpers'}
common=(r/'draft_middle.py').read_text()
exec(compile(common[:common.index('h88=')],str(r/'draft_middle.py'),'exec'),ns)
block,separate,f_parts,PROJECTS,witness_document,write_documents,validate=(ns[k] for k in ('block','separate','f_parts','PROJECTS','witness_document','write_documents','validate'))
def poem(stem,urn,title,blocks):
 u={'stem':stem,'urn':urn,'title':title,'languages':{},'poetry':{'he':True,'en':False}}
 for lang,groups in zip(('he','en'),blocks,strict=True):
  parts=[]
  for stanza,g in enumerate(groups,1):
   if isinstance(g,tuple):g=[g]
   parts.append({'paragraph':stanza,'stanza':stanza,'reference_unit':'stanza',
    'corresp':f'{urn}/{stanza}','fragments':f_parts(g)})
  u['languages'][lang]=parts
 return u
he=[block(84,i) for i in (0,2,3,5)] + [[block(84,6),block(86,0)]] + [block(86,i) for i in (2,3,5,6)] + [block(88,i) for i in (1,2,4,5,7)]
en=[block(85,i) for i in range(4)] + [[block(85,4),block(87,0)]] + [block(87,i) for i in range(1,5)] + [block(89,i) for i in range(5)]
assert len(he)==len(en)==14
new=poem('melekh_amon','urn:x-opensiddur:text:poem:melekh_amon',{'he':'מֶלֶךְ אָמוֹן','en':'Melekh Amon'},(he,en))
ohe=[block(90,6),[block(92,0),block(92,2)],block(92,3),block(92,5),[block(92,i) for i in (6,8)],block(92,10)]
o3,o4=separate(block(93,1),'Mayest Thou preserve grace')
oen=[block(91,3),block(93,0),o3,o4,block(93,2),block(93,3)]
ofan=poem('khevodo_ihel','urn:x-opensiddur:text:poem:khevodo_ihel',{'he':'כְּבוֹדוֹ אִהֵל','en':'Khevodo Ihel'},(ohe,oen))
# Documentary metadata can annotate the whole work separately from the recited text.
ofan['citations']={'he':[{'scan':'s90','text':block(90,5)[1],'note_type':'editorial'}]}
units=[new,ofan]
docs=[(r/'draft'/PROJECTS[lang]/(u['stem']+'.xml'),witness_document(u,lang))
      for u in units for lang in u['languages']]
for path in write_documents(docs,validator=validate):print(path)
(r/'draft_poems_recipe.json').write_text(json.dumps({
 'status':'draft_only_registry_entry_and_alignment_pending','units':units,
 'notes':['Candidate distinct identity for Melekh Amon. Compare historical incipits before adding it to the registry.',
  'Melekh Amon is attested in MAAGARIM (Simon bar Isaac edition) and the Hebrew University Center for Jewish Art index (Davidson M1543). Neither supplies any prayer text or pointing here.',
  'Khevodo Ihel has six existing stanza correspondences. The English alternate shofar wording is not reflected on the facing Hebrew leaf, so its release rendering requires independent condition review.',
  'Speaker labels and fine stanzas need image and order review. This draft matches the large cohesive translated blocks, not individual source verse boundaries.']
},ensure_ascii=False,indent=2)+'\n')
