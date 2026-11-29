"""Check prospective transclusion completeness without accepting source readings."""
from pathlib import Path
import hashlib,json,re
from lxml import etree
r=Path('/tmp/day2-yotzer-review')
new=r/'prospective_compilation'
old=Path('/home/efeins/src/opensiddur-repos/output/marmorstein_rosh_hashanah_2/pesuqei_close_s64_s81/exports')
log=(r/'draft_compile.log').read_text()
errs=re.findall(r'^.*(?:unresolved|not found|Traceback|Could not).*$',
              log,re.M|re.I)
assert not errs,errs
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
rows={}
for p in sorted(new.glob('*/*.xml')):
 k=str(p.relative_to(new))
 if k.startswith('night_expanded/'):
  assert sha(p)==sha(old/k)
  rows[k]={'status':'matches_prior_accepted_compilation','sha256':sha(p)}
 else:
  t=p.read_text()
  assert 'n101.jpg' in t and 'melekh_amon' in t and 'shacharit_el_melekh_neeman' in t
  for probe in ['urn:x-opensiddur:text:prayer:yishtabbach','urn:x-opensiddur:text:prayer:ahavah_rabbah','urn:x-opensiddur:text:prayer:emet_veyatziv']:
   assert probe in t,(k,probe)
  if '/documentary_hebrew/' not in str(p): assert 'n102.jpg' in t,k
  rows[k]={'status':'draft_targets_present','sha256':sha(p)}
assert len(rows)==8
(r/'prospective_compilation_checks.json').write_text(json.dumps({
 'status':'draft_compilation_checks_passed_pending_source_and_presentation',
 'unresolved_references':errs,'profiles':rows,'closed_earlier_coverage':81,
 'scope':'Isolated project, four print/electronic profiles. This proves transclusion availability and unchanged Night controls. Source fidelity, bilingual alignment, rendering and condition choices remain unapproved.'
},indent=2)+'\n')
print('Eight exact draft/unchanged-night compilations verified.')
