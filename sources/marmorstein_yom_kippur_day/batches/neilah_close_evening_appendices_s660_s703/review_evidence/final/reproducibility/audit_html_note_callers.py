from pathlib import Path
from lxml import html,etree
import json,hashlib,sys
B=Path('/tmp/yk-day/next_s660');version=sys.argv[1] if len(sys.argv)>1 else '13';F=B/('final_presentation_v'+version);O=B/('html_parallel_visual_review_final_f'+version);O.mkdir(exist_ok=True);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();profiles={}
def tokens(e):return set(e.get('class','').split())
for profile in ['documentary_hebrew','documentary_parallel','yom_kippur_conclusion_maariv']:
 f=F/'exports'/profile/'book.html';r=html.fromstring(f.read_bytes());allrows=[];orphans=[];excluded=[]
 for a in r.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," note-anchor ")]'):
  ancestors=list(a.iterancestors());block=next((x for x in ancestors if x.tag in ['p','li','h1','h2','h3','h4','h5','h6'] or 'l' in tokens(x) or x.get('data-heading-level')),a.getparent())
  # Clone only the nearest actual logical paragraph/poetryline, never borrow words from its sibling row.
  c=html.fromstring(etree.tostring(block));remove=[]
  for x in c.iter():
   if x is c:continue
   if tokens(x)&{'note-anchor','note','anchor','pb','source-link'} or x.get('popover') is not None or x.tag in ['button','input','select','option']:remove.append(x)
  for x in remove:
   if x.getparent() is not None:x.drop_tree()
  text=c.text_content().strip();row={'id':next(iter(a.xpath('.//*[@popover]/@id')),None),'note_classes':next(iter(a.xpath('.//*[@popover]/@class')),None),'nearest_logical_element':block.tag,'nearest_classes':block.get('class'),'remaining_lexical_text':text,'has_letters':any(t.isalpha() for t in text),'xpath':r.getroottree().getpath(a),'html':etree.tostring(block,encoding='unicode')}
  ritual='rubric'in tokens(block) or any('rubric'in tokens(x) or 'instruction'in tokens(x) for x in ancestors[:ancestors.index(block)+1])
  heading=block.tag in ['h1','h2','h3','h4','h5','h6'] or block.get('data-heading-level') is not None
  row['intentional_instruction_or_heading']=ritual or heading;allrows.append(row)
  if not row['has_letters']:
   (excluded if ritual or heading else orphans).append(row)
 profiles[profile]={'html_sha256':sha(f),'all_footnote_callers':len(allrows),'orphans_count':len(orphans),'orphans':orphans,'excluded_intentional_display_only':excluded,'all_callers':allrows}
d={'status':'PASS_ZERO_ORPHANS' if not any(p['orphans_count'] for p in profiles.values())else'CHANGES_REQUIRED_ORPHAN_CALLERS','method':'Exhaustive every note-anchor CSS-token occurrence, allnoteclasses, everyprofile. Nearest logicalp/poetryline/head only; stripsallfootnotes/popovers/sourceanchors/controls beforecheckinganyUnicodeletters. No siblingtext borrowed. Ritualinstruction/headings explicitlyclassified, not treatedasprayercallerorphans.','profiles':profiles};p=O/'all_footnote_callers_audit.json';p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'path':str(p),'sha256':sha(p),'status':d['status'],'profiles':{k:{'total':v['all_footnote_callers'],'orphan_ids':[x['id'] for x in v['orphans']],'excluded':[x['id'] for x in v['excluded_intentional_display_only']]}for k,v in profiles.items()}}))
