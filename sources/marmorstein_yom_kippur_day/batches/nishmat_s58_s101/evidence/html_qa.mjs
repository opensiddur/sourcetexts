import {spawn} from 'node:child_process';
import fs from 'node:fs/promises';
import {createHash} from 'node:crypto';
import os from 'node:os';
import path from 'node:path';
const teamRoot='/tmp/yk-day/nishmat_s58_s101';
const stamp=process.env.EXPORT_STAMP||'exports';
const root=teamRoot+'/'+stamp;
const cache=await fs.mkdtemp(path.join(os.tmpdir(),'day2-html-review-'));
const server=spawn('/usr/bin/python3',['-m','http.server','57707','--bind','127.0.0.1','--directory',root],{stdio:'ignore'});
const chrome=spawn('/usr/bin/google-chrome',['--headless','--no-sandbox','--disable-gpu','--disable-dev-shm-usage','--remote-debugging-port=57708','--user-data-dir='+cache,'about:blank'],{stdio:'ignore'});
const delay=ms=>new Promise(r=>setTimeout(r,ms));let ws;
try {
 let target;
 for(let i=0;i<100;i++){try{target=await(await fetch('http://127.0.0.1:57708/json/new?about:blank',{method:'PUT'})).json();break;}catch{await delay(100);}}
 if(!target)throw Error('Chrome did not start');
 ws=new WebSocket(target.webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j;});
 let sequence=0;const pending=new Map(),errors=[],openedWindows=[];
 ws.onmessage=event=>{const value=JSON.parse(event.data);if(value.id){const item=pending.get(value.id);if(item){pending.delete(value.id);value.error?item.reject(Error(JSON.stringify(value.error))):item.resolve(value.result);}}else if(value.method==='Page.windowOpen'){openedWindows.push(value.params);}else if(value.method==='Runtime.exceptionThrown'){errors.push(value.params.exceptionDetails.text);}};
 function rpc(method,params={}){return new Promise((resolve,reject)=>{const id=++sequence;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));});}
 async function evaluate(expression){const r=await rpc('Runtime.evaluate',{expression,userGesture:true,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;}
 await rpc('Page.enable');await rpc('Runtime.enable');
 async function navigate(name,width=1280){await rpc('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:width<500});await rpc('Page.navigate',{url:'http://127.0.0.1:57707/'+name+'/book.html'});for(let i=0;i<100;i++){await delay(80);if(await evaluate("document.readyState==='complete'&&!!document.getElementById('os-book')"))break;}await delay(250);}
 async function screenshot(file,needle){if(needle)await evaluate(`(()=>{const n=[...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].find(n=>n.textContent.trim()===${JSON.stringify(needle)});if(n)window.scrollTo(0,n.getBoundingClientRect().top+window.scrollY-65);return !!n;})()`);await evaluate('(async()=>{await document.fonts.ready;await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));})()');const r=await rpc('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});await fs.writeFile(file,Buffer.from(r.data,'base64'));}



 const out=teamRoot+'/review', report={};
 for(const n of ['documentary_hebrew','documentary_parallel']){
   report[n]={};
   for(const w of [1280,390]){
     await navigate(n,w);
     const result=await evaluate(String.raw`(()=>{const urls=[...document.querySelectorAll('a[href]')].filter(a=>a.href.includes('mahzor-lyom-kipur')&&a.href.includes('/page/'));return {count:urls.length,visible:urls.filter(a=>a.getClientRects().length).length,viewport:innerWidth,width:document.documentElement.scrollWidth,refs:urls.map(a=>a.href)}})()`);
     report[n][w]=result;
     const expected=n==='documentary_parallel'?Array.from({length:101},(_,i)=>i):[0,1,2,3,4,5,7,9,11,13,15,17,19,20,21,22,23,24,...Array.from({length:16},(_,i)=>25+2*i),...Array.from({length:22},(_,i)=>57+2*i),60].sort((a,b)=>a-b); const actual=[...new Set(result.refs.map(u=>Number(u.match(/\/page\/n(\d+)/)[1])))].sort((a,b)=>a-b); if(JSON.stringify(actual)!==JSON.stringify(expected)||result.width>w+2)throw Error(n+JSON.stringify({...result,expected,actual}));
     for(const i of expected){
       await evaluate(`(()=>{const n=${i};const x=[...document.querySelectorAll('a[href]')].find(a=>a.href.includes('mahzor-lyom-kipur')&&a.href.split('/page/n')[1]?.split(/[._]/)[0]===String(n)&&!a.closest('[popover]'));if(!x)throw Error('Missing scan '+n);(x.closest('.par')||x).scrollIntoView({behavior:'instant',block:'center'});})()`);
       await delay(80);
       await evaluate(`(()=>{const n=${i};const x=[...document.querySelectorAll('a[href]')].find(a=>a.href.includes('mahzor-lyom-kipur')&&a.href.split('/page/n')[1]?.split(/[._]/)[0]===String(n)&&a.getClientRects().length&&!a.closest('[popover]'));if(!x)throw Error('Invisible scan '+n);x.scrollIntoView({behavior:'instant',block:'center'});})()`);
       await delay(80);
       const geom=await evaluate(`(()=>{const n=${i};const x=[...document.querySelectorAll('a[href]')].find(a=>a.href.includes('mahzor-lyom-kipur')&&a.href.split('/page/n')[1]?.split(/[._]/)[0]===String(n)&&a.getClientRects().length&&!a.closest('[popover]'));if(!x)throw Error('Invisible scan '+n);const b=x.getBoundingClientRect();const hit=document.elementFromPoint((b.left+b.right)/2,(b.top+b.bottom)/2);return {left:b.left,right:b.right,top:b.top,bottom:b.bottom,width:b.width,hit:hit===x||x.contains(hit),hitHtml:hit?.outerHTML.slice(0,240)}})()`);
       (result.geometry??=[]).push(geom);
       if(geom.left<0||geom.right>w||geom.width<4||!geom.hit){await screenshot(out+'/failed-'+n+'-'+w+'-s'+(i+1)+'.png');throw Error(JSON.stringify({n,w,i,geom}));}
       await screenshot(out+'/'+n+'-'+w+'-s'+(i+1)+'.png');
     }
   }
 }
 if(errors.length)throw Error(JSON.stringify(errors));
 await fs.writeFile(out+'/browser.json',JSON.stringify(report,null,2)+'\n');
}finally{if(ws)ws.close();chrome.kill('SIGTERM');server.kill('SIGTERM');await delay(300);await fs.rm(cache,{recursive:true,force:true});}
