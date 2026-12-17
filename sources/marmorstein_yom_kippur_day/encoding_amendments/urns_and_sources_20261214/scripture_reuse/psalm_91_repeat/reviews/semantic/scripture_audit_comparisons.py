from pathlib import Path
from lxml import etree as E
import json,difflib,hashlib
P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');O=Path('/tmp/next_scripture_audit_20261215');x=json.loads((O/'inventory.json').read_text());ns={'t':'http://www.tei-c.org/ns/1.0'};T='{'+ns['t']+'}'
def scoped(p,u):
 root=E.parse(str(p));m=root.xpath('//*[@corresp=$u]',u=u)[0]
 if m.tag!=T+'milestone':return''.join(m.itertext())
 unit=m.get('unit');on=False;parts=[]
 for ev,n in E.iterwalk(root.find('.//'+T+'body'),events=('start','end')):
  if ev=='start':
   if n is m:on=True;continue
   if on and n.tag==T+'milestone'and(n.get('unit')==unit or unit in ['verse','verse-part']and n.get('unit')=='chapter'):break
   if on and n.text:parts.append(n.text)
  elif on and n.tail:parts.append(n.tail)
 return''.join(parts)
checks=[]
for d in x['docs']:
 if d.get('missing'):continue
 proj=Path(d['path']).parts[0]
 for q in d['source_spans']:
  t=q['source']
  if not t.startswith('urn:x-opensiddur:text:bible:')or t.count('/')<2 or q.get('type')=='adaptation':continue
  candidates=[a for a in x['providers']if a['value']==t and Path(a['path']).parts[0]==proj and a['path']!=d['path']]
  if not candidates:continue
  a=candidates[0];source=' '.join(q['text'].split());target=' '.join(scoped(P/a['path'],t).split());checks.append({'occurrence_file':d['path'],'occurrence_xpath':q['xpath'],'canonical_target':t,'provider_path':a['path'],'provider_xpath':a['xpath'],'source_text':source,'provider_text':target,'exact_words_and_points_equal':source==target,'diff':list(difflib.ndiff([source],[target]))if source!=target else[]})
# repeat in samefile17:6
for d in x['docs']:
 if d.get('missing')or not d['path'].endswith('/morning_before_prayer.xml'):continue
 p=P/d['path'];first=' '.join(scoped(p,'urn:x-opensiddur:text:bible:psalms/17/6').split());repeat=next(q['text']for q in d['source_spans']if q['source']=='urn:x-opensiddur:text:bible:psalms/17/6');repeat=' '.join(repeat.split());checks.append({'occurrence_file':d['path'],'canonical_target':'urn:x-opensiddur:text:bible:psalms/17/6','provider_path':d['path'],'source_text':repeat,'provider_text':first,'exact_words_and_points_equal':repeat==first,'diff':list(difflib.ndiff([repeat],[first]))if repeat!=first else[]})
(O/'repeat_provider_comparisons.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n');
for c in checks:print(Path(c['occurrence_file']).name,Path(c['provider_path']).name,c['canonical_target'].split(':')[-1],c['exact_words_and_points_equal'],c['source_text']if not c['exact_words_and_points_equal']else'=',c['provider_text']if not c['exact_words_and_points_equal']else'')
