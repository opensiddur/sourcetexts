import {spawn} from 'node:child_process';
import fs from 'node:fs/promises';
import {createHash} from 'node:crypto';
import os from 'node:os';
import path from 'node:path';
const teamRoot='/tmp/yk-day/nishmat_s58_s101';
const stamp=process.env.EXPORT_STAMP||'exports';
const root=teamRoot+'/'+stamp;
const cache=await fs.mkdtemp(path.join(os.tmpdir(),'day2-html-review-'));
const server=spawn('/usr/bin/python3',['-m','http.server','57767','--bind','127.0.0.1','--directory',root],{stdio:'ignore'});
const chrome=spawn('/usr/bin/google-chrome',['--headless','--no-sandbox','--disable-gpu','--disable-dev-shm-usage','--remote-debugging-port=57768','--user-data-dir='+cache,'about:blank'],{stdio:'ignore'});
const delay=ms=>new Promise(r=>setTimeout(r,ms));let ws;
try {
 let target;
 for(let i=0;i<100;i++){try{target=await(await fetch('http://127.0.0.1:57768/json/new?about:blank',{method:'PUT'})).json();break;}catch{await delay(100);}}
 if(!target)throw Error('Chrome did not start');
 ws=new WebSocket(target.webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j;});
 let sequence=0;const pending=new Map(),errors=[],openedWindows=[];
 ws.onmessage=event=>{const value=JSON.parse(event.data);if(value.id){const item=pending.get(value.id);if(item){pending.delete(value.id);value.error?item.reject(Error(JSON.stringify(value.error))):item.resolve(value.result);}}else if(value.method==='Page.windowOpen'){openedWindows.push(value.params);}else if(value.method==='Runtime.exceptionThrown'){errors.push(value.params.exceptionDetails.text);}};
 function rpc(method,params={}){return new Promise((resolve,reject)=>{const id=++sequence;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));});}
 async function evaluate(expression){const r=await rpc('Runtime.evaluate',{expression,userGesture:true,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;}
 await rpc('Page.enable');await rpc('Runtime.enable');
 async function navigate(name,width=1280){await rpc('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:width<500});await rpc('Page.navigate',{url:'http://127.0.0.1:57767/'+name+'/book.html'});for(let i=0;i<100;i++){await delay(80);if(await evaluate("document.readyState==='complete'&&!!document.getElementById('os-book')"))break;}await delay(250);}
 async function screenshot(file,needle){if(needle)await evaluate(`(()=>{const n=[...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].find(n=>n.textContent.trim()===${JSON.stringify(needle)});if(n)window.scrollTo(0,n.getBoundingClientRect().top+window.scrollY-65);return !!n;})()`);await delay(400);const r=await rpc('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});await fs.writeFile(file,Buffer.from(r.data,'base64'));}




const recipe=JSON.parse(await fs.readFile(teamRoot+'/encoding_recipe.provisional.json','utf8'));
const rows=recipe.order.flatMap(x=>x.ranges||[]).filter(x=>x.alignment_corresp).map(x=>x.alignment_corresp);
const report={};
for(const width of [390,1280]){
 await navigate('documentary_parallel',width);
 report[width]=await evaluate(`(()=>{const rows=${JSON.stringify(rows)};return rows.map(id=>{const n=document.getElementById(id);const row=n&&n.closest('.par');return {id,columns:row?[...row.querySelectorAll(':scope > .col')].map(col=>({lang:col.lang,text:col.textContent.trim()})):[]};});})()`);
 if(report[width].length!==22||report[width].some(r=>r.columns.length!==2||r.columns.some(c=>!c.text)))throw Error('Missing bilingual Ofan row');
 for(const index of (width===390?[0,6,12,18]:[0,7,15])){
  for(let attempt=0;attempt<8;attempt++){
   await evaluate(`(()=>{const n=document.getElementById(${JSON.stringify(rows[index])});window.scrollTo(0,n.getBoundingClientRect().top+window.scrollY-80);})()`);
   await delay(180);
  }
  const top=await evaluate(`document.getElementById(${JSON.stringify(rows[index])}).getBoundingClientRect().top`);
  if(Math.abs(top-80)>12)throw Error('Ofan capture not at requested row '+index+' '+top);
  await delay(100);const snap=await rpc('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});await fs.writeFile(teamRoot+'/review/ofan-'+width+'-row'+(index+1)+'.png',Buffer.from(snap.data,'base64'));
 }
}
await fs.writeFile(teamRoot+'/review/ofan_browser_rows.json',JSON.stringify(report,null,2)+'\n');
}finally{if(ws)ws.close();chrome.kill('SIGTERM');server.kill('SIGTERM');await delay(300);await fs.rm(cache,{recursive:true,force:true});}
