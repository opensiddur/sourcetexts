"""Retain two visibly transposed English print lines as explicit sic/corr."""
from pathlib import Path
import json
from hashlib import sha256

B = Path(__file__).parent
path = B / 'recipe_draft.json'
r = json.loads(path.read_text())
project = 'prayerbook_for_the_day_of_atonement-marmorstein-1965-en'
corrections = []
for scan, sic, corr in [
    (257, 'out our transgressions like a', 'out your transgressions for'),
    (259, 'out your transgressions for', 'out our transgressions like a'),
]:
    corrections.append({
        'id': 'frankfurt_transposed_line_s' + str(scan),
        'file': project + '/scriptural_petitions_frankfurt.xml',
        'sic': sic,
        'corr': corr,
        'reason': 'The two printed lines are transposed between adjacent petitions. '
        'Verified against both scan images, Hebrew counterparts and the same '
        'translator’s intact ordinary-rite version on scan259.',
        'scan': scan,
    })
r['corrections'].extend(corrections)
r['corrections'].append({'id':'s249_withold','file':project+'/scriptural_supplications_after_shofet.xml','sic':'withold','corr':'withhold','reason':'Printed English misspelling independently identified in source review; retain printed form in sic.'})
for identity,stem,sic,corr in [('s223_depise','eshpokh_sichi_lefanekha_tzuri','depise','despise'),('s243_ist','ladonai_hayeshuah_s242','ist','is'),('s207_Lord_period','ki_attah_tov_printing_206','Lord. art','Lord, art')]:
 r['corrections'].append({'id':identity,'file':project+'/'+stem+'.xml','sic':sic,'corr':corr,'reason':'Clear printed English error verified by independent image review; retain the printed reading in sic.'})
for correction in r['corrections']:
 correction['xpath']='//tei:body'
 if correction['id']=='s243_ist':
  correction.update(before='Salvation ', after=' the Lord’s.', xpath='//tei:body')
path.write_text(json.dumps(r, ensure_ascii=False, indent=2) + '\n')
(B / 'printed_correction_decisions.json').write_text(json.dumps({
    'status': 'adjudicated_print_error_pending_independent_encoding_review',
    'corrections': corrections,
    'image_bindings': [
        {'scan': scan, 'sha256': sha256(Path(
            '/tmp/yk-day/cache/marmorstein_yom_kippur_day/pages/s' + str(scan) + '.jpg'
        ).read_bytes()).hexdigest()}
        for scan in [257, 259]
    ],
}, ensure_ascii=False, indent=2) + '\n')
