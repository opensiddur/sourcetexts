from pathlib import Path
import json, re, unicodedata as ud
from difflib import SequenceMatcher
r=Path('/tmp/day2-yotzer-review')
def read(path): return json.loads(path.read_text())
def page_id(p): return p.get('scan',p.get('scan_page'))
def block_text(b):
 if isinstance(b.get('text'),str): return b['text']
 lines=b.get('lines',[])
 if isinstance(lines,list): return ' '.join(l if isinstance(l,str) else l.get('text','') for l in lines if isinstance(l,(str,dict)))
 return lines if isinstance(lines,str) else ''
def base(s):
 return ''.join(c for c in ud.normalize('NFD',s).casefold() if ud.category(c)[0] in 'LN')
def tokens(p):
 vals=[]
 for j,b in enumerate(p['blocks']):
  k=b.get('kind','')
  if k in {'running_head','running_header','page_number','page_numbers'}: continue
  words=re.findall(r'[^\s־–—]+',block_text(b))
  for i,w in enumerate(words):
   key=base(w)
   if key: vals.append({'block':j,'token':i,'printed_candidate':w,'base':key})
 return vals
primary={page_id(p):p for f in r.glob('primary-*.json') for p in read(f)['pages']}
d=Path('/home/efeins/.codex/worktrees/marmorstein-day-two-sources/master/sources/marmorstein_rosh_hashanah_2/independent/yotzer_s82_s103')
blind={page_id(p):p for f in d.glob('*/reading.json') for p in (read(f).get('scans') or read(f)['pages'])}
assert sorted(primary)==sorted(blind)==list(range(82,104))
comparisons=[]
for n in sorted(primary):
 a,b=tokens(primary[n]),tokens(blind[n])
 diff=SequenceMatcher(a=[t['base'] for t in a],b=[t['base'] for t in b],autojunk=False)
 out=[]
 for tag,i,j,k,l in diff.get_opcodes():
  if tag=='equal':
   for x,y in zip(a[i:j],b[k:l],strict=True):
    if ud.normalize('NFD',x['printed_candidate'])!=ud.normalize('NFD',y['printed_candidate']):
     out.append({'type':'same_base_different_form','primary':[x],'blind':[y]})
  else:
   out.append({'type':'unmatched_base_or_segmentation','primary':a[i:j],'blind':b[k:l]})
 comparisons.append({'scan':n,'primary_word_tokens':len(a),'blind_word_tokens':len(b),'differences':out})
payload={'status':'candidate_differences_only','method':'Whole-scan token alignment of ordered text blocks. Matches use lowercased letters/digits without combining marks; same-base source spelling and punctuation are retained for inspection. Grouping, speaker cues, split maqafs and second-reader inline labels can produce false positives. This is not adjudication and can miss disagreements about standalone punctuation, organization and annotation roles. Return to the scan for each decision.','scans':comparisons}
(r/'comparison_index.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n')
for p in comparisons:
 print(p['scan'],p['primary_word_tokens'],p['blind_word_tokens'],len(p['differences']))
