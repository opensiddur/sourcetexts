"""Independently check every source role label's local book-caller opt-in."""
from pathlib import Path
from lxml import etree as E
import json,hashlib,re,unicodedata
Q=Path(__file__).parent;B=Q.parent;S=B/'staged/project';r=json.loads((B/'evidence/recipe_draft.json').read_text());T='{http://www.tei-c.org/ns/1.0}';J='{http://jewishliturgy.org/ns/jlptei/2}';NS={'t':T[1:-1]};units={u['stem']:u for u in r['units']};errors=[];checks=[];nrm=lambda x:re.sub(r'\s+',' ',unicodedata.normalize('NFKD',x)).strip()
services={}
for f in S.glob('*1965-*/selichot_opening_service.xml'):
 root=E.parse(str(f)).getroot();stack=[];calls={}
 for n in root.iter():
  if n.tag==J+'declare':
   vals={}
   for fs in n.findall(T+'fs'):
    for ff in fs.findall(T+'f'):
     if len(ff):vals[(fs.get('type'),ff.get('name'))]=ff[0].get('value')
   stack.append((n.get('{http://www.w3.org/XML/1998/namespace}id'),vals))
  elif n.tag==J+'endDeclare':
   assert stack and stack[-1][0]==n.get('target','').lstrip('#');stack.pop()
  elif n.tag==J+'transclude':calls.setdefault(n.get('target').split('@')[0],[]).append({k:v for _,vals in stack for k,v in vals.items()})
 assert not stack;services[f.parent.name]=calls
for spec in r['source_performance_labels']:
 project,name=spec['file'].split('/',1);u=units[name[:-4]];target=spec.get('at_part_start')
 if not target:
  current=None;found=[]
  for seg in u['languages'][spec['language']]:
   if seg.get('corresp'):current=seg['corresp']
   if nrm(spec['before']) in nrm(' '.join(f['text'] for f in seg['fragments'])):found.append(current)
  assert len(found)==1,(spec['id'],found);target=found[0]
 calls=services[project].get(target,[]);ok=bool(calls) and all(x.get(('opensiddur:paratext','performance-rubrics'))=='true' for x in calls)
 if not ok:errors.append({'label':spec['id'],'target':target,'calls':calls})
 checks.append({'label':spec['id'],'target':target,'local_performance_true':ok})
out={'status':'pass_all_source_labels_book_local_opt_in' if not errors else 'changes_required','source_label_count':len(checks),'checks':checks,'errors':errors,'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'recipe_sha256':hashlib.sha256((B/'evidence/recipe_draft.json').read_bytes()).hexdigest(),'limits':'Source-label rendering under public defaults and decided routes is checked by full range_conditional_qa_v2.py; this checks every actual local declaration extent.'};(Q/'performance_scope_qa_report.json').write_text(json.dumps(out,indent=2)+'\n');print(out['status'],len(checks),len(errors))
