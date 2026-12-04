import json,re,unicodedata,difflib
from pathlib import Path
r=Path('/tmp/yk-day/morning-adjudication')
def flatten(x):
 if isinstance(x,str):return x
 if isinstance(x,list):return ' '.join(flatten(a) for a in x)
 if isinstance(x,dict):
  if 'text' in x:return flatten(x['text'])
  if 'lines' in x:return flatten(x['lines'])
  return ''
 return ''
def norm(s):return unicodedata.normalize('NFC',s).replace('׃','').replace('\u05bd','').replace('\u034f','')
for n in range(5,26):
 p=Path(f'/tmp/yk-day/primary-morning/s{n}.json');b=r/f'blind{n}.json'
 if not b.exists():continue
 a=json.loads(p.read_text());bb=json.loads(b.read_text());A=' '.join(x['text'] for x in a['blocks']);B=' '.join(flatten(x) for x in bb['blocks'] if not any(t in x.get('kind','').lower() for t in ['running','page_number','rubric','heading','translation_cue','hebrew_cue','divider','rule','reference']))
 # Hebrew main-text only
 A=' '.join(re.findall(r'[\u0590-\u05ff\u034f]+',A));B=' '.join(re.findall(r'[\u0590-\u05ff\u034f]+',B));aa=norm(A).split();bbb=norm(B).split()
 ops=[]
 for tag,i,j,k,l in difflib.SequenceMatcher(None,aa,bbb,autojunk=False).get_opcodes():
  if tag!='equal':ops.append({'tag':tag,'primary':' '.join(aa[i:j]),'blind':' '.join(bbb[k:l]),'context':' '.join(aa[max(0,i-2):min(len(aa),j+2)])})
 (r/f'diffs{n}.json').write_text(json.dumps(ops,ensure_ascii=False,indent=2),encoding='utf-8')
 print(n,len(ops),'; '.join(x['primary']+' => '+x['blind'] for x in ops))
