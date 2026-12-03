import json,re,unicodedata,difflib
from pathlib import Path
r=Path('/tmp/yk-day/pesuqei_s26_s57');out=r/'adjudication';out.mkdir(exist_ok=True)
primary=json.loads((r/'primary.json').read_text(encoding='utf-8'))
pages={i:[] for i in range(26,58)}
for u in primary['units']:
 for lang,segments in u['languages'].items():
  for seg in segments:
   for f in seg['fragments']:
    n=int(f['scan'][1:]);pages[n].append({'unit':u['stem'],'lang':lang,'text':f['text'],'segment':seg.get('corresp')})
def textval(x):
 if isinstance(x,str):return x
 if isinstance(x,list):return ' '.join(textval(v) for v in x)
 if isinstance(x,dict):
  if 'right' in x and 'left' in x:return textval(x['right'])+' '+textval(x['left'])
  if 'text' in x and x['text'] is not None:return textval(x['text'])+(' '+textval(x['refrain']) if 'refrain' in x else '')
  for k in ['lines','text_lines','printed_lines','verses','hebrew','transcription']:
   if k in x:return textval(x[k])
 return ''
def norm(s):return unicodedata.normalize('NFC',s).replace('\u05bd','').replace('\u034f','').replace('׃','')
for n in range(26,58):
 p=Path(f'/tmp/yk-day/blind_s{n}.json')
 if not p.exists() or not p.stat().st_size:continue
 raw=json.loads(p.read_text(encoding='utf-8'));s=raw.get('result','');a=s.find('{');z=s.rfind('}')
 try:b=json.loads(s[a:z+1]);(out/f'blind{n}.json').write_text(json.dumps(b,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 except Exception as e:print(n,'ERROR',s[:100]);continue
 blocks=b.get('blocks',b.get('lines',[]))
 if isinstance(blocks,dict):blocks=list(blocks.values())
 main=[]
 for x in blocks:
  if isinstance(x,dict) and (str(x.get('kind',x.get('type',''))).lower().startswith(('running_head','page_number','chapter_marker')) or any(v in str(x.get('kind',x.get('type',''))).lower() for v in ['heading','reference_only','cue','rubric','divider','rule','citation'])):continue
  main.append(textval(x))
 A=' '.join(x['text'] for x in pages[n]);B=' '.join(main)
 if n%2==0:
  aa=norm(' '.join(re.findall(r'[\u0590-\u05ff\u034f]+',A))).split();bb=norm(' '.join(re.findall(r'[\u0590-\u05ff\u034f]+',B))).split()
 else:
  def e(s):return re.sub(r'-\s*\n\s*','',re.sub(r'[\u0590-\u05ff]+','',s)).replace('’',"'").split()
  aa=e(A);bb=e(B)
 ops=[]
 for tag,i,j,k,l in difflib.SequenceMatcher(None,aa,bb,autojunk=False).get_opcodes():
  if tag!='equal':ops.append({'type':tag,'primary':' '.join(aa[i:j]),'blind':' '.join(bb[k:l]),'context':' '.join(aa[max(0,i-2):min(len(aa),j+2)])})
 (out/f'diff{n}.json').write_text(json.dumps(ops,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(n,len(aa),len(bb),len(ops),'; '.join(x['primary']+' => '+x['blind'] for x in ops)[:1600])
(out/'primary_pages.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
