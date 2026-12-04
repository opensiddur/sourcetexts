from pathlib import Path
from PIL import Image
import subprocess
from concurrent.futures import ThreadPoolExecutor
r=Path('/tmp/yk-day/morning-adjudication');images=Path('/tmp/yk-day/cache/marmorstein_yom_kippur_day/pages')
def run(n):
 d=r/f'fine_tiles_s{n}';d.mkdir(exist_ok=True)
 with Image.open(images/f's{n}.jpg') as im:
  im.load();w,h=im.size
  # Half-width windows at 2x show marks at twice native apparent size.
  # Row overlap preserves points/diacritics at tile edges.
  for row,y in enumerate(range(int(h*.06),int(h*.97),150)):
   for col,(a,b) in enumerate([(int(w*.08),int(w*.53)),(int(w*.47),int(w*.94))]):
    c=im.crop((a,max(0,y-30),b,min(h,y+180)));c.resize((c.width*2,c.height*2)).save(d/f'r{row:02d}-'+Path('R' if col else 'L')) if False else None
    c.resize((c.width*2,c.height*2)).save(d/f'r{row:02d}-{("left" if col==0 else "right")}.png')
 prompt=f'''Fresh blind detailed image reading of public-domain Hebrew prayerbook physical scan {n}. Files r00-left.png, r00-right.png etc are enlarged overlapping half-width image crops. At each row, Hebrew reads RIGHT tile first then LEFT, with horizontal and vertical overlap. Read every tile with Read. These have been enlarged twice; inspect the marks, do not use expected prayer or biblical wording. Return complete page text with exact pointing and an occurrence table of printed cantillation signs + host letters. Do not transcribe overlap twice. For uncertain marks say exact location and neutral visual evidence; report absent cantillation where actual print lacks it. Include metegs, dageshes/mappiq, vowel differences, maqaf and source oddities without normalization. No prior transcription is provided. Your role is independent blind fine-mark reviewer.''' 
 with (r/f'fine_tiles_s{n}.raw.json').open('w',encoding='utf-8') as out,(r/f'fine_tiles_s{n}.err').open('w',encoding='utf-8') as err:
  z=subprocess.run(['claude','-p','--model','claude-opus-5-5','--effort','medium','--output-format','json','--tools','Read','--allowedTools','Read','--add-dir',str(d)],input=prompt,cwd=d,text=True,stdout=out,stderr=err).returncode
 print(n,z,flush=True)
with ThreadPoolExecutor(max_workers=4) as p:list(p.map(run,[20,21,22,23]))
