from pathlib import Path
import time,subprocess,shutil
Q=Path(__file__).parent;R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master')
while not all((Q/m/'browser.json').exists()for m in['baseline','candidate']) or not(Q/'candidate/optional_navigation.json').exists():time.sleep(3)
for mode in['baseline','candidate']:
 d=Q/mode;old=Q/'initial_long_fixture_headings'/mode;old.mkdir(parents=True,exist_ok=True)
 for p in d.iterdir():
  if p.is_file():shutil.copy2(p,old/p.name)
ps=[]
for mode in ['baseline','candidate']:
 p=subprocess.Popen([str(R/'.venv/bin/python'),str(Q/'render_v2.py'),mode],cwd=R,stdin=subprocess.DEVNULL,stdout=(Q/('render_v2_'+mode+'.log')).open('w'),stderr=subprocess.STDOUT,start_new_session=True);ps.append((mode,p))
for mode,p in ps:
 assert p.wait()==0
 d=Q/mode
 for f in d.glob('*.png'):f.unlink()
 for profile in ['documentary_hebrew','documentary_parallel','expanded_closing']:subprocess.run(['pdftoppm','-r','110','-png',str(d/(profile+'.pdf')),str(d/(profile+'_pdf'))],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 subprocess.run(['node',str(Q/'capture.mjs'),str(d)],check=True,stdout=(Q/('capture_v2_'+mode+'.log')).open('w'),stderr=subprocess.STDOUT)
subprocess.run(['node',str(Q/'optional_navigation.mjs'),str(Q/'candidate')],check=True,stdout=(Q/'optional_navigation_v2.log').open('w'),stderr=subprocess.STDOUT)
print('RETAKE_PASS',flush=True)
