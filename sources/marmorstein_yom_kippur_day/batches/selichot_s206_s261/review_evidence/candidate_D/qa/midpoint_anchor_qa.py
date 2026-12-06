"""Midpoint role anchors may precede a semantic/acrostic seg, not a text tail."""
from pathlib import Path
from lxml import etree as E
import json,hashlib,re,unicodedata
Q=Path(__file__).parent;S=Q.parent/'staged/project';R=json.loads((Q.parent/'evidence/recipe_draft.json').read_text());norm=lambda s:re.sub(r'\s+',' ',unicodedata.normalize('NFKD',s)).strip();out=[]
for spec in R['source_performance_labels']:
 if 'before' not in spec:continue
 t=E.parse(str(S/spec['file']));[marker]=t.xpath('//*[@xml:id=$id]',id='selichot_performance_'+spec['id']);note=marker.getnext();end=note.getnext();following=end.getnext();assert note.get('corresp')==spec['role'];assert spec['printed'] in ''.join(note.itertext());assert end.get('target')=='#'+marker.get('{http://www.w3.org/XML/1998/namespace}id');actual=norm((end.tail or '')+''.join(following.itertext()));assert actual.startswith(norm(spec['before'])),(spec['id'],actual)
 out.append({'id':spec['id'],'printed':spec['printed'],'role':spec['role'],'following_words':actual,'exact_anchor':True})
report={'status':'pass_both_midpoint_K_anchors','checks':out,'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'harness_correction':'Initial main helper assumed response words in endConditional.tail; current source has a following semantic/acrostic seg. Anchor is exact; no production change needed.'};(Q/'midpoint_anchor_qa_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(report['status'])
