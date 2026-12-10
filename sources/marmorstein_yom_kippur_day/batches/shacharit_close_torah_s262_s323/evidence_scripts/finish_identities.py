from pathlib import Path
import json
from copy import deepcopy
B=Path(__file__).parent;p=B/'recipe_draft.json';r=json.loads((B/'recipe_preidentity_draft.json').read_text(encoding='utf-8'));u={x['stem']:x for x in r['units']}
for key in ['amarti_laposheim','confession_hinneh','torah_vayehi_binsoa','torah_ribbono_malle','hayom_teamtzeinu_closing']:
 u[key]['root_claim_languages']=[]
 u[key]['whole_provider_limitation']='Only the printed bounded selection is witnessed; existing canonical work has longer established extent.'
for lang,groups in u['amarti_laposheim']['reference_groups'].items():
 keys=['alef','bet','gimel','dalet','shin_1','shin_2','tav_1','tav_2'];assert len(groups)==8
 for group,key in zip(groups,keys):group['corresp']=u['amarti_laposheim']['urn']+'/acrostic_'+key
# Complete canonical assemblages reuse literal source modules, without a second service performance.
r['canonical_wrappers']=[
 {'stem':'torah_vayehi_binsoa_complete','urn':'urn:x-opensiddur:text:prayer:vayehi_binsoa','source_keys':['torah_vayehi_binsoa','torah_barukh_shenatan'],'title':{'he':'ויהי בנסוע','en':'When the Ark Set Forward'}},
 {'stem':'torah_ribbono_malle_complete','urn':'urn:x-opensiddur:text:prayer:ribbono_shel_olam/malle_mishalot','source_keys':['torah_ribbono_malle','torah_yihyu_leratzon','torah_vaani_tefillati'],'title':{'he':'רבונו של עולם מלא משאלות','en':'Master of the Universe, Fulfil Our Petitions'}}]
# Map only complete established Hayom parts; the response Amens stay outside.
for lang,segs in u['hayom_teamtzeinu_closing']['languages'].items():
 groups=u['hayom_teamtzeinu_closing']['reference_groups'][lang]
 for index,suffix in [(0,'1'),(2,'2'),(4,'3'),(6,'4'),(8,'21'),(10,'teqabbel'),(14,'23'),(15,'24')]:
  group=next(g for g in groups if g['members']==[segs[index]['corresp']]);group['corresp']='urn:x-opensiddur:text:poem:hayom_teamtseinu/'+suffix
# Metz reverses the two preceding blocks while the common conclusion stays last.
keys=['confession_invocation_al_tira','confession_al_tira','confession_hinneh','confession_invocation_amarti','amarti_laposheim']
items=[i for i in r['order']if i['key']in keys];hashivenu=next(i for i in r['order']if i['key']=='confession_hashivenu')
first=min(r['order'].index(i)for i in items);r['order']=[i for i in r['order']if i not in items and i is not hashivenu]
branches=[]
for metz,sequence in [(False,items+[hashivenu]),(True,[hashivenu]+items)]:
 for original in sequence:
  item=deepcopy(original);item['conditions']=item.get('conditions',[])+[{'type':'opensiddur:rite','features':{'metz':metz}}]
  for span in item['ranges']:
   span['alignment_corresp']+=('/metz_order'if metz else'/ordinary_order')
  item['route_occurrence']='metz'if metz else'ordinary';branches.append(item)
r['order'][first:first]=branches
r['pending']=['independent generated encoding/identity/order acceptance','final PDF and HTML acceptance']
r['status']='provisional_all_human_readings_and_order_settled_pending_generated_acceptance'
r['identity_scope_decisions']={'amarti':'Eight complete selected stanza units use explicit acrostic keys; whole-work root not supplied. Prefix exception requires laposheim with one p.','hinneh':'One Psalm121:4 excerpt, not the complete existing bedtime sequence.','hayom':'Seven selected calls plus canonical23/24 coda, not a full22-letter alphabet.','assemblies':'Vayehi and Malle complete existing scopes are separately reusable assemblies of actual printed words, not additional performances.'}
(B/'recipe_pre_source_details.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Applied reviewed partial/complete canonical scopes and selected stanza parts.')
