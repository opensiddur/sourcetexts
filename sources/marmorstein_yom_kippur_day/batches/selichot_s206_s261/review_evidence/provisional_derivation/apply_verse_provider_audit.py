"""Promote only independently verified, bounded, nonduplicate verse providers."""
from pathlib import Path
from hashlib import sha256
from lxml import etree
import json
from audit_source_binding import require_audited_source

B = Path(__file__).parent
P = Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project')
p = json.loads((B / 'working_encoding_plan.json').read_text())
audit = json.loads((B / 'full_verse_provider_audit.json').read_text())
source = B / 'working_source_pages.json'
require_audited_source(source, next(
    x['sha256'] for x in audit['inputs'] if x['path'] == str(source)
))
seen = {'he': set(), 'en': set()}
for entry in json.loads((B / 'accepted205_xml_manifest.json').read_text())['files']:
    path = P / entry['path']
    assert sha256(path.read_bytes()).hexdigest() == entry['sha256']
    language = 'he' if path.parent.name.endswith('-he') else 'en'
    for value in etree.parse(str(path)).xpath('//@corresp'):
        seen[language].update(x for x in value.split() if ':bible:' in x)
def key(q):
    return (q['source'], json.dumps(q.get('he', []), sort_keys=True),
            json.dumps(q.get('en', []), sort_keys=True))
from rebind_verse_proofs import rebound_proofs
rebound, rebinding = rebound_proofs(audit['overlays'], json.loads((B/'source_pages_audit_basis.json').read_text()), json.loads(source.read_text()))
proofs = {key(q): q for q in rebound}
assert len(proofs)==len(rebound), 'Proof identities collided during rebinding'
skipped=[]
decisions = []
for q in p['scriptural_overlays']:
    q.pop('full_canonical_verse_languages', None)
    proof = proofs.get(key(q))
    if not proof and q.get('full_provider_recommendation') == 'remaining_paratext_review.json/exodus_34_5':
        evidence = json.loads((B / 'remaining_paratext_review.json').read_text())['exodus_34_5']
        assert key(q) == key(evidence)
        proof = {'eligible_full_exact_he_verse': True, 'canonical_provider_urn': evidence['source'], 'english_translation_extent_audit': {'complete_verse_translation_extent': True}}
    if not proof or not proof['eligible_full_exact_he_verse']:
        skipped.append({'source':q['source'],'he':q.get('he',[]),'en':q.get('en',[]),'reason':'no matching audited proof'if not proof else'audited excerpt/adaptation, not full verse'})
        continue
    urn = proof['canonical_provider_urn']
    languages = []
    for language in ['he', 'en']:
        reason = 'already supplied by this edition'
        complete = language == 'he' or proof.get('english_translation_extent_audit', {}).get('complete_verse_translation_extent') is True
        refs = q.get(language, [])
        # Multi-fragment quotations require a continuous scope repair first;
        # never attach the whole verse identity to each separate page piece.
        bounded = len(refs) == 1 and sum(
            1 for w in p['works'] for row in w['rows'] for span in row.get(language, [])
            if span['block'] == refs[0]['block']
            and span['chars'][0] <= refs[0]['chars'][0]
            and span['chars'][1] >= refs[0]['chars'][1]
        ) == 1
        if not complete:
            reason = 'translation extent not approved'
        elif not bounded:
            reason = 'continuous scope repair required before promotion'
        elif urn not in seen[language]:
            languages.append(language)
            seen[language].add(urn)
            reason = 'verified first complete bounded provider'
        decisions.append({'source': urn, 'language': language, 'bounds': refs, 'decision': reason})
    if languages:
        q['full_canonical_verse_languages'] = languages
(B / 'working_encoding_plan.json').write_text(json.dumps(p, ensure_ascii=False, indent=2) + '\n')
(B / 'verse_provider_application.json').write_text(json.dumps({
    'status': 'provisional_pending_range_and_encoding_review',
    'decisions': decisions,
    'proof_rebinding':rebinding,
    'source_only_overlays':skipped,
}, ensure_ascii=False, indent=2) + '\n')
