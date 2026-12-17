from pathlib import Path
from lxml import etree as E
from collections import Counter
import hashlib,json,re
P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');O=Path('/tmp/next_scripture_audit_20261215');O.mkdir(exist_ok=True);ns={'t':'http://www.tei-c.org/ns/1.0'};T='{'+ns['t']+'}';J='{http://jewishliturgy.org/ns/jlptei/2}';files=['morning_mah_tovu','morning_before_prayer','psalm_19','psalm_91_repeat','psalm_150_repeat','vehu_rachum'];projects={'he':'prayerbook_for_the_day_of_atonement-heidenheim-1965-he','en':'prayerbook_for_the_day_of_atonement-marmorstein-1965-en'};sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();docs=[];local=set();canonical=set(['urn:x-opensiddur:text:prayer:mah_tovu','urn:x-opensiddur:text:prayer:mah_tovu/mah_tovu','urn:x-opensiddur:text:prayer:mah_tovu/varani','urn:x-opensiddur:text:prayer:mah_tovu/varani/vaani_eshtachaveh','urn:x-opensiddur:text:prayer:vehu_rachum'])
for lang,proj in projects.items():
 for f in files:
  p=P/proj/(f+'.xml')
  if not p.exists():docs.append({'path':str(p.relative_to(P)),'missing':True});continue
  root=E.parse(str(p)).getroot();body=root.find('.//'+T+'body');marks=[]
  for m in body.iter(T+'milestone'):
   if m.get('corresp'):local.add(m.get('corresp'))if ':siddur:'in m.get('corresp')else canonical.add(m.get('corresp'))
   # exact range to next sameunit or containingchapter for verses
   unit=m.get('unit');active=False;end=None;parts=[]
   for ev,n in E.iterwalk(body,events=('start','end')):
    if ev=='start':
     if n is m:active=True;continue
     if active and n.tag==T+'milestone'and(n.get('unit')==unit or unit in ['verse','verse-part']and n.get('unit')=='chapter' or unit=='verse-part'and n.get('unit')=='verse'):end=n;break
     if active and n.text:parts.append(n.text)
    elif active and n.tail:parts.append(n.tail)
   marks.append({'xpath':root.getroottree().getpath(m),'unit':unit,'corresp':m.get('corresp'),'source':m.get('source'),'exact_text':''.join(parts),'end_xpath':root.getroottree().getpath(end)if end is not None else None})
  for n in body.iter():
   for k,v in n.attrib.items():
    if k=='source'and v.startswith('urn:x-opensiddur:text:bible:'):canonical.add(v)
   if n.get('corresp','').startswith('urn:x-opensiddur:text:siddur:'):local.add(n.get('corresp'))
  docs.append({'path':str(p.relative_to(P)),'sha256':sha(p),'language':lang,'body_xml':E.tostring(body,encoding='unicode'),'body_text':''.join(body.itertext()),'milestones':marks,'source_spans':[{'xpath':root.getroottree().getpath(n),'source':n.get('source'),'type':n.get('type'),'text':''.join(n.itertext())}for n in body.iter()if n.get('source')]})
providers=[];incoming=[];count=0;alltargets=local|canonical
for p in P.glob('*/*.xml'):
 count+=1;raw=p.read_bytes()
 if not any(u.encode()in raw for u in alltargets):continue
 try:root=E.fromstring(raw)
 except:continue
 for n in root.iter():
  for k,v in n.attrib.items():
   for token in v.split():
    base=re.split('[@#]',token)[0]
    if base not in alltargets:continue
    rec={'path':str(p.relative_to(P)),'file_sha256':sha(p),'xpath':root.getroottree().getpath(n),'attribute':k,'value':token,'tag':E.QName(n).localname,'unit':n.get('unit')}
    if k=='corresp':providers.append(rec)
    else:incoming.append(rec)
(O/'inventory.json').write_text(json.dumps({'docs':docs,'corpus_XML_scanned':count,'canonical_targets':sorted(canonical),'local_targets':sorted(local),'providers':providers,'other_attribute_uses':incoming},ensure_ascii=False,indent=2)+'\n')
print('docs',len(docs),'missing',[d['path']for d in docs if d.get('missing')],'scanned',count,'providers',len(providers),'uses',len(incoming))
for d in docs:
 if d.get('missing'):continue
 print('\n',d['language'],Path(d['path']).stem)
 for m in d['milestones']:
  if m['corresp']:print(m['unit'],m['corresp'].replace('urn:x-opensiddur:text:',''),repr(' '.join(m['exact_text'].split())[:95]))
