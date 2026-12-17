from pathlib import Path
import hashlib,json,re,subprocess
from lxml import etree
R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master'); C=Path('/tmp/yigdal_refresh_20261215')
roots={'R':R,'S':Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master'),'P':Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master')}
T='{http://www.tei-c.org/ns/1.0}';J='{http://jewishliturgy.org/ns/jlptei/2}'; old='urn:x-opensiddur:text:poem:yigdal_daniel';base='urn:x-opensiddur:text:poem:yigdal'
sha=lambda b:hashlib.sha256(b).hexdigest()
providers=[]; refs=[]
for p in (roots['P']/'project').glob('*/*.xml'):
 b=p.read_bytes()
 if b'yigdal' not in b: continue
 tree=etree.fromstring(b); body=tree.find('.//'+T+'body')
 if body is None: continue
 canonical=[{'tag':etree.QName(n).localname,'unit':n.get('unit'),'corresp':n.get('corresp'),'xpath':n.getroottree().getpath(n)} for n in body.iter() if n.get('corresp','').startswith(base)]
 if not canonical: continue
 scopes={}; active=None; events=[]
 for ev,n in etree.iterwalk(body,events=('start','end')):
  ancestors=([n]+list(n.iterancestors())) if ev=='start' else list(n.iterancestors())
  excluded=any(a.tag in (T+'note',T+'head',T+'fs',T+'standOff') for a in ancestors)
  if ev=='start' and n.tag==T+'milestone' and n.get('unit')=='stanza':
   active=n.get('corresp'); scopes.setdefault(active,[]) if active else None
  if not excluded and ev=='start' and (n.tag in (T+'choice',J+'option',J+'conditional',J+'endConditional',J+'declare',J+'endDeclare',T+'pb')):
   events.append({'active':active,'tag':etree.QName(n).localname,'attributes':dict(n.attrib),'xpath':n.getroottree().getpath(n)})
  txt=n.text if ev=='start' else n.tail
  if not excluded and active and txt:scopes[active].append(txt)
 providers.append({'path':str(p.relative_to(roots['P'])),'sha256':sha(b),'language':tree.get('{http://www.w3.org/XML/1998/namespace}lang'),'correspondences':canonical,'scopes':{k:' '.join(''.join(v).split()) for k,v in scopes.items()},'events':events,'body_text':' '.join(''.join(body.itertext()).split())})
# rg tracked + untracked relevant text, no ignored archives; exact-root and sibling references retained separately
pat=re.compile(r'(?:(?:urn:x-opensiddur:text:)?(?:poem|condition):yigdal[^\s"<>\]\[{};,]*|yigdal_daniel)')
for repo,root in roots.items():
 paths=subprocess.run(['rg','-l','yigdal',str(root),'--glob','!*.lock','--glob','!*.svg','--glob','!*.css','--glob','!*.html'],capture_output=True,text=True).stdout.splitlines()
 for path in paths:
  p=Path(path)
  # R recursion contains submodules, avoid duplicate ownership
  if repo=='R' and any(x in p.relative_to(root).parts for x in ('sourcetexts','opensiddur-projects')):continue
  try:b=p.read_bytes();s=b.decode('utf8')
  except (UnicodeError,OSError):continue
  hits=[]
  for i,line in enumerate(s.splitlines(),1):
   matches=pat.findall(line)
   if matches:hits.append({'line':i,'matches':matches,'text':line[:1500]})
  if hits:refs.append({'repo':repo,'path':str(p.relative_to(root)),'sha256':sha(b),'hits':hits})
regs=[]
for p in (R/'specs/urn_registry').glob('*.jsonl'):
 for i,l in enumerate(p.read_text().splitlines(),1):
  if 'yigdal' in l:regs.append({'file':str(p.relative_to(R)),'line':i,'record':json.loads(l)})
for name,data in [('providers.json',providers),('references.json',refs),('registry.json',regs)]: (C/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
with (C/'exact_scopes.txt').open('w') as f:
 for p in providers:
  if any(x['corresp']==old or x['corresp'].startswith(old+'/') for x in p['correspondences']):
   f.write('\n'+p['path']+' '+p['sha256']+'\n')
   for k,v in p['scopes'].items():f.write(k+'\n'+v+'\n')
print(json.dumps({'providers':len(providers),'references_files':len(refs),'registry_records':len(regs),'exact_providers':[p['path'] for p in providers if any(x['corresp']==old or x['corresp'].startswith(old+'/') for x in p['correspondences'])]},indent=2))
