import {spawn} from 'node:child_process';
import fs from 'node:fs/promises';
import {createHash} from 'node:crypto';
import os from 'node:os';
import path from 'node:path';
const teamRoot='/tmp/yk-day';
const stamp=process.env.EXPORT_STAMP||'exports';
const root=teamRoot+'/'+stamp;
const cache=await fs.mkdtemp(path.join(os.tmpdir(),'day2-html-review-'));
const server=spawn('/usr/bin/python3',['-m','http.server','57617','--bind','127.0.0.1','--directory',root],{stdio:'ignore'});
const chrome=spawn('/usr/bin/google-chrome',['--headless','--no-sandbox','--disable-gpu','--disable-dev-shm-usage','--remote-debugging-port=57618','--user-data-dir='+cache,'about:blank'],{stdio:'ignore'});
const delay=ms=>new Promise(r=>setTimeout(r,ms));let ws;
try {
 let target;
 for(let i=0;i<100;i++){try{target=await(await fetch('http://127.0.0.1:57618/json/new?about:blank',{method:'PUT'})).json();break;}catch{await delay(100);}}
 if(!target)throw Error('Chrome did not start');
 ws=new WebSocket(target.webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j;});
 let sequence=0;const pending=new Map(),errors=[],openedWindows=[];
 ws.onmessage=event=>{const value=JSON.parse(event.data);if(value.id){const item=pending.get(value.id);if(item){pending.delete(value.id);value.error?item.reject(Error(JSON.stringify(value.error))):item.resolve(value.result);}}else if(value.method==='Page.windowOpen'){openedWindows.push(value.params);}else if(value.method==='Runtime.exceptionThrown'){errors.push(value.params.exceptionDetails.text);}};
 function rpc(method,params={}){return new Promise((resolve,reject)=>{const id=++sequence;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));});}
 async function evaluate(expression){const r=await rpc('Runtime.evaluate',{expression,userGesture:true,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;}
 await rpc('Page.enable');await rpc('Runtime.enable');
 async function navigate(name,width=1280){await rpc('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:width<500});await rpc('Page.navigate',{url:'http://127.0.0.1:57617/'+name+'/book.html'});for(let i=0;i<100;i++){await delay(80);if(await evaluate("document.readyState==='complete'&&!!document.getElementById('os-book')"))break;}await delay(250);}
 async function screenshot(file,needle){if(needle)await evaluate(`(()=>{const n=[...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].find(n=>n.textContent.trim()===${JSON.stringify(needle)});if(n)window.scrollTo(0,n.getBoundingClientRect().top+window.scrollY-65);return !!n;})()`);await delay(400);const r=await rpc('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});await fs.writeFile(file,Buffer.from(r.data,'base64'));}





 const report={};
 for(const name of ['documentary_hebrew','documentary_parallel']){
  report[name]={};
  for(const width of [390,1280]){
   await navigate(name,width);
   await evaluate("document.querySelectorAll('.par').forEach(n=>n.style.contentVisibility='visible')");
   const state=await evaluate(`(()=>{
    const rubrics=[...document.querySelectorAll('.cm-block .rubric')].map(n=>({tag:n.tagName,lang:n.lang,dir:getComputedStyle(n).direction,display:getComputedStyle(n).display,text:n.textContent}));
    const p1=document.getElementById('urn:x-opensiddur:text:prayer:eizehu_meqoman/1').closest('p');
    const p2=document.getElementById('urn:x-opensiddur:text:prayer:middot/lead').closest('p');
    const p3=document.getElementById('urn:x-opensiddur:text:prayer:middot/yehi_ratzon').querySelector('p');
    const rows={};for(const key of ['vehu_eli','veim_ruchi']){const a=document.getElementById('urn:x-opensiddur:text:poem:adon_olam/'+key);rows[key]=a.closest('.par')?.textContent||null;}
    return {rubrics,paragraphs:[p1,p2,p3].map(n=>({exists:!!n,top:n?.getBoundingClientRect().top,bottom:n?.getBoundingClientRect().bottom})),rows};
   })()`);
   if(state.rubrics.some(r=>r.tag!=='P'||r.display!=='block'||(r.lang==='en'&&r.dir!=='ltr')))throw Error(JSON.stringify(state));
   if(state.paragraphs.some(p=>!p.exists)||state.paragraphs[1].top<state.paragraphs[0].bottom-1||state.paragraphs[2].top<state.paragraphs[1].bottom-1)throw Error(JSON.stringify(state));
   if(name==='documentary_parallel'&&(!state.rows.vehu_eli.includes('The rock of my portion')||!state.rows.veim_ruchi.includes('God is with me')))throw Error(JSON.stringify(state.rows));
   report[name][width]=state;
   for(const [label,selector] of [['rubric',".cm-block .rubric[lang='en']"],['baraita',"[id='urn:x-opensiddur:text:prayer:middot/lead']"],['adon',"[id='urn:x-opensiddur:text:poem:adon_olam/vehu_eli']"]]){
    await evaluate(`document.querySelector(${JSON.stringify(selector)}).scrollIntoView({block:'center',behavior:'instant'})`);
    await screenshot(teamRoot+'/morning-review/repaired-'+name+'-'+width+'-'+label+'.png');
   }
  }
 }
 await fs.writeFile(teamRoot+'/morning-review/layout_repairs.json',JSON.stringify(report,null,2)+'\n');
}finally{if(ws)ws.close();chrome.kill('SIGTERM');server.kill('SIGTERM');await delay(300);await fs.rm(cache,{recursive:true,force:true});}
