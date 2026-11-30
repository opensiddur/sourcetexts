"""Build draft per-verse Shema witnesses and verify the actual page splits."""
from functools import partial
from pathlib import Path
import json,re,runpy
r=Path('/tmp/day2-yotzer-review')
# Reuse standalone draft coordinate helpers without rendering the other modules.
common=runpy.run_path(str(r/'draft_middle.py'))
make,block,separate=map(common.__getitem__,('make','block','separate'))
PROJECTS,witness_document,write_documents,validate=map(common.__getitem__,('PROJECTS','witness_document','write_documents','validate'))
def verses(row):
 n,text=row
 return [(n,t.strip()) for t in re.findall(r'[^:]+(?::|$)',text) if t.strip()]
def citations(unit,reference,he,en):
 unit['citations']={lang:[dict(scan=f's{n}',text=t,reference='urn:x-opensiddur:text:bible:'+reference)]
                     for lang,(n,t) in [('he',he),('en',en)]}
 return unit
h6a=verses(block(94,8))
h6b=verses(block(96,0))
e6a=separate(block(95,5),'These words which','You shall inculcate','You shall bind')
e6b=separate(block(97,0),'You shall write')
assert len(h6a)==4 and len(h6b)==2
d6=make('shacharit_deuteronomy_6_5_to_9',h6a[:3]+[[h6a[3],h6b[0]],h6b[1]],
        e6a[:3]+[[e6a[3],e6b[0]],e6b[1]])
d11=citations(make('shacharit_deuteronomy_11_13_to_21',verses(block(96,2)),
 separate(block(97,2),'that I will grant','I will give','Take care','For then the wrath','Lay these words','Teach them to','You shall write','so that your days')),'deuteronomy/11/13',block(96,1),block(97,1))
hna=verses(block(96,4))
hnb=verses(block(98,0))
ena=separate(block(97,4),'Speak to the children','They shall be','Thus may you remember')
enb=separate(block(99,0),'I am the Lord your God who')
assert len(hna)==4 and len(hnb)==2
num=citations(make('shacharit_numbers_15_37_to_41',hna[:3]+[[hna[3],hnb[0]],hnb[1]],
 ena[:3]+[[ena[3],enb[0]],enb[1]]),'numbers/15/37',block(96,3),block(97,3))
shema=citations(make('shacharit_shema_yisrael',[block(94,5)],[block(95,3)]),'deuteronomy/6/4',block(94,4),block(95,2))
shema['languages']['he'][0]['fragments'][0]['enlarged_letters']=['ע','ד']
# Keep the continuous prayer in both languages while retaining proven quote extents.
h98=separate(block(98,4),'ויכסו מים','על־זאת')
e99=separate(block(99,3),'Then the waters','Thereupon those')
h100=separate(block(100,0),'משה ובני ישראל')
e101=separate(block(101,0),'Moses and the children')
h_shirah=separate(block(100,2),'יי ימלך')
e_shirah=separate(block(101,2),'the Lord reigns')
h_tzur=separate(block(100,3),'גאלנו יי','ברוך אתה')
e_tzur=separate(block(101,3),'Our Redeemer','Blessed art Thou')
emet=make('emet_veyatziv',[block(98,2),block(98,3),*h98[:2],[h98[2],h100[0]],h100[1],block(100,1),*h_shirah,*h_tzur],
 [block(99,1),block(99,2),*e99[:2],[e99[2],e101[0]],e101[1],block(101,1),*e_shirah,*e_tzur])
units=[shema,d6,d11,num,emet]
docs=[(r/'draft'/PROJECTS[lang]/(u['stem']+'.xml'),witness_document(u,lang))
      for u in units for lang in u['languages']]
for path in write_documents(docs,validator=validate):print(path)
(r/'draft_shema_recipe.json').write_text(json.dumps({
 'status':'draft_only_pending_exact_source_and_recitation_review', 'units':units,
 'notes':['Render from provisional image readings only. Do not assume any accent omitted in these drafts is absent from the printed scan.',
 'All three printed biblical citations are anchored notes; the source spellings and parentheses remain in readings.',
 'Shema reuse needs comparison with earlier second-night providers. Preserve contextual identities and avoid replacing a prior occurrence.',
 'Place-specific El Melekh Neeman, whisper, and the joining-alef instruction have not yet been integrated into these prayer files.'],
},ensure_ascii=False,indent=2)+'\n')
