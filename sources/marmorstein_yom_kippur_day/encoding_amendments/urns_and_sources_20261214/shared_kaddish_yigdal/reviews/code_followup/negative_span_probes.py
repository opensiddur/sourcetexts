from unittest.mock import patch
from lxml import etree as E
from opensiddur.importer.util import divine_names as d
import json
T=d.TEI_NS;J='http://jewishliturgy.org/ns/jlptei/2';ending='and every creature indicates His grandeur and His rule.'
rows=((('en','God. Behold He is the','Master of the world',ending,None,True,False,False,False),None),)
results=[]
for title in ('Master of the world','<hi>Master of the world</hi>','Master of <hi>the world</hi>'):
 root=E.fromstring(f'<p xmlns="{T}" xmlns:j="{J}" xml:lang="en">God. Behold He is the {title} {ending} O Master of the world, hear us, Lord.</p>');words=''.join(root.itertext())
 with patch('opensiddur.importer.util.divine_name_title_context_data.REJECTED_TITLE_CONTEXTS',rows):
  d.mark_divine_names(root);names=[''.join(n.itertext())for n in root.iter(d.DIVINE_NAME)];assert names==['God','Master of the world','Lord'],(title,names);assert ''.join(root.itertext())==words;assert not d.check(root);before=E.tostring(root);d.mark_divine_names(root);assert E.tostring(root)==before
 results.append({'case':title,'status':'PASS','names':names,'text_exact':True,'idempotent':True})
# Same fixed real catalog clause isolated between genuine Name/address controls.
root=E.fromstring(f'<div xmlns="{T}" xmlns:j="{J}" xml:lang="en"><p>God.</p><p>Behold He is the Master of the world {ending}</p><p>O Master of the world, hear us, Lord.</p></div>');words=''.join(root.itertext());d.mark_divine_names(root);assert [''.join(n.itertext())for n in root.iter(d.DIVINE_NAME)]==['God','Master of the world','Lord'];assert ''.join(root.itertext())==words;assert not d.check(root);results.append({'case':'actual_catalog_strict_block','status':'PASS'})
print(json.dumps(results,indent=2))
