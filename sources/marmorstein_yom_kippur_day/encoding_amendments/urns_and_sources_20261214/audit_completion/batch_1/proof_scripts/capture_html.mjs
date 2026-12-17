import fs from 'node:fs/promises';
import {spawn} from 'node:child_process';
import {pathToFileURL} from 'node:url';
const [,,dir]=process.argv;
const profile=await fs.mkdtemp(dir+'/chrome-profile-');
const chrome=spawn('google-chrome',['--headless=new','--disable-gpu','--disable-dev-shm-usage','--no-first-run',`--user-data-dir=${profile}`,'--remote-debugging-port=0','about:blank'],{stdio:'ignore'});
let ws;const pending=new Map();let serial=0;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try {
 let port;for(let n=0;n<100;n++){try {port=(await fs.readFile(profile+'/DevToolsActivePort','utf8')).split('\n')[0];break;}catch{await sleep(100);}}
 if(!port)throw Error('Chrome did not start');
 const targets=await(await fetch(`http://127.0.0.1:${port}/json/list`)).json();ws=new WebSocket(targets.find(x=>x.type==='page').webSocketDebuggerUrl);await new Promise(r=>ws.addEventListener('open',r,{once:true}));
 ws.addEventListener('message',e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);pending.delete(m.id);m.error?p.reject(Error(JSON.stringify(m.error))):p.resolve(m.result);}});
 const call=(method,params={})=>new Promise((resolve,reject)=>{const id=++serial;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));});
 const evaluate=async expression=>(await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true})).result.value;
 await call('Page.enable');await call('Emulation.setDeviceMetricsOverride',{width:1280,height:1000,deviceScaleFactor:1,mobile:false});
 const records=[];
 for(const variant of ['documentary_hebrew','documentary_parallel']) {
  await call('Page.navigate',{url:pathToFileURL(dir+'/'+variant+'.html').href});await sleep(1200);await evaluate('document.fonts.ready.then(()=>true)');
  const height=await evaluate('document.documentElement.scrollHeight');
  for(let y=0,number=1;y<height;y+=850,number++) {
   const report=await evaluate(`(async()=>{window.scrollTo(0,${y});await new Promise(r=>setTimeout(r,300));return {scrollY,viewport:innerHeight,height:document.documentElement.scrollHeight,overflow:document.documentElement.scrollWidth>innerWidth,linkCount:document.querySelectorAll('a[href]').length};})()`);
   const image=await call('Page.captureScreenshot',{format:'png'});const name=variant+'_html_'+String(number).padStart(2,'0')+'.png';await fs.writeFile(dir+'/'+name,Buffer.from(image.data,'base64'));records.push({variant,name,...report});
  }
 }
 await fs.writeFile(dir+'/cdp_capture_report.json',JSON.stringify(records,null,2)+'\n');console.log(records);
} finally {ws?.close();chrome.kill('SIGTERM');await sleep(500);await fs.rm(profile,{recursive:true,force:true});}
