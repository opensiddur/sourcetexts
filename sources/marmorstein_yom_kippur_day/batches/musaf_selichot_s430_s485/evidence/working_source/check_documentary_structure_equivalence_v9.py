from pathlib import Path
import json,hashlib
B=Path(__file__).parent;old=B/'private_candidate_v7';new=B/'private_candidate_v9';a=json.loads((old/'validation.json').read_text());b=json.loads((new/'validation.json').read_text());assert len(a['results'])==len(b['results'])==250
same=[];changed=[];documentary=[]
for x,y in zip(a['results'],b['results']):
 assert x['path']==y['path'] and x['schema']==y['schema']=='passed'
 p=x['path'];equal=(old/'project'/p).read_bytes()==(new/'project'/p).read_bytes();(same if equal else changed).append(p)
 if 'service_rows'in p or p.endswith('musaf_selichot_service.xml'):
  documentary.append(p);assert equal,p
# source rendering owns 124 files; 124 documentary rows plus two service entries.
assert len(documentary)==126 and len(same)+len(changed)==250
assert (old/'row_membership.json').read_bytes()==(new/'row_membership.json').read_bytes()
report={'status':'pass','recipe_sha256':b['recipe_sha256'],'new_XML':250,'byte_identical_documentary_XML':documentary,'all_same_XML':same,'changed_pure_source_XML':changed,'row_membership_byte_identical':True,'pure_source_changes_limited_to_reviewed_hierarchy':str(B/'pure_structure_delta_v9.json')}
(B/'documentary_structure_equivalence_v9.json').write_text(json.dumps(report,indent=2)+'\n');print('126 documentary XML + all memberships byte-identical;',len(changed),'pure-source files corrected')
