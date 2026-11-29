from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,copy
B=Path('/home/efeins/.codex/worktrees/marmorstein-day-two-sources/master/sources/marmorstein_rosh_hashanah_2/batches/pesuqei_close_s64_s81')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=B/'working/adjudicated_pages.json';before=sha(p);d=json.loads(p.read_text(encoding='utf-8'));old=copy.deepcopy(d);hits=0
for page in d['pages']:
 if page['scan']==72:
  for block in page['blocks']:
   hits+=block['text'].count('וְכָרוֹת֙');block['text']=block['text'].replace('וְכָרוֹת֙','וְכָרוֹת')
   block['lines']=[line.replace('וְכָרוֹת֙','וְכָרוֹת')for line in block['lines']]
 if page['scan']in[72,80]:page['uncertainties']=[]
assert hits==1,hits
for a,z in zip(old['pages'],d['pages']):
 for b,c in zip(a['blocks'],z['blocks']):
  expected=b['text'].replace('וְכָרוֹת֙','וְכָרוֹת')if a['scan']==72 else b['text']
  assert c['text']==expected
assert not any(p.get('uncertainties')for p in d['pages'])
d['status']='All source marks adjudicated; user1024/1025 confirm printing blemishes. Final independent hash closure pending.'
write(p,d)
record={'status':'resolved','resolved_utc':datetime.now(timezone.utc).isoformat(),'answers':[{'question':1024,'scan':80,'answer':'printing blemish','application':'Continue omitting the separate diagonal after ברכי; no prayer text changes.'},{'question':1025,'scan':72,'answer':'printing blemish','old_text':'וְכָרוֹת֙','new_text':'וְכָרוֹת','application':'Remove provisional U+0599 from this exact occurrence only.'}],'before_adjudicated_pages_sha256':before,'after_adjudicated_pages_sha256':sha(p),'other_prayer_text_unchanged':True,'unresolved_readings':[]};write(B/'human_answers_1024_1025.json',record)
p=B/'human_questions.json';q=json.loads(p.read_text(encoding='utf-8'));q['resolved_questions']=q.pop('open_questions');q['open_questions']=[]
for item in q['resolved_questions']:item.update(status='resolved',answer='printing blemish',resolution_record='human_answers_1024_1025.json')
write(p,q)
print('Applied both user answers; one provisional accent removed; all other source text unchanged.')
