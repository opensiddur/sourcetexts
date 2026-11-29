from pathlib import Path
import json,hashlib
r=Path('/tmp/day2-yotzer-review')
s=Path('/home/efeins/.codex/worktrees/marmorstein-day-two-sources/master/sources/marmorstein_rosh_hashanah_2')
b=s/'batches/yotzer_s82_s103'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
af=b/'astra_scripture.json'
astra=read(af)
candidate=next(x for x in astra['readings'] if x['scan']==96 and x['reference'].startswith('Numbers'))
assert candidate['pending_questions']==[1026,1027]
changes={
 1026:('אֲשֶׁר־אַתֶּם זֹנִ֖ים','אֲשֶׁר־אַתֶּ֥ם זֹנִ֖ים','Merkha beside the tav’s segol.'),
 1027:('מִצְוֺ֣ת יְהֹוָה וַֽעֲשִׂיתֶ֖ם','מִצְוֺ֣ת יְהֹוָ֔ה וַֽעֲשִׂיתֶ֖ם','Zaqef qaton on vav, in addition to holam.'),
}
q=b/'human_questions_1026_1027.json'
questions=read(q)
assert [row['id'] for row in questions]==list(changes)
rows=[]
for row in questions:
 qid=row['id'];old,new,answer=changes[qid]
 assert sha(Path(row['image']))==row['sha256']
 assert candidate['text'].count(old)==1
 candidate['text']=candidate['text'].replace(old,new,1)
 row.update(status='resolved',answer=answer,applied_exact_context=new)
 rows.append(dict(id=qid,scan=96,reference='Numbers 15:39',before=old,after=new,answer=answer,image_sha256=row['sha256']))
candidate['pending_questions']=[]
candidate['notes']='Two missing accents supplied by user adjudication 1026/1027. Source dot for מצות prints to the left of consonantal vav.'
astra['status']='image_reading_evidence_with_human_adjudications'
write(af,astra)
write(r/'astra_scripture.json',astra)
write(q,questions)
write(b/'human_answers_1026_1027.json',{'status':'resolved_and_applied', 'answers':rows,'working_reading_sha256':sha(af)})
for p in (b/'checklist.json',s/'progress.json'):
 d=read(p);d['pending_user_questions']=[n for n in d['pending_user_questions'] if n not in changes]
 if 'gates' in d:
  d['gates']['adjudication']['evidence'].append('human_answers_1026_1027.json')
 else:
  d['next_work']='Complete Hebrew image decisions, exact draft realization, and independent order/condition/registry/production/PDF/HTML review. Human 1026/1027 resolved.'
 write(p,d)
