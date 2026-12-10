from pathlib import Path
from PIL import Image,ImageDraw
import json
p=Path(__file__).resolve().parent;o=p/'contact_sheets';o.mkdir(exist_ok=True);sets={}
for key,v in json.loads((p/'final_navigation.json').read_text())['layouts'].items():sets['navigation-'+key]=[f'{key}-toc-{i}.jpg' for i in range(v['toc_count'])]
for key in json.loads((p/'caption_visuals.json').read_text())['layouts']:sets['captions-'+key]=sorted(x.name for x in p.glob(key+'-caption-focused-*.jpg'))
for key,files in sets.items():
 w=390 if '-390' in key else 640;h=1000 if w==390 else 500
 for off in range(0,len(files),6):
  c=Image.new('RGB',(w*3,(h+30)*2),'white');d=ImageDraw.Draw(c)
  for j,f in enumerate(files[off:off+6]):
   im=Image.open(p/f);im.thumbnail((w,h));x=j%3*w;y=j//3*(h+30);c.paste(im,(x,y+20));d.text((x+2,y+2),f,fill='black')
  c.save(o/(key+'-'+str(off//6+1)+'.jpg'),quality=85)
