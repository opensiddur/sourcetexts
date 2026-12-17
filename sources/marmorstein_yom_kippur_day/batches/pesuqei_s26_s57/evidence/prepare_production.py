from pathlib import Path
from hashlib import sha256
import json,shutil
from opensiddur.importer.marmorstein_yom_kippur_day.pesuqei import edition_contexts
b=Path(__file__).parent;target=Path('/tmp/yk-day/sources/marmorstein_yom_kippur_day/batches/pesuqei_s26_s57');target.mkdir(parents=True,exist_ok=True)
for name in ['resolved.json','source_approval.json','report.json','human-s46-raised-marks.json']:shutil.copy2(b/'adjudication'/name,target/name)
recipe=json.loads((b/'candidate_recipe.json').read_text());recipe['units']=json.loads((target/'resolved.json').read_text())['units'];recipe=edition_contexts(recipe)
for unit in recipe['units']:
 if unit['stem']=='az_yashir':
  for index,segment in enumerate(unit['languages']['he'],1):segment['paragraph']=index
recipe['resolved_sha256']=sha256((target/'resolved.json').read_bytes()).hexdigest()
recipe['layout_decisions']=[{'unit':'az_yashir','language':'he','decision':'One logical verse per poetry line; 18 Bible verses and the repeated closing verse. Keep the verse9 physical54/56 boundary within its line.','source_basis':'Target scans54/56 show Song at the Sea in brickwork poetry; responsive verse lines preserve logical order rather than cloning fixed page columns.','review':'encoding_review.json blocker SongSea; bounded final layout review required','english':'Printed English prose paragraph is retained.'}]
(target/'encoding_recipe.json').write_text(json.dumps(recipe,ensure_ascii=False,indent=2)+'\n');shutil.copy2(target/'encoding_recipe.json',b/'encoding_recipe.json')
files={str(p):sha256(p.read_bytes()).hexdigest() for p in (b/'staged/project').glob('*/*.xml')};(b/'preproduction_xml_hashes.json').write_text(json.dumps(files,indent=2)+'\n')
print('Production source approval/recipe prepared',recipe['resolved_sha256'])
