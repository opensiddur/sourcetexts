from pathlib import Path
import json,hashlib
from copy import deepcopy
from PIL import Image
r=Path('/tmp/yk-day');out=r/'pesuqei_s26_s57';base=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-sources/master/sources/marmorstein_rosh_hashanah_2/batches')
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def remap(x):
 if isinstance(x,dict):
  d={k:remap(v) for k,v in x.items()}
  if isinstance(d.get('scan'),str) and d['scan'].startswith('s'):
   n=int(d['scan'][1:]);assert 46<=n<=77,n;d['scan']='s'+str(n-20)
  return d
 if isinstance(x,list):return [remap(v) for v in x]
 if isinstance(x,str):
  return x.replace(':siddur:rosh_hashanah/morning_song_shema',':siddur:yom_kippur/daytime/morning_song_shema').replace('prayerbook_for_the_new_year_second_day','prayerbook_for_the_day_of_atonement').replace('mahzor-lyom-sheni-shel-rosh-hashanah-day-two-jenny-marmorstein-1965','mahzor-lyom-kipur-jenny-marmorstein-1965').replace('/page/n71.jpg','/page/n51.jpg')
 return x
units=[];order=[];corrections=[];donors=[]
for nm in ('pesuqei_s46_s63','pesuqei_close_s64_s81'):
 b=base/nm;readings=read(b/'working/readings.json');recipe=read(b/'pesuqei_units.json');chosen=[u for u in readings['units'] if max(int(f['scan'][1:]) for ss in u['languages'].values() for s in ss for f in s['fragments'])<=77];keys={u['stem'] for u in chosen};units+=remap(chosen);order+=remap([x for x in recipe['order'] if x['key'] in keys]);corrections+=remap(recipe.get('corrections',[]));donors.append({'directory':str(b),'reading_sha256':hashlib.sha256((b/'working/readings.json').read_bytes()).hexdigest(),'purpose':'Candidate only; target images determine every reading and boundary.'})
# Clone has not been checked against target and grants no acceptance.
d={'status':'candidate_requiring_target_image_comparison','units':units,'donor_candidates':donors,'scope':[26,57]};(out/'candidate.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');(out/'candidate_recipe.json').write_text(json.dumps({'order':order,'corrections':corrections},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
pages={n:[] for n in range(26,58)}
for u in units:
 for lang,ss in u['languages'].items():
  for i,s in enumerate(ss):
   for j,f in enumerate(s['fragments']):pages[int(f['scan'][1:])].append({'unit':u['stem'],'language':lang,'segment':i,'fragment':j,'text':f['text'],'printed_page':f['printed_page']})
(out/'candidate_pages.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
bands=out/'bands';bands.mkdir(exist_ok=True);images=[]
for n in range(26,58):
 p=r/f'cache/marmorstein_yom_kippur_day/pages/s{n}.jpg'
 im=Image.open(p);im.load();w,h=im.size
 for j,(top,bottom) in enumerate([(0,int(h*.39)),(int(h*.32),int(h*.72)),(int(h*.65),h)]):
  q=bands/f's{n}-band{j+1}.png';im.crop((0,top,w,bottom)).save(q);images.append({'path':str(q),'sha256':hashlib.sha256(q.read_bytes()).hexdigest()})
images += [{'path':str(r/f'cache/marmorstein_yom_kippur_day/pages/s{n}.jpg'),'sha256':hashlib.sha256((r/f'cache/marmorstein_yom_kippur_day/pages/s{n}.jpg').read_bytes()).hexdigest()} for n in range(26,58)]
(out/'image_manifest.json').write_text(json.dumps(images,indent=2)+'\n',encoding='utf-8');print(len(units),'candidateunits',len(order),'orderitems',len(images),'preflightedimages')
