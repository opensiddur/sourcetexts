from pathlib import Path
import subprocess,time,json
Q=Path(__file__).parent
for mode in ['baseline','candidate']:
 while 'RENDER_PASS '+mode not in (Q/('render_expanded_'+mode+'.log')).read_text():time.sleep(5)
 d=Q/mode
 for profile in ['documentary_hebrew','documentary_parallel','expanded_closing']:
  subprocess.run(['pdftoppm','-r','110','-png',str(d/(profile+'.pdf')),str(d/(profile+'_pdf'))],check=True,stdout=subprocess.DEVNULL,stderr=(Q/('pdftoppm_'+mode+'.log')).open('a'))
 subprocess.run(['node',str(Q/'capture.mjs'),str(d)],check=True,stdout=(Q/('capture_'+mode+'.log')).open('w'),stderr=subprocess.STDOUT)
print('ALL_CAPTURE_PASS',flush=True)
