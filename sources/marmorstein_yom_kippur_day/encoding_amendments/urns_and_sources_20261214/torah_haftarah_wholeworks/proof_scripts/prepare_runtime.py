from pathlib import Path
import shutil
C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');B=C/'torah_factoring_20261215';D=C/'torah_replay_fixture_v1';prior=C/'kaddish_yigdal_replay_fixture_v1';candidate=B/'candidate'
if not D.exists():shutil.copytree(prior,D,symlinks=True)
for name,target in [('opensiddur-projects',D/'projects'),('sourcetexts',D/'sources')]:
 p=D/'processor'/name
 if p.is_symlink():p.unlink()
 p.symlink_to(target,target_is_directory=True)
for p in(candidate/'amendment').rglob('*'):
 if p.is_file():shutil.copy2(p,D/'sources/sources/marmorstein_yom_kippur_day/encoding_amendments/urns_and_sources_20261214'/p.relative_to(candidate/'amendment'))
for p in(candidate/'project').rglob('*.xml'):
 q=D/'projects/project'/p.relative_to(candidate/'project');q.parent.mkdir(exist_ok=True);shutil.copy2(p,q)
# Private proof records are written into the host cache, not quota-limited tmpfs.
s=Path('/tmp/yk-scripture-audit-20261215/verify_replay.py').read_text().replace('kaddish_yigdal_replay_fixture_v1','torah_replay_fixture_v1').replace('scripture_repeat91_execution_inputs_v1','torah_execution_inputs_v1').replace('scripture_repeat91_replay_v1','torah_replay_v1')
s=s.replace('for path in new:(project/path).write_bytes((P/path).read_bytes())','for path in new:\n candidate=D.parent/"torah_factoring_20261215/candidate/project"/path\n (project/path).write_bytes((candidate if candidate.exists()else P/path).read_bytes())')
s=s.replace('expected.update(new);expected.update(', 'expected.update({str(p.relative_to(D.parent/"torah_factoring_20261215/candidate/project")):hashlib.sha256(E.tostring(E.parse(str(p)),method="c14n")).hexdigest()for p in(D.parent/"torah_factoring_20261215/candidate/project").rglob("*.xml")});expected.update(')
(B/'verify_replay.py').write_text(s)
print('prepared',D)
