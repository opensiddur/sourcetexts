"""Apply source-bound independent structural findings to the provisional plan."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json
from audit_source_binding import require_audited_source

B = Path(__file__).parent
p = json.loads((B / 'working_encoding_plan.json').read_text())
r = json.loads((B / 'adabberah_structure_repair.json').read_text())
source = B / 'working_source_pages.json'
binding = next(x for x in r['inputs'] if x['path'] == str(source))
require_audited_source(source, binding['sha256'])
w = next(w for w in p['works'] if w['id'] == 'adabberah_tachanunim')
w['rows'] = deepcopy(r['proposed_rows'])
ordinals = {s['name']: s['ordinal'] for s in r['proposed_stanzas']}
for row in w['rows']:
    row['stanza'] = ordinals[row['stanza']]
    row['source_row_id'] = row['id']
w['canonical_parts_by_stanza'] = {
    str(s['ordinal']): w['canonical_identity'] + '/stanza_' + str(s['ordinal'])
    for s in r['proposed_stanzas']
}
for quote in r['quote_overlay_audit']:
    fields = {k: deepcopy(quote[k]) for k in ['source', 'he', 'en'] if k in quote}
    if 'source' not in fields:
        fields['source'] = ' '.join(quote['sources'])
    fields['full_canonical_verse'] = False
    fields['review_policy'] = quote['provider_policy']
    if 'existing_overlay_index' in quote:
        i = quote['existing_overlay_index']
        assert p['scriptural_overlays'][i]['source'] == quote['source']
        p['scriptural_overlays'][i] = fields
    else:
        p['scriptural_overlays'].append(fields)
# The visible source star is documentary paratext, not a prayer character.
star = r['asterisk']
p['paratext'].append({
    'kind': 'documentary_marker', 'block': star['block'], 'chars': star['chars'],
    'source_observation': star['source_observation'],
})
identity = json.loads((B / 'B/composite_identity_design_review.json').read_text())
invocation = identity['A_invocation']['selected_existing_identity']
occurrences = {x['work'] for x in identity['A_invocation']['occurrences']}
assert len(occurrences) == 13
first = True
for work in p['works']:
    if work['id'] not in occurrences:
        continue
    work['publication_context'] = (
        'urn:x-opensiddur:text:siddur:yom_kippur/daytime/selichot_printings/'
        + work['stem'].removeprefix('selichot_')
    )
    work['canonical_identity'] = invocation
    work['map_root'] = first
    first = False
# The closing congregation response contains the end of stanza nine and all
# of stanza ten. Keep performance order while ending the canonical scope.
blocks = {b['id']: b for page in json.loads(source.read_text())['pages'] for b in page['blocks']}
adon = next(w for w in p['works'] if w['id'] == 'adon_din_im_yeduqdaq')
tail = adon['rows'][-1]
assert tail['stanza'] == 9 and tail['role'] == 'both'
ninth, tenth = deepcopy(tail), deepcopy(tail)
tenth.update(id='adon_din_im_yeduqdaq-10-response', stanza=10)
tenth['source_row_id'] = tenth['id']
for language, needle in [('he', 'חַנּוּן'), ('en', 'We have arranged entreaty')]:
    assert len(tail[language]) == 1
    ref = tail[language][0]
    start, end = ref['chars']
    cut = blocks[ref['block']]['text'].index(needle, start, end)
    ninth[language][0]['chars'][1] = cut
    tenth[language][0]['chars'][0] = cut
adon['rows'][-1:] = [ninth, tenth]
composition_review = identity['B_composites']
for reuse in composition_review['specific_required_identity_reuse']:
    if not reuse.get('existing_identity'):
        continue  # Other review entries are policies, not concrete mappings.
    work = next(w for w in p['works'] if w['id'] == reuse['work'])
    row_number = next(i for i, row in enumerate(work['rows'], 1) if row['id'] == reuse['row'])
    work.setdefault('canonical_parts_by_stanza', {})[str(row_number)] = reuse['existing_identity']
# This is a typed documentary arrangement context under the reviewed, narrowly
# scoped composite exception, rather than a new canonical identity for words.
for composition in composition_review['candidate_bounds']:
    work = next(w for w in p['works'] if w['id'] == composition['work'])
    work['identity_kind'] = 'documentary_arrangement'
    work['arrangement_context'] = work['canonical_identity']
# Human9: only Sarei is Sabbath-specific. The spine interleaves complete
# stanza ranges; each poem remains continuous in its own reusable source file.
sarei = next(w for w in p['works'] if w['id'] == 'sarei_qodesh_hayyom')
combined = []
for row in sarei['rows']:
    if combined and combined[-1]['stanza'] == row['stanza']:
        for language in ['he', 'en']:
            combined[-1][language].extend(deepcopy(row.get(language, [])))
    else:
        combined.append(row)
sarei['rows'] = combined
shofet = next(w for w in p['works'] if w['id'] == 'shofet_kol_haaretz')
shofet.pop('conditions', None)
for work in [sarei, shofet]:
    work['interleave_by_source_stanza'] = True
for work in p['works']:
    if work['id'] == 'vayaavor_212':
        for row in work['rows']:row.pop('role', None)
    if work['id'] in {'selach_lanu_206','selach_lanu_212'}:
        work['canonical_identity']='urn:x-opensiddur:text:siddur:yom_kippur/daytime/selichot_frames/'+work['id']
        work['map_root']=True;work.pop('publication_context',None)
        work['identity_kind']='documentary_arrangement'
    if work['id']=='af_bemathah_din':
        work['rows'][0]['role']='reader_then_congregation'
        work['declarations']=[{'type':'opensiddur:paratext','features':{'performance-rubrics':True}}]
        work['performance_labels']=[{'language':'he','before':blocks['s228-b10']['text'].strip()[:36].rstrip(),'printed':'ק׳','expansion':'קהל','role':'urn:x-opensiddur:instruction:role/congregation','id':'af_opening_congregation'}]
# Exact adjudicated bilingual extent: finish Ps4:2 before Ps39:13 begins.
for work in p['works']:
    if work['id']=='al_tavo_s238':
        work['rows'][1]['en'][0]['chars'][1]=205
        work['rows'][2]['en'][0]['chars'][0]=205
for quote in p['scriptural_overlays']:
    for ref in quote.get('en',[]):
        if ref['block']=='s239-b2' and quote['source'].endswith('psalms/4/2'):ref['chars'][1]=205
        if ref['block']=='s239-b2' and quote['source'].endswith('psalms/39/13'):ref['chars'][0]=205
# The adapted prayer row combines two Psalm sources, not a single verse.
for index,quote in enumerate(list(p['scriptural_overlays'])):
    if quote['source']!='urn:x-opensiddur:text:bible:psalms/88/3' or not any(x['block']=='s220-b16'for x in quote.get('he',[])):continue
    left,right=deepcopy(quote),deepcopy(quote);right['source']='urn:x-opensiddur:text:bible:psalms/55/2'
    for language,needle in [('he','וְאַל'),('en','do not hide')]:
        ref=quote[language][0];a,z=ref['chars'];cut=blocks[ref['block']]['text'].index(needle,a,z)
        left[language][0]['chars'][1]=cut;right[language][0]['chars'][0]=cut
    p['scriptural_overlays'][index]=left;p['scriptural_overlays'].append(right)
# Complete source-only attribution for each repeated refrain, without
# advertising additional canonical providers for a repeated/excerpted verse.
for verse, hb, ha, hz, eb, ea, ez in [
 ('numbers/28/23','s246-b3',154,193,'s247-b2',221,284),
 ('numbers/28/23','s246-b8',150,189,'s247-b5',188,251),
 ('psalms/133/1','s246-b11',328,381,'s247-b7',391,457),
]:
    p['scriptural_overlays'].append({'source':'urn:x-opensiddur:text:bible:'+verse,
        'he':[{'block':hb,'chars':[ha,hz]}], 'en':[{'block':eb,'chars':[ea,ez]}]})
paratext_review = json.loads((B / 'remaining_paratext_review.json').read_text())
verse = paratext_review['exodus_34_5']
p['scriptural_overlays'].append({k: deepcopy(verse[k]) for k in ['source', 'he', 'en']})
p['scriptural_overlays'][-1]['full_provider_recommendation'] = 'remaining_paratext_review.json/exodus_34_5'
for identity, block, extent in [('middot','s210-b6',[275,284]),('vesham_neemar','s212-b1',[115,131])]:
    p['conditions'].append({'id':'supplement_'+identity,'existing_condition':'urn:x-opensiddur:condition:prayer:el_melekh_yoshev/'+identity,'scope':[{'block':block,'chars':extent}],'interpretation':'Independently marked supplementary wording; print alone does not assign a named rite or establish obligatory vocalization.'})
# Aseh's first petition is not the whole longer Aseh canonical prayer. Preserve
# its independently existing introductory phrase and the bounded Bible verse.
rishonim = next(w for w in p['works'] if w['id'] == 'zekhor_lanu_berit_rishonim')
assert len(rishonim['rows']) == 1
opening = deepcopy(rishonim)
opening.update(id='aseh_immanu_opening', stem='aseh_immanu_opening',
    canonical_identity='urn:x-opensiddur:text:siddur:yom_kippur/daytime/selichot_frames/aseh_immanu_opening',
    identity_kind='documentary_arrangement', map_root=True)
opening.pop('publication_context', None)
opening['title']={'he':'עֲשֵׂה עִמָּֽנוּ כְּמוֹ שֶׁהִבְטַחְתָּֽנוּ','en':'Do with us just as Thou hast promised us'}
for language, cut in [('he',193),('en',264)]:
    assert len(rishonim['rows'][0][language]) == 1
    rishonim['rows'][0][language][0]['chars'][1] = cut
    opening['rows'][0][language][0]['chars'][0] = cut
opening['rows'][0]['id']='aseh_opening'
opening['rows'][0]['source_row_id']='aseh_opening'
opening['source_sort']=list(rishonim['source_sort']);opening['source_sort'][-1]=193
opening['phrase_correspondences']=[{'language':language,'corresp':'urn:x-opensiddur:text:metsudah:aseh_immanu_kemah/1','text':blocks[bid]['text'][a:z].strip()}for language,bid,a,z in [('he','s256-b1',193,237),('en','s257-b1',264,306)]]
p['works'].append(opening);p['works'].sort(key=lambda w:w['source_sort'])
full_order = 'urn:x-opensiddur:condition:siddur:yom_kippur/daytime/full_selichot'
unlisted = {item['work'] for item in paratext_review['abbreviated_selection']['exact_poem_work_spans'] if not item['abbreviated_include']}
assert len(unlisted) == 9
for index, work in enumerate(p['works']):
    if work['id'] not in unlisted:
        continue
    first = index
    while first and p['works'][first-1]['id'].startswith(('invocation_', 'al_tavo')):
        first -= 1
    for member in p['works'][first:index+1]:
        member.setdefault('conditions', []).append({'type':'opensiddur:variant','features':{full_order:True}})
    p['works'][first]['condition_labels'] = [
        {'text':text,'witnesses':[language],'language':language,'type':'instruction','resp':'urn:x-opensiddur:contributor:opensiddur.org/codex'}
        for language,text in [('he','בסדר הסליחות המלא.'),('en','In the full Selichot order.')]
    ]
# The English reverses the middle clause across two printed Hebrew turns.
# Align the complete clause once, preserving the actual midpoint Hebrew role.
work=next(w for w in p['works']if w['id']=='el_erekh_appayim_attah')
first,second=work['rows'][2:4]
assert first['he'][0]['block']=='s206-b10' and second['he'][0]['block']=='s206-b12'
first['he']+=second['he'];first['en']=[{'block':'s207-b2','chars':[113,228]}]
first['role']='reader_then_congregation';first['source_row_id']='el_erekh_appayim_attah-3_4'
work['rows'].pop(3)
work['declarations']=[{'type':'opensiddur:paratext','features':{'performance-rubrics':True}}]
work['performance_labels']=[{'language':'he','before':blocks['s206-b12']['text'].strip(),
 'printed':'ק׳','expansion':'קהל','role':'urn:x-opensiddur:instruction:role/congregation',
 'id':'el_erekh_middle_congregation','source_label':{'block':'s206-b11','chars':[0,2]}}]
# Independently reviewed explicit quotations, not inferred common-word allusions.
from collections import defaultdict
additions=defaultdict(dict)
for q in json.loads((B/'early_quotes_review.json').read_text()):
 assert blocks[q['block']]['text'][slice(*q['chars'])]==q['text']
 key=(q['reference'],q['unit'],q['row'])
 additions[key][q['language']]=[{'block':q['block'],'chars':q['chars']}]
for (reference,unit,row),spans in additions.items():
 assert set(spans)=={'he','en'}
 p['scriptural_overlays'].append({'source':reference,**spans})
# Actual strophes are independent of responsive/alignment turns.
for grouping in json.loads((B/'later_strophe_groups.json').read_text()):
    work=next(w for w in p['works']if w['id']==grouping['work_id'])
    found=[]
    for row in work['rows']:
        if row['source_row_id']in grouping['source_row_ids']:
            row['stanza']=grouping['stanza_ordinal'];found.append(row['source_row_id'])
    assert found==grouping['source_row_ids'],grouping
# Numbered Bible book names follow existing WLC/MAM identities.
BOOK_ALIASES={'1_kings':'kings_1','2_kings':'kings_2','1_samuel':'samuel_1','2_samuel':'samuel_2','1_chronicles':'chronicles_1','2_chronicles':'chronicles_2'}
def canonical_book(value):
    for old,new in BOOK_ALIASES.items():value=value.replace(':bible:'+old+'/',':bible:'+new+'/')
    return value
for file in ['later_quotes_review.json','late_quotes_review.json']:
    qlist=json.loads((B/file).read_text());groups={};counts={}
    for q in qlist:
        reference=canonical_book(q['reference'])
        # Nonbiblical exact prayer provenance is handled separately downstream.
        if ':bible:'not in reference:continue
        bid=q['block'];a,z=q['chars'];literal=blocks[bid]['text'][a:z]
        if literal!=q['text']:
            raise ValueError('Reviewed quote literal differs from source: '+str((file,q,literal)))
        key=(q['unit'],q.get('source_row_id',q.get('row')),reference)
        # Repeated same-reference clauses in one strophe pair by occurrence.
        side=(key,q['language']);index=counts.get(side,0);counts[side]=index+1
        groups.setdefault((key,index),{'source':reference}).setdefault(q['language'],[]).append({'block':bid,'chars':[a,z]})
    for q in groups.values():
        # Unequal source-piece counts (a quotation crosses a Hebrew page only)
        # are retained as independently bounded source-only witnesses.
        p['scriptural_overlays'].append(q)
for q in p['scriptural_overlays']:q['source']=canonical_book(q['source'])
(B / 'working_encoding_plan.json').write_text(
    json.dumps(p, ensure_ascii=False, indent=2) + '\n'
)
(B / 'reviewed_structure_receipt.json').write_text(json.dumps({
    'status': 'provisional_pending_full_encoding_review',
    'adabberah_stanzas': 34, 'adabberah_performance_parts': 51,
    'stanza_identity_policy': 'Stable ordinal stanza_N identifiers follow the other newly encoded poems; preserve acrostic/incipit names in the source review metadata, independent of performance row IDs.',
    'invocation_occurrences': 13, 'invocation_identity': invocation,
    'source_sha256': sha256(source.read_bytes()).hexdigest(),
    'structure_review_sha256': sha256((B / 'adabberah_structure_repair.json').read_bytes()).hexdigest(),
}, indent=2) + '\n')
