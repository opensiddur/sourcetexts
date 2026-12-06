from PIL import Image,ImageDraw
from pathlib import Path
p=Path(__file__).resolve().parent;o=p/'contact_sheets';o.mkdir(exist_ok=True)
for profile in ['documentary_hebrew','documentary_parallel']:
 for width in [1280,390]:
  key=f'{profile}-{width}';files=sorted(p.glob(key+'-continuous-*.jpg'))
  for start in range(0,len(files),6):
   w=640 if width==1280 else 390;h=500 if width==1280 else 1000;c=Image.new('RGB',(w*3,(h+35)*2),'white');d=ImageDraw.Draw(c)
   for j,f in enumerate(files[start:start+6]):
    im=Image.open(f);im.thumbnail((w,h));x=(j%3)*w;y=(j//3)*(h+35);c.paste(im,(x,y+20));d.text((x+2,y+2),f.name,fill='black')
   c.save(o/(key+'-sheet-'+str(start//6+1).zfill(2)+'.jpg'),quality=85)
  print(key,len(files))
