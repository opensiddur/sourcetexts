"""Reconcile per-leaf draft coverage mechanically, with visible residuals."""
from collections import Counter, defaultdict
import json, unicodedata
from pathlib import Path
r=Path('/tmp/day2-yotzer-review')
def read(path):return json.loads(path.read_text(encoding='utf-8'))
def norm(word):
 return ''.join(c.casefold() for c in unicodedata.normalize('NFD',word) if c.isalpha() or c.isdecimal())
def tokens(text):
 for w in text.replace('־',' ').split():
  if t:=norm(w):yield t
wanted={}
for p in (p for f in r.glob('primary-*.json') for p in read(f)['pages']):
 wanted[p['scan']]=Counter(t for b in p['blocks'] if b['kind'] in {'prayer','poetry','quotation','scripture'} for t in tokens(b['text']))
assert sorted(wanted)==list(range(82,104))
units={}
for n in ('start','middle','shema','poems'):
 for u in read(r/f'draft_{n}_recipe.json')['units']:
  units[u['stem']]=u
ah=read(r/'draft_ahavah_recipe.json');units[ah['stem']]=ah
actual=defaultdict(Counter)
for u in units.values():
 for seg in (seg for p in u['languages'].values() for seg in p):
  for f in seg['fragments']:
   actual[int(f['scan'][1:])].update(tokens(f['text']))
manifest=[]
for scan,w in sorted(wanted.items()):
 a=actual[scan]
 manifest.append(dict(scan=scan,primary_tokens=w.total(),draft_tokens=a.total(),primary_only=dict(w-a),draft_only=dict(a-w)))
summary={
 'status':'draft_coverage_audit_not_acceptance',
 'method':'Per physical scan multiset of base word tokens. Pointing and punctuation differences, exact order, conditional scope and source notes require separate audits. The provisional early draft recipes are compared, before Astra overlays and later source adjudication.',
 'unique_draft_modules':len(units),'has_coverage_findings':any(x['primary_only'] or x['draft_only'] for x in manifest),'pages':manifest}
(r/'coverage_preflight.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
for x in manifest:
 if x['primary_only'] or x['draft_only']: print(x)
