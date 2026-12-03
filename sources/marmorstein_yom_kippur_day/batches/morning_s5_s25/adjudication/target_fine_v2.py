from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess,shutil,json
r=Path('/tmp/yk-day/morning-adjudication')
def run(n):
 src=r/f'fine_tiles_s{n}';dst=r/f'target_fine_s{n}';dst.mkdir(exist_ok=True)
 rows={20:range(8,13),21:range(0,8),22:range(7,14),23:range(0,4)}[n]
 for row in rows:
  for side in ['left','right']:
   p=src/f'r{row:02d}-{side}.png'
   if p.exists():shutil.copyfile(p,dst/p.name)
 files = sorted(dst.glob('*.png'), key=lambda p: (p.name.split('-')[0], 0 if 'right' in p.name else 1))
 prompt='Exact image paths in reading order: '+json.dumps([str(p) for p in files])+'\n'+f'''Read every enlarged overlapping half-line tile in this directory (physical scan {n}). At each numeric row read RIGHT tile then LEFT; adjacent rows overlap. Give exact text with printed points and an explicit list of cantillation sign + host letter in each actual word. No expected text or another reading is supplied. Read using Read. Scope is only this pictured region, supplementing a prior independently read full page; do not invent outside words. These are doubled-size crops to make fine marks visible. Distinguish meteg from cantillation; do not supply absent accents. Report confidence and exact unresolved occurrences. Return concise JSON only.''' 
 with (r/f'target_fine_v2_s{n}.raw.json').open('w',encoding='utf-8') as out,(r/f'target_fine_v2_s{n}.err').open('w',encoding='utf-8') as err:
  z=subprocess.run(['claude','-p','--model','claude-opus-5-5','--effort','medium','--output-format','json','--tools','Read','--allowedTools','Read','--add-dir',str(dst)],input=prompt,cwd=dst,text=True,stdout=out,stderr=err).returncode
 print(n,z,flush=True)
with ThreadPoolExecutor(max_workers=4) as p:list(p.map(run,[20,21,22,23]))
