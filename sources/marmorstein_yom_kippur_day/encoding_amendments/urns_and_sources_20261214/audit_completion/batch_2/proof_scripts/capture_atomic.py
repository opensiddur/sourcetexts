from pathlib import Path
import subprocess,time,json
B=Path(__file__).parent;O=B/'atomic_bible';started=set();done=set();active={};records=[];start=time.time()
while len(done)<16:
 for d in sorted(O.glob('sample_*')):
  if len(active)>=4:break
  if d.name in started or not(d/'PASS').exists():continue
  started.add(d.name)
  png=[]
  for pr in ['documentary_hebrew','documentary_parallel']:
   p=subprocess.Popen(['pdftoppm','-r','100','-png',str(d/(pr+'.pdf')),str(d/(pr+'_pdf'))],stdin=subprocess.DEVNULL,stdout=(d/(pr+'_png.log')).open('w'),stderr=subprocess.STDOUT);png.append(p)
  p=subprocess.Popen(['node',str(B/'capture_review.mjs'),str(d)],stdin=subprocess.DEVNULL,stdout=(d/'capture.log').open('w'),stderr=subprocess.STDOUT);active[d.name]=(p,png,d)
 for k,(p,ps,d)in list(active.items()):
  if p.poll()is None or any(q.poll()is None for q in ps):continue
  assert p.returncode==0,(k,'browser_failed')
  assert all(q.returncode==0 for q in ps),(k,'png_failed');r=json.loads((d/'browser.json').read_text());assert r['status']=='PASS',(k,r['errors']);records.append({'sample':k,'browser_status':r['status'],'image_count':len(list(d.glob('*.png')))});done.add(k);del active[k];print('CAPTURE_PASS',k,flush=True)
 if time.time()-start>1200:raise RuntimeError('Timed out waiting for atomic builds')
 time.sleep(1)
(O/'capture_receipt.json').write_text(json.dumps({'status':'PASS','samples':records},indent=2)+'\n');print('ALL_ATOMIC_CAPTURE_PASS',flush=True)
