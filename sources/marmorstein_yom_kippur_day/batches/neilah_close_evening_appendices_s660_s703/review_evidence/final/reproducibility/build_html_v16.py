from pathlib import Path
import json,hashlib
from opensiddur.exporter.html.html import build_book
from opensiddur.exporter.html import html
from opensiddur.importer.marmorstein_yom_kippur_day import PROJECTS,EXPANDED
B=Path('/tmp/yk-day/next_s660');F=B/'final_presentation_v16';R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert html.ASSETS.resolve()==(R/'opensiddur/exporter/html/assets').resolve(),html.ASSETS
rows=[]
for profile,project in [('documentary_hebrew',PROJECTS['he']),('documentary_parallel',PROJECTS['he']),('yom_kippur_conclusion_maariv',EXPANDED)]:
 dest=F/'exports'/profile;settings=F/'settings'/project/(profile+'.yaml')
 (dest/'book.html').write_text(build_book(dest/'electronic.xml',settings,F/'project'),encoding='utf-8')
 rows.append({'profile':profile,'html_sha256':sha(dest/'book.html'),'electronic_sha256':sha(dest/'electronic.xml')});print(profile,'HTML ready',flush=True)
(F/'html_rebuild_receipt.json').write_text(json.dumps({'status':'PASS_FRESH_HTML_ACTUAL_SHARED_RENDERER','assets':str(html.ASSETS),'rows':rows},indent=2)+'\n')
