from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import subprocess,json,hashlib
B=Path(__file__).parent
jobs=[(j['name'],j['question'])for j in json.loads((B/'wave2_jobs.json').read_text())]
def run(job):
 name,question=job;image=B/(name+'.png');prompt=f'''You are a dedicated independent reader assigned ONLY this individual source question. Use Read to inspect the preflighted enlarged image {image}. No other transcription, Bible, model conclusions, repository search or familiar-word normalization. Question: {question}\nAnswer one JSON object: answer, confidence (high/medium/low), visible_evidence, uncertainty, mark_by_mark where relevant. If you cannot confidently settle it, state exactly which glyph/mark remains unresolved. Do not guess. The image hash is {hashlib.sha256(image.read_bytes()).hexdigest()}.'''
 (B/(name+'_prompt.txt')).write_text(prompt)
 with (B/(name+'_claude.json')).open('x')as out,(B/(name+'_claude.err')).open('x')as err:
  p=subprocess.run(['claude','-p','--model','claude-opus-5-5','--effort','medium','--output-format','json','--tools','Read','--allowedTools','Read','--add-dir',str(B)],input=prompt,text=True,stdout=out,stderr=err,cwd=B)
 return {'question':name,'exit':p.returncode}
with ThreadPoolExecutor(max_workers=3)as pool:
 for f in as_completed([pool.submit(run,j)for j in jobs]):
  try:print(json.dumps(f.result()),flush=True)
  except Exception as e:print(json.dumps({'error':str(e)}),flush=True)
