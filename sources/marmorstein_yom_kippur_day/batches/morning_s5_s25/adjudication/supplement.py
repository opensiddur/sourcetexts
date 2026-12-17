from pathlib import Path
from PIL import Image
import subprocess,json,hashlib
from concurrent.futures import ThreadPoolExecutor
r=Path('/tmp/yk-day/morning-adjudication');images=Path('/tmp/yk-day/cache/marmorstein_yom_kippur_day/pages')
def run(n):
 d=r/f'supplement_s{n}';d.mkdir(exist_ok=True)
 with Image.open(images/f's{n}.jpg') as im:
  im.load();w,h=im.size
  for i,(a,b) in enumerate([(0,.38),(.30,.70),(.62,1)]):
   c=im.crop((0,int(h*a),w,int(h*b)));c.save(d/f'band{i+1}.png')
 prompt=f'''Independently transcribe the printed text of physical scan {n} using all three enlarged overlapping image bands in this directory (band1.png, band2.png, band3.png). This is a fresh blind fine-mark reading: no other transcription is available. Read the images using Read. Return JSON with all exact Hebrew words and all printed pointing/cantillation, metegs, dageshes, mappiq, maqaf and punctuation, in page order. Identify each cantillation sign and host letter explicitly for biblical passages as an additional table; distinguish meteg from cantillation and report uncertain signs honestly. Include tiny Rashi/German rubrics, references and all margin cues. Bands overlap; do not duplicate overlapping lines. Inspect at readable size. Do not omit cantillation or infer missing points from familiar text. Give uncertainties and confidence by occurrence, not a global disclaimer.''' 
 with (r/f'supplement_s{n}.raw.json').open('w',encoding='utf-8') as out,(r/f'supplement_s{n}.err').open('w',encoding='utf-8') as err:
  z=subprocess.run(['claude','-p','--model','claude-opus-5-5','--effort','medium','--output-format','json','--tools','Read','--allowedTools','Read','--add-dir',str(d)],input=prompt,cwd=d,text=True,stdout=out,stderr=err).returncode
 print(n,z,flush=True)
with ThreadPoolExecutor(max_workers=3) as p:list(p.map(run,[20,21,22]))
