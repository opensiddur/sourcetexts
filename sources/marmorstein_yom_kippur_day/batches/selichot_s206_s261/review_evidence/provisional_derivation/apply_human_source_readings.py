"""Reapply recorded human readings to an immutable, hash-verified audit basis."""
from pathlib import Path
from hashlib import sha256
import json
import re

B = Path(__file__).parent
basis = B / 'source_pages_audit_basis.json'
assert sha256(basis.read_bytes()).hexdigest() == 'c550fc46447e7e2191fe57db05b5effac9f98e02d7c54049502cc2382a5793ce'
source = json.loads(basis.read_text())
blocks = {b['id']: b for page in source['pages'] for b in page['blocks']}
changes = []
for decision in json.loads((B / 'human_decisions.json').read_text()):
    patch = decision.get('source_patch')
    if not patch:
        continue
    block = blocks[patch['block']]
    before = block['text']
    after, count = re.subn(patch['find_regex'], patch['replacement'], before)
    assert count == 1, decision['id']
    block['text'] = after
    changes.append({'decision': decision['id'], 'block': block['id'], 'before': before, 'after': after})
for decision in json.loads((B / 'image_adjudications.json').read_text()) if (B / 'image_adjudications.json').exists() else []:
    block = blocks[decision['block']]
    before = block[decision['field']]
    after, count = re.subn(decision['find_regex'], decision['replacement'], before)
    assert count == 1, decision['id']
    block[decision['field']] = after
    changes.append({'decision': decision['id'], 'block': block['id'], 'field': decision['field'], 'before': before, 'after': after})
for name in ['working_source_pages.json', 'source_pages_candidate.json']:
    (B / name).write_text(json.dumps(source, ensure_ascii=False, indent=2) + '\n')
(B / 'human_source_change_receipt.json').write_text(json.dumps({
    'status': 'recorded_human_adjudications_pending_final_encoding_review',
    'basis_sha256': sha256(basis.read_bytes()).hexdigest(),
    'current_sha256': sha256((B / 'working_source_pages.json').read_bytes()).hexdigest(),
    'changes': changes,
}, ensure_ascii=False, indent=2) + '\n')
