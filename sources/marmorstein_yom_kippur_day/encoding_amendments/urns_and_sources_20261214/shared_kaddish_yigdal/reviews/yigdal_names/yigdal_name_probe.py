from pathlib import Path
from lxml import etree as E
import json,hashlib,re,unicodedata
from opensiddur.importer.util.divine_name_context_data import CONTEXT_NAMES,EDITION_CONTEXT_NAMES
from opensiddur.importer.util.divine_names import _context_skipped,_language,_project_for_field,skeleton
from opensiddur.importer.util.divine_name_contexts import context_matches,text_fields,BLOCKS
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master');provs=json.loads((C/'yigdal_scope_review_current/providers.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();norm=lambda s:''.join(c for c in unicodedata.normalize('NFKD',s)if not unicodedata.combining(c));J='{http://jewishliturgy.org/ns/jlptei/2}divineName';out=[];existing=[]
for pr in provs:
 p=P/pr['path'];root=E.parse(str(p)).getroot();project=p.parent.name
 for n in root.iter(J):
  text=''.join(n.itertext());sk=skeleton(text);english=text=='Master of the world';hebrew=sk in ['ראשון','אדון','אדון עולם'];
  if not(english or hebrew):continue
  block=next((a for a in n.iterancestors()if a.tag in BLOCKS),None)
  if block is None:continue
  ctx=''.join(block.itertext());lo,hi=text_fields(block)[1][n];before=ctx[:lo];after=ctx[hi:]
  if not(english and re.search(r'Behold He is the\s*$',before)or hebrew and ('קדמון'in norm(before)and sk=='ראשון'or re.search(r'הנו\s*$',norm(before)))):continue
  existing.append({'path':pr['path'],'sha256':sha(p),'xpath':root.getroottree().getpath(n),'text':text,'context':ctx,'before':before,'after':after,'owner_corresp':[a.get('corresp')for a in n.iterancestors()if a.get('corresp')],'same_10provider_scope':pr['path']in{q['path']for q in json.loads((C/'yigdal_scope_review_current/review.json').read_text())['provider_results']}})
 for label,rs in [('CONTEXT_NAMES',CONTEXT_NAMES),*EDITION_CONTEXT_NAMES.items()]:
  for i,r in enumerate(rs):
   if not (r[0]=='he' and (r[2]=='רִאשׁוֹן'and'קַדְמוֹן'in r[1]or r[2]=='אֲדוֹן'and r[1]=='הִנּוֹ')):continue
   hits=list(context_matches(root,skipped=_context_skipped,language=_language,project_for_field=_project_for_field(root,project),rows=((r,None if label=='CONTEXT_NAMES'else label),),include_marked=True))
   for block,a,b,t in hits:out.append({'path':pr['path'],'sha256':sha(p),'catalog':label,'index':i,'row':list(r),'exact_block_text':''.join(block.itertext()),'target_interval':[a,b],'name':''.join(block.itertext())[a:b]})
report={'active_existing_wrapper_removals':existing,'current_positive_context_matches':out};Path('/tmp/yigdal_name_probe.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print('wrappercount',len(existing),'positivehits',len(out))
for q in existing:print(q['path'],repr(q['text']),repr(q['before'][-65:]),repr(q['after'][:65]))
