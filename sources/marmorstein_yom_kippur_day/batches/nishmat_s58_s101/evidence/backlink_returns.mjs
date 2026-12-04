import {spawn} from 'node:child_process';
import fs from 'node:fs/promises';
import {createHash} from 'node:crypto';
import os from 'node:os';
import path from 'node:path';
const teamRoot='/tmp/yk-day/nishmat_s58_s101';
const stamp=process.env.EXPORT_STAMP||'exports';
const root=teamRoot+'/'+stamp;
const cache=await fs.mkdtemp(path.join(os.tmpdir(),'day2-html-review-'));
const server=spawn('/usr/bin/python3',['-m','http.server','57727','--bind','127.0.0.1','--directory',root],{stdio:'ignore'});
const chrome=spawn('/usr/bin/google-chrome',['--headless','--no-sandbox','--disable-gpu','--disable-dev-shm-usage','--remote-debugging-port=57728','--user-data-dir='+cache,'about:blank'],{stdio:'ignore'});
const delay=ms=>new Promise(r=>setTimeout(r,ms));let ws;
try {
 let target;
 for(let i=0;i<100;i++){try{target=await(await fetch('http://127.0.0.1:57728/json/new?about:blank',{method:'PUT'})).json();break;}catch{await delay(100);}}
 if(!target)throw Error('Chrome did not start');
 ws=new WebSocket(target.webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j;});
 let sequence=0;const pending=new Map(),errors=[],openedWindows=[];
 ws.onmessage=event=>{const value=JSON.parse(event.data);if(value.id){const item=pending.get(value.id);if(item){pending.delete(value.id);value.error?item.reject(Error(JSON.stringify(value.error))):item.resolve(value.result);}}else if(value.method==='Page.windowOpen'){openedWindows.push(value.params);}else if(value.method==='Runtime.exceptionThrown'){errors.push(value.params.exceptionDetails.text);}};
 function rpc(method,params={}){return new Promise((resolve,reject)=>{const id=++sequence;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));});}
 async function evaluate(expression){const r=await rpc('Runtime.evaluate',{expression,userGesture:true,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;}
 await rpc('Page.enable');await rpc('Runtime.enable');
 async function navigate(name,width=1280){await rpc('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:width<500});await rpc('Page.navigate',{url:'http://127.0.0.1:57727/'+name+'/book.html'});for(let i=0;i<100;i++){await delay(80);if(await evaluate("document.readyState==='complete'&&!!document.getElementById('os-book')"))break;}await delay(250);}
 async function screenshot(file,needle){if(needle)await evaluate(`(()=>{const n=[...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].find(n=>n.textContent.trim()===${JSON.stringify(needle)});if(n)window.scrollTo(0,n.getBoundingClientRect().top+window.scrollY-65);return !!n;})()`);await delay(400);const r=await rpc('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});await fs.writeFile(file,Buffer.from(r.data,'base64'));}




 const report={};
 for(const name of ['documentary_hebrew','documentary_parallel']){
  report[name]={};
  for(const width of [390,1280]){
   await navigate(name,width);
   const duplicates=await evaluate(`(()=>{const links=[...document.querySelectorAll('a.scan-link')];const seen=new Set();return links.flatMap((a,i)=>{const duplicate=seen.has(a.href);seen.add(a.href);return duplicate?[i]:[];});})()`);
   report[name][width]=[];
   for(const index of duplicates){
    await evaluate(`(()=>{const a=document.querySelectorAll('a.scan-link')[${index}];(a.closest('.par')||a).scrollIntoView({behavior:'instant',block:'center'});})()`);await delay(350);
    await evaluate(`document.querySelectorAll('a.scan-link')[${index}].scrollIntoView({behavior:'instant',block:'center'})`);await delay(350);
    const geometry=await evaluate(`(()=>{const a=document.querySelectorAll('a.scan-link')[${index}];const b=a.getBoundingClientRect(),h=document.elementFromPoint((b.left+b.right)/2,(b.top+b.bottom)/2);return {index:${index},href:a.href,left:b.left,right:b.right,width:b.width,hit:h===a||a.contains(h)};})()`);
    if(geometry.left<0||geometry.right>width||geometry.width<4||!geometry.hit)throw Error(JSON.stringify({name,width,geometry}));report[name][width].push(geometry);
   }
  }
 }
 await fs.writeFile(teamRoot+'/review/backlink_return_checks.json',JSON.stringify(report,null,2)+'\n');
}finally{if(ws)ws.close();chrome.kill('SIGTERM');server.kill('SIGTERM');await delay(300);await fs.rm(cache,{recursive:true,force:true});}
