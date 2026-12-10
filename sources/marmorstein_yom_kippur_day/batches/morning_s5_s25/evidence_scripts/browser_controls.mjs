import {spawn} from 'node:child_process';
import fs from 'node:fs/promises';
import {createHash} from 'node:crypto';
import os from 'node:os';
import path from 'node:path';
const teamRoot='/tmp/yk-day';
const stamp=process.env.EXPORT_STAMP||'exports';
const root=teamRoot+'/'+stamp;
const cache=await fs.mkdtemp(path.join(os.tmpdir(),'day2-html-review-'));
const server=spawn('/usr/bin/python3',['-m','http.server','57607','--bind','127.0.0.1','--directory',root],{stdio:'ignore'});
const chrome=spawn('/usr/bin/google-chrome',['--headless','--no-sandbox','--disable-gpu','--disable-dev-shm-usage','--remote-debugging-port=57608','--user-data-dir='+cache,'about:blank'],{stdio:'ignore'});
const delay=ms=>new Promise(r=>setTimeout(r,ms));let ws;
try {
 let target;
 for(let i=0;i<100;i++){try{target=await(await fetch('http://127.0.0.1:57608/json/new?about:blank',{method:'PUT'})).json();break;}catch{await delay(100);}}
 if(!target)throw Error('Chrome did not start');
 ws=new WebSocket(target.webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j;});
 let sequence=0;const pending=new Map(),errors=[],openedWindows=[];
 ws.onmessage=event=>{const value=JSON.parse(event.data);if(value.id){const item=pending.get(value.id);if(item){pending.delete(value.id);value.error?item.reject(Error(JSON.stringify(value.error))):item.resolve(value.result);}}else if(value.method==='Page.windowOpen'){openedWindows.push(value.params);}else if(value.method==='Runtime.exceptionThrown'){errors.push(value.params.exceptionDetails.text);}};
 function rpc(method,params={}){return new Promise((resolve,reject)=>{const id=++sequence;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));});}
 async function evaluate(expression){const r=await rpc('Runtime.evaluate',{expression,userGesture:true,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;}
 await rpc('Page.enable');await rpc('Runtime.enable');
 async function navigate(name,width=1280){await rpc('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:width<500});await rpc('Page.navigate',{url:'http://127.0.0.1:57607/'+name+'/book.html'});for(let i=0;i<100;i++){await delay(80);if(await evaluate("document.readyState==='complete'&&!!document.getElementById('os-book')"))break;}await delay(250);}
 async function screenshot(file,needle){if(needle)await evaluate(`(()=>{const n=[...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].find(n=>n.textContent.trim()===${JSON.stringify(needle)});if(n)window.scrollTo(0,n.getBoundingClientRect().top+window.scrollY-65);return !!n;})()`);await delay(400);const r=await rpc('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});await fs.writeFile(file,Buffer.from(r.data,'base64'));}




 const report={};
 for(const name of ['documentary_hebrew','documentary_parallel']){
  report[name]={};await navigate(name,390);
  const book=await evaluate("JSON.parse(document.getElementById('os-book').textContent)");
  for(const [label,value] of [['unknown',null],['shabbat',true],['weekday',false]]){
   await evaluate(`(()=>{const b=JSON.parse(document.getElementById('os-book').textContent);const k='opensiddur:'+b.id+':settings';const v=${JSON.stringify(value)};if(v===null)localStorage.removeItem(k);else localStorage.setItem(k,JSON.stringify({'opensiddur:holiday-aggregate':{'shabbat':v}}));})()`);
   await rpc('Page.reload');await delay(600);
   const state=await evaluate(`(()=>{function shown(n){for(let a=n;a;a=a.parentElement)if(getComputedStyle(a).display==='none')return false;return !!n;}const section=document.getElementById('urn:x-opensiddur:text:prayer:qorbanot/musaf/shabbat');const label=[...document.querySelectorAll('.cm-open')].find(n=>n.textContent.includes('פֿאָלגענדעז'));const mishnah=document.getElementById('urn:x-opensiddur:text:prayer:eizehu_meqoman/1');const row=mishnah.closest('.par');return {offering:shown(section),rubric:shown(label?.querySelector('.rubric')),mishnah:shown(mishnah),counterpartEmpty:!row||!row.querySelector('.col-parallel')||!row.querySelector('.col-parallel').textContent.trim()};})()`);
   if(state.offering!==(value!==false)||state.rubric!==(value===null)||!state.mishnah||!state.counterpartEmpty)throw Error(JSON.stringify({name,label,state}));
   report[name][label]=state;
  }
  report[name].gender={};
  for(const gender of ['male','female']){
   await evaluate(`(()=>{const b=JSON.parse(document.getElementById('os-book').textContent);localStorage.setItem('opensiddur:'+b.id+':settings',JSON.stringify({'opensiddur:holiday-aggregate':{'shabbat':false},'opensiddur:person':{'gender':${JSON.stringify(gender)}}}));})()`);
   await rpc('Page.reload');await delay(500);
   const state=await evaluate(`(()=>{function shown(n){for(let a=n;a;a=a.parentElement)if(getComputedStyle(a).display==='none')return false;return !!n;}return {male:shown(document.getElementById('urn:x-opensiddur:text:prayer:birkhot_hashachar/shelo_asani_ishah')),female:shown(document.getElementById('urn:x-opensiddur:text:prayer:birkhot_hashachar/sheasani_kirtzono'))};})()`);
   if(state.male!==(gender==='male')||state.female!==(gender==='female'))throw Error(JSON.stringify({gender,state}));report[name].gender[gender]=state;
  }
  await evaluate(`(()=>{const b=JSON.parse(document.getElementById('os-book').textContent);localStorage.setItem('opensiddur:'+b.id+':settings',JSON.stringify({'opensiddur:holiday-aggregate':{'shabbat':false}}));})()`);await rpc('Page.reload');await delay(500);
  await evaluate("document.getElementById('os-open-contents').click()");await delay(300);
  await screenshot(teamRoot+'/morning-review/'+name+'-contents.png');
  report[name].contents=await evaluate(`(()=>{const d=document.getElementById('os-contents');const links=[...d.querySelectorAll('a[href]')];return links.map(a=>({text:a.textContent,href:a.getAttribute('href'),exists:!!document.getElementById(decodeURIComponent(a.hash.slice(1)))}));})()`);
  if(!report[name].contents.length||report[name].contents.some(a=>!a.exists))throw Error('Invalid Contents links');
  await evaluate("[...document.getElementById('os-contents').querySelectorAll('a[href]')].at(-1).click()");await delay(350);
  await screenshot(teamRoot+'/morning-review/'+name+'-contents-destination.png');
  const note=await evaluate(`(()=>{const b=document.querySelector('button[popovertarget="note-6"]');b.scrollIntoView({behavior:'instant',block:'center'});b.click();const n=document.getElementById('note-6');return {open:n.matches(':popover-open'),text:n.textContent};})()`);
  if(!note.open||!note.text.includes('תפלת רבי נחוניא בן הקנה.'))throw Error(JSON.stringify(note));
  await screenshot(teamRoot+'/morning-review/'+name+'-attribution-note.png');await evaluate("document.getElementById('note-6').hidePopover()");
  report[name].note=note;
  report[name].references=await evaluate(`(()=>{return [...document.querySelectorAll('.rubric a[href^="#"]')].map(a=>({href:a.getAttribute('href'),text:a.textContent,exists:!!document.getElementById(decodeURIComponent(a.hash.slice(1)))}));})()`);
  if(report[name].references.some(a=>!a.exists))throw Error('Missing navigation target');
 }
 await fs.writeFile(teamRoot+'/morning-review/browser_controls.json',JSON.stringify(report,null,2)+'\n');
}finally{if(ws)ws.close();chrome.kill('SIGTERM');server.kill('SIGTERM');await delay(300);await fs.rm(cache,{recursive:true,force:true});}
