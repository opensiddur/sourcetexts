from pathlib import Path
from lxml import etree as E
from copy import deepcopy
from collections import Counter
import json,hashlib
Q=Path(__file__).parent;N={'tei':'http://www.tei-c.org/ns/1.0','p':'http://jewishliturgy.org/ns/processing'};T='{'+N['tei']+'}';roles={};rows=[]
for profile in ['documentary_hebrew','documentary_parallel','expanded_closing']:
 for destination in ['print','electronic']:
  paths=[Q/m/(profile+'_'+destination+'.xml')for m in ['baseline','candidate']]
  if not all(p.exists()for p in paths):continue
  a,b=[E.parse(str(p))for p in paths]
  def words(t):
   root=deepcopy(t.getroot());body=root.find('.//'+T+'body')
   for n in body.xpath('.//tei:note',namespaces=N):
    parent=n.getparent();tail=n.tail;prev=n.getprevious()
    if tail:
     if prev is None:parent.text=(parent.text or '')+tail
     else:prev.tail=(prev.tail or '')+tail
    parent.remove(n)
   # Caller moved from note to ref in candidate; remove only that original graphic mark from recitation comparison.
   for n in body.xpath('.//tei:ref[text()="*)"]',namespaces=N):n.text=''
   return ''.join(body.itertext())
  na=a.xpath('.//tei:body//tei:note[@type="description"]',namespaces=N);nb=b.xpath('.//tei:body//tei:note[@type="description"]',namespaces=N);rs=Counter(n.get('corresp')for n in nb if (n.get('corresp')or'').startswith('urn:x-opensiddur:instruction:role'))
  rows.append({'profile':profile,'destination':destination,'words_excluding_caption_and_original_graphic_caller_exact':words(a)==words(b),'normalized_recitation_tokens_exact':words(a).split()==words(b).split(),'whole_body_characters_exact_after_sole_transcription_correction':''.join(a.xpath('.//tei:body',namespaces=N)[0].itertext()).replace('קר״ח','קו״ח')==''.join(b.xpath('.//tei:body',namespaces=N)[0].itertext()),'description_counts':[len(na),len(nb)],'roles':dict(rs),'refs_moved_caller':[{'target':n.get('target'),'text':n.text}for n in b.xpath('.//tei:ref[text()="*)"]',namespaces=N)],'actual_dependencies':sorted(set(b.xpath('//@p:file_name',namespaces=N)))})
  if profile=='documentary_hebrew'and destination=='print':roles=dict(rs)
(Q/'compiled_checks.json').write_text(json.dumps({'rows':rows,'role_coverage':roles},ensure_ascii=False,indent=2)+'\n');print([(r['profile'],r['destination'],r['words_excluding_caption_and_original_graphic_caller_exact'])for r in rows])
