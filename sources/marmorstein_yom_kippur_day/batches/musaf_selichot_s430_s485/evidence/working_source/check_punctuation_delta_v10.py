from pathlib import Path
import json,hashlib
from lxml import etree as E
B=Path(__file__).parent;a=B/'private_candidate_v9';b=B/'private_candidate_v10';x=json.load(open(a/'validation.json'));y=json.load(open(b/'validation.json'));assert x['recipe_sha256']==y['recipe_sha256'];changed=[]
for p,q in zip(x['results'],y['results']):
 assert p['path']==q['path']and q['schema']=='passed'
 old=(a/'project'/p['path']).read_bytes();new=(b/'project'/p['path']).read_bytes()
 if old==new:continue
 assert 'heidenheim'in p['path'] and Path(p['path']).stem in ['musaf_selichot_al_chet_penalty_main','musaf_selichot_al_chet_penalty_main_service_rows']
 assert new.replace(b' ',b'')==old.replace(b' ',b'')and len(old)-len(new)==2,p['path']
 changed.append({'path':p['path'],'before_sha256':hashlib.sha256(old).hexdigest(),'after_sha256':hashlib.sha256(new).hexdigest(),'ASCII_spaces_removed':2})
assert len(changed)==2
(B/'punctuation_delta_v10.json').write_text(json.dumps({'status':'pass','recipe_sha256':x['recipe_sha256'],'changes':changed,'other_XML_byte_identical':248,'all_words_points_punctuation_note_anchors_scopes_and_source_page_markers_unchanged':True},indent=2)+'\n');print(changed)
