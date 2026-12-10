"""Derive navigation labels from adjudicated, flowed body words, never old drafts."""
from pathlib import Path
import json
B=Path(__file__).parent;p=B/'recipe_draft.json';r=json.loads(p.read_text());changes=[]
for unit in r['units']:
 for language,segments in unit['languages'].items():
  text=next(fragment['text'] for segment in segments for fragment in segment['fragments'] if fragment['text'].strip())
  project='prayerbook_for_the_day_of_atonement-heidenheim-1965-he'if language=='he'else'prayerbook_for_the_day_of_atonement-marmorstein-1965-en'
  for correction in r.get('corrections',[]):
   if correction['file']==project+'/'+unit['stem']+'.xml':
    before,after=correction.get('before',''),correction.get('after','');old=before+correction['sic']+after
    if old in text:text=text.replace(old,before+correction['corr']+after,1)
  title=' '.join(text.split()[:8])
  if unit['title'].get(language)!=title:changes.append({'unit':unit['stem'],'language':language,'before':unit['title'].get(language),'after':title})
  unit['title'][language]=title
for wrapper in r.get('canonical_wrappers',[]):
 wrapper['title']=next(unit['title']for unit in r['units']if unit['stem']==wrapper['source_key']).copy()
p.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
(B/'metadata_title_derivation.json').write_text(json.dumps({'policy':'Editorial normalized navigation metadata only, from whole adjudicated body words after verified physical-wrap flow and documented sic/corr corrections; not printed headings or supplied translations. Internal source_work_id/source_row_id keys retain immutable primary-plan provenance and are not published names.','changes':changes},ensure_ascii=False,indent=2)+'\n')
