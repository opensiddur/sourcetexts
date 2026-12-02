"""Regenerate a temporary Scripture preflight without guessing open accents."""
from copy import deepcopy
import json
from pathlib import Path
import re
from opensiddur.importer.marmorstein_rosh_hashanah_2 import PROJECTS
from opensiddur.importer.marmorstein_rosh_hashanah_2.morning_witnesses import witness_document
from opensiddur.importer.scan.authoring import write_documents
from opensiddur.importer.util.validation import validate

ROOT = Path('/tmp/day2-yotzer-review')
RECIPES = json.loads((ROOT/'draft_shema_recipe.json').read_text())['units']
READINGS = json.loads((ROOT/'astra_scripture.json').read_text())['readings']
units = {u['stem']: deepcopy(u) for u in RECIPES}
r = [row['text'].replace('׃', ':') for row in READINGS]

def parts(string):
    return [x.strip() for x in re.findall(r'[^:]+(?::|$)', string) if x.strip()]

def set_segments(name, words):
    unit = units[name]
    for seg, texts in zip(unit['languages']['he'], words, strict=True):
        for fragment, text in zip(seg['fragments'], texts, strict=True):
            assert text.strip()
            fragment['text'] = text

d6a, d6b = parts(r[0]), parts(r[1])
set_segments('shacharit_shema_yisrael', [[d6a[0]]])
set_segments('shacharit_deuteronomy_6_5_to_9', [[x] for x in d6a[1:4]]+[[d6a[4], d6b[0]], [d6b[1]]])
d11 = ' '.join(r[2:6]).replace('אֶת־ בְּנֵיכֶ֖ם', 'אֶת־בְּנֵיכֶ֖ם')
set_segments('shacharit_deuteronomy_11_13_to_21', [[x] for x in parts(d11)])
na, nb = parts(r[6]), parts(r[7])
set_segments('shacharit_numbers_15_37_to_41', [[x] for x in na[:3]]+[[na[3], nb[0]], [nb[1]]])
mi = next(seg for seg in units['emet_veyatziv']['languages']['he'] if seg.get('corresp', '').endswith('/mi_khamokhah'))
assert len(mi['fragments'])==1 and mi['fragments'][0]['scan']=='s100'
mi['fragments'][0]['text'] = r[8]
outputs = [(ROOT/'draft_astra'/PROJECTS['he']/(stem+'.xml'), witness_document(unit, 'he'))
           for stem,unit in units.items()]
for path in write_documents(outputs, validator=validate):
    print(path)
(ROOT/'draft_astra_recipe.json').write_text(json.dumps({
    'status':'draft_preflight_pending_human_and_independent_source_approval',
    'pending_questions':[],
    'units':list(units.values()),
},indent=2,ensure_ascii=False)+'\n')
