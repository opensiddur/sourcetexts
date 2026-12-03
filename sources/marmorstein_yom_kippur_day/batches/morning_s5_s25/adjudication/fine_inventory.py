import json,unicodedata,hashlib
from pathlib import Path
r=Path('/tmp/yk-day/morning-adjudication');d=json.loads((r/'resolved.json').read_text());rows=[]
for u in d['units']:
 for part in u['languages'].get('he',[]):
  for frag in part['fragments']:
   n=int(frag['scan'][1:])
   if n not in [20,21,22,23]:continue
   for word in frag['text'].split():
    host=None;signs=[]
    for ch in word:
     if '\u05d0'<=ch<='\u05ea':host=ch
     if '\u0591'<=ch<='\u05af' or ch=='\u05bd':signs.append({'character':ch,'unicode':f'U+{ord(ch):04X}','name':unicodedata.name(ch),'host':host})
    if signs:rows.append({'scan':n,'unit':u['stem'],'word':word,'marks':signs,'adjudication':'Primary exact encoding retained after enlarged image check; blind supplement uncertainty is not treated as absence.'})
(r/'fine_mark_inventory.json').write_text(json.dumps({'scope':[20,21,22,23],'kind':'post-blind image adjudication inventory, not a blind transcription','procedure':'Read independent full-page and enlarged fine-mark attempts, then checked target image bands and half-line tiles. Retain primary sign only where its printed shape and letter host are visible; scripture familiarity alone not evidence.','words':rows},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(len(rows))
