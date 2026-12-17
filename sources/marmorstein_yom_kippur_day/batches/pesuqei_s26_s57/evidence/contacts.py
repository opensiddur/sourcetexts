from pathlib import Path
from PIL import Image,ImageDraw
b=Path(__file__).parent/'review/pdf'
for prof in ['documentary_hebrew','documentary_parallel']:
 for old in b.glob(prof+'-contact-*.jpg'):old.unlink()
 pages=sorted((b/prof).glob('page-*.png'))
 for k in range(0,len(pages),6):
  im=Image.new('RGB',(900,1950),'white');draw=ImageDraw.Draw(im)
  for j,p in enumerate(pages[k:k+6]):
   with Image.open(p) as page:
    page.thumbnail((435,615));x=(j%2)*450;y=(j//2)*650;im.paste(page,(x,y+25));draw.text((x+10,y+5),f'{prof} {p.stem}',fill='black')
  im.save(b/(prof+f'-contact-{k//6+1}.jpg'))
print('Current contact sheets regenerated')
