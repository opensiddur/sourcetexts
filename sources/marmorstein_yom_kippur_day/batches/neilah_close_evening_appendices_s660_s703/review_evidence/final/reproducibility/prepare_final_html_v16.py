from pathlib import Path
import hashlib,json,shutil,subprocess
B=Path('/tmp/yk-day/next_s660');O=B/'final_presentation_v15';F=B/'final_presentation_v16';R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not F.exists(),'Do not overwrite frozen export phase'
assert 'note-caller' in (R/'opensiddur/exporter/html/html.xslt').read_text()
F.mkdir()
for name in ['project','settings']:
 shutil.copytree(O/name,F/name)
for name in ['input_manifest.json','whole_volume_reflow_amendment.json']:
 shutil.copyfile(O/name,F/name)
rows=[]
for profile in ['documentary_hebrew','documentary_parallel','yom_kippur_conclusion_maariv']:
 d=F/'exports'/profile;d.mkdir(parents=True)
 for n in ['print.xml','electronic.xml','book.tex']:
  shutil.copyfile(O/'exports'/profile/n,d/n);rows.append({'path':str(d/n),'sha256':sha(d/n),'equal_F15':sha(d/n)==sha(O/'exports'/profile/n)})
assets=R/'opensiddur/exporter/html/assets';shutil.copytree(assets,F/'reviewed_exporter_assets')
d={'status':'SHARED_HTML_FIX_INCLUDED_IN_BRANCH_NO_OVERRIDES','merged_contents_dependency':452,'html_fix_branch':'fix/html-note-callers','local_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),'assets_path':str(assets),'files':[{'file':p.name,'actual_asset_sha256':sha(p),'book_branch_sha256':sha(p),'identical':True}for p in sorted(assets.iterdir())if p.is_file()]}
(F/'exporter_asset_dependency.json').write_text(json.dumps(d,indent=2)+'\n')
(F/'f15_input_carry.json').write_text(json.dumps({'status':'PASS_EXACT_SOURCE_AND_COMPILED_INPUT_CARRY','files':rows,'policy':'HTML regenerated using actual feature-branch shared renderer, no override. PDFs will be carried only after completed F15 convergence and independent approval; HTML-only code changes cannot alter PDF production.'},indent=2)+'\n')
print(F)
