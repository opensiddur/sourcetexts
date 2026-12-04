from pathlib import Path
import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
root=Path('/tmp/yk-day/pesuqei_s26_s57')
def read(n):
 paths=[root/'bands'/f's{n}-band{i}.png' for i in range(1,4)]
 prompt='Read these exact three overlapping source-image files using Read: '+', '.join(map(str,paths))+f'. Independently transcribe physical scan {n}, complete ordered Hebrew lines with every printed cantillation, vowel,dagesh,rafe,meteg,mappiq,maqaf,paseq and punctuation. Identify every accent by word and host letter. Do not normalize from remembered Bible. Cantillation must NOT be omitted. If a sign is uncertain, explicitly identify word,visible evidence and exact doubt. Preserve source full/defective spellings and nonstandard points. Return JSON with lines, accents_and_hosts, uncertainties.'
 with (root/'adjudication'/f'marks-s{n}-raw.json').open('w') as o,(root/'adjudication'/f'marks-s{n}.err').open('w') as e:
  p=subprocess.run(['claude','-p','--model','claude-opus-5-5','--effort','medium','--output-format','json','--tools','Read','--allowedTools','Read','--add-dir',str(root/'bands')],cwd=root/'bands',input=prompt,text=True,stdout=o,stderr=e)
 print(n,p.returncode,flush=True)
with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(read,[54,56]))
