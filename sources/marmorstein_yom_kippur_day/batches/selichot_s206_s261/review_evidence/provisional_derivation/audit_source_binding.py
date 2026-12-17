"""Verify that the only changes since an audit are recorded human adjudications."""
from copy import deepcopy
from hashlib import sha256
import json
import re

def require_audited_source(path, expected):
    if sha256(path.read_bytes()).hexdigest() == expected:
        return
    basis = path.parent / 'source_pages_audit_basis.json'
    assert sha256(basis.read_bytes()).hexdigest() == expected
    verified = deepcopy(json.loads(basis.read_text()))
    blocks = {b['id']: b for p in verified['pages'] for b in p['blocks']}
    for decision in json.loads((path.parent / 'human_decisions.json').read_text()):
        patch = decision.get('source_patch')
        if not patch:
            continue
        text, count = re.subn(patch['find_regex'], patch['replacement'], blocks[patch['block']]['text'])
        assert count == 1, decision['id']
        blocks[patch['block']]['text'] = text
    image_decisions = path.parent / 'image_adjudications.json'
    for decision in json.loads(image_decisions.read_text()) if image_decisions.exists() else []:
        for evidence in decision['evidence']:
            from pathlib import Path
            assert sha256(Path(evidence['path']).read_bytes()).hexdigest() == evidence['sha256']
        block = blocks[decision['block']]
        text, count = re.subn(decision['find_regex'], decision['replacement'], block[decision['field']])
        assert count == 1, decision['id']
        block[decision['field']] = text
    assert verified == json.loads(path.read_text()), 'Unreviewed change beyond human source decisions'
