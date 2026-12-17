from pathlib import Path
import json,hashlib
r=Path('/tmp/yk-day/morning-adjudication');root=Path('/tmp/yk-day')
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
p=r/'resolved.json';d=json.loads(p.read_text(encoding='utf-8'))
for u in d['units']:
 if u['stem']=='anna_bekhoach':
  u['citations']['he'][0]['text']='תפלת רבי נחוניא בן הקנה.'
d['source_attributions']['anna_bekhoach']['text']='תפלת רבי נחוניא בן הקנה.'
d['source_attributions']['anna_bekhoach']['authority']='Current user adjudication supplied to root during this batch; exact wording, not guessed expansion.'
d['documentary_instructions']['qorbanot_shabbat_yiddish']['text']='אַם שַׁבָּת ווירד פֿאָלגענדעז איינגעסאַלטעט:'
d['source_attributions']['anna_bekhoach']['confidence']='user_adjudicated'
d['exceptions_and_uncertainties']=[x for x in d['exceptions_and_uncertainties'] if x['scan'] not in [5,23]]
d['adjudication_decisions']=[{'scan':5,'text':'ותריג','decision':'No printed abbreviation quotation marks; enlarged image/root adjudication and first dedicated reader support ordinary yod head. Rejected moderate geresh proposal preserved.'},{'scan':22,'text':'תפלת רבי נחוניא בן הקנה.','decision':'User exact adjudication applied to real citation and source attribution metadata; original primary/secondary variants preserved unchanged.'},{'scan':23,'text':'אַם שַׁבָּת ווירד פֿאָלגענדעז איינגעסאַלטעט:','decision':'Independently evidenced same-setting glyph equivalence to previously user-adjudicated RH2s43. Current damaged/unclear glyphs are not called freshly clear.'}]
d['status']='SOURCE ADJUDICATED; encoding/alignment/order/export acceptance remains separate'
d['unresolved_reading_disputes']=[]
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=r/'report.json';report=json.loads(p.read_text(encoding='utf-8'))
report['status']='approved_source_only'
report['unresolved']=[]
report['resolved_sha256']=sha(r/'resolved.json')
report['decisions'] += [
 {'scan':20,'decision':'Primary Numbers cantillation retained after target half-line image inspection. Detached yetiv shape in צו/ריח/זה is not tevir; qatan/gadol upper signs distinct from holam, darga and tevir lower marks retain printed hosts. Earlier supplement labels are rejected where their shape guesses conflict with visible target. Earlier Exodus/Leviticus paragraphs have vowels/metegs only; no invented cantillation.'},
 {'scan':21,'decision':'Targeted blind enlarged read confirms full Numbers/Leviticus text and mark structure. Pazer in וזרקו and postpositive telisha qetannah in בני retained from their visible target glyphs (not blind provisional gershayim/note-circle labels); דמו has tevir. Earlier broad supplement incorrectly supplied conventional cantillation to plain Exodus text: reject that table; retain actual vowels/metegs only in Exodus passage.'},
 {'scan':22,'decision':'No biblical cantillation added to verse anthology. Vertical strokes in עמנו/לנו/סלה/יעננו/קראנו/תצרני/תסובבני are metegs, not etnahta or merkha. מִשְׂגָּב and אַשְׁרֵי have no extra meteg. Primary full spellings/defective forms verified; target Jerusalem has actual yod before mem, so qamatz+meteg on lamed and hiriq on printed yod. Ana acrostic cue letters retained as documentary annotations; source attribution settled by user.'},
 {'scan':23,'decision':'Enlarged independent table covers all printed Numbers28:9–10 signs and metegs; uncertain darga/tevir labels resolved against target shapes: samekh darga in סלת, chet tevir in מנחה. Main Mishnah words retain source oddities (בִּכְלִי etc.), not familiar normalized forms. Exact German rubric established by independent same-setting comparison.'},
 {'scan':25,'decision':'Full Hebrew middot and conclusion agree with independent reading after joining physical line wrap at כל־דבר; no omitted or duplicated words. Literal source punctuation preserved; two-dot verse ends follow recorded ASCII-colon convention.'}
]
for row in report['pages']:
 n=row['scan'];row['fine_review']='adjudicated_against_enlarged_target_images'
 if n in [20,21,22,23]:
  row['additional_independent_attempts']=[{'file':f'supplement_s{n}.raw.json','sha256':sha(r/f'supplement_s{n}.raw.json'),'scope':'full enlarged bands; low confidence retained, not sufficient alone'}, {'file':f'fine_tiles_s{n}.raw.json','sha256':sha(r/f'fine_tiles_s{n}.raw.json'),'scope':'interrupted before response; NOT a reading'}, {'file':f'target_fine_s{n}.raw.json','sha256':sha(r/f'target_fine_s{n}.raw.json'),'scope':'failed image filename discovery; NOT a reading'}, {'file':f'target_fine_v2_s{n}.raw.json','sha256':sha(r/f'target_fine_v2_s{n}.raw.json'),'scope':'explicit absolute half-line image file list; actual pictured fine-mark read, then post-blind image adjudication'}]
report['fine_inventory']={'file':'fine_mark_inventory.json','sha256':sha(r/'fine_mark_inventory.json'),'kind':'post-blind image adjudication; 185 words carrying cantillation/meteg, not claimed a blind transcription'}
report['limitations']=['Model metadata is recorded exactly where supplied. This adjudicator inherits runtime settings not exposed by collaboration API; do not invent an exact model/effort identifier.','Source-only approval does not certify XML, alignment, conditional recitation or PDF/HTML artifacts.','The small eighth-Mishnah-section marker24 has heavy bridging ink; function/order is clear but exact printed glyph shape is recorded as critical ink ambiguity, not omitted body text or unresolved recitation dispute.']
report['user_decisions']=[{'scan':22,'text':'תפלת רבי נחוניא בן הקנה.','authority':'User reply relayed by root in current batch'}]
report['same_setting_23']={'file':'../dedicated-s23-equivalence.json','sha256':sha(root/'dedicated-s23-equivalence.json')}
p.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
approval={'status':'approved_source_only','scope':{'complete_scans':list(range(5,26)),'from':5,'through':25},'reviewer':'/root/daytime_morning_adjudication','working_readings_sha256':sha(r/'resolved.json'),'adjudication_report_sha256':sha(r/'report.json'),'primary_readings_sha256':sha(root/'primary-morning/readings.json'),'unresolved_reading_disputes':[],'not_approved':['JLPTEI encoding','alignment/conditional recitation order','final PDF/HTML presentation'],'notes':'Full source-reading comparison/adjudication complete; exact user22 wording applied, source-only translational cues retained as evidence, absent English20–25 unfilled.'}
(r/'source_approval.json').write_text(json.dumps(approval,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(approval))
