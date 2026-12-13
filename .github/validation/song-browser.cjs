// Run from the repository root with Playwright and Chromium. Only the provider is simulated.
const {chromium}=require('playwright');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium'});
 try{
 const page=await browser.newPage();
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 const html=require('fs').readFileSync('index.html','utf8')
 .replace('MainMenu80.mount();','window.testApp={UI,Storage,FidorlaProjects,Experience217};MainMenu80.mount();')
 .replace('async function ask(system,user,budget=700,opts={}){','async function ask(system,user,budget=700,opts={}){return window.model(JSON.parse(user),opts);');
 await page.route('**/*',route=>route.request().url()==='http://localhost:7123/'?route.fulfill({contentType:'text/html',body:html}):route.abort());
 await page.goto('http://localhost:7123/');
 await page.waitForFunction(()=>window.testApp,null,{timeout:4000});
 await page.waitForTimeout(500);
 const data=await page.evaluate(async()=>{
 const {UI,Storage,FidorlaProjects}=testApp,log=[];
 await Storage.put('memory',{id:'core210:experiences',value:[{text:'Grundsätzlich sollen meine Style-Prompts BPM, Tonart und Taktart enthalten.',scope:'projektübergreifend'}]});
 await Storage.put('memory',{id:'development74:ledger',value:{rules:[{text:'Vollständiger Prompt im Copycode'}],events:[]}});
 window.model=async(x,opts)=>{
 log.push({mode:x.mode,pref:x.creativeExperiences?.[0]?.text,rule:x.userRules?.[0],review:!!opts.songReview});
 if(opts.songReview)return JSON.stringify({identity:true,language:true,changes:x.mode==='revise',format:true});
 log.push([x.work?.title,x.work?.revision,x.currentUserMessage]);
 if(!x.work)throw Error('wrong path');
 const title=x.work.title;
 return [title,(x.work.revision?125:110)+' BPM, pop drums and vocals','[Verse]\nWe light the stage tonight\nWe keep the rhythm in our hands\n[Chorus]\n'+title+'\nThe room is shining bright'].map(x=>'\x60\x60\x60text\n'+x+'\n\x60\x60\x60').join('\n\n');
 };
 const approvals=[];
 const timer=setInterval(()=>{
  const ok=[...document.querySelectorAll('.chatFirstApproval button,dialog[open] button')].find(x=>!x.disabled&&/^(Ja|Bestätigen)$/.test(x.textContent));
  if(ok){approvals.push(ok.textContent);ok.click()}
 },50);
 for(const t of ['Prüfe meine gespeicherten kreativen Präferenzen.','Schreibe einen vollständig neuen Song mit dem Titel „Dancing Cucumber“, englischer Rock ’n’ Roll im Elvis-Stil.','Prüfe meine gespeicherten kreativen Präferenzen und überarbeite „Dancing Cucumber“. Liefere V2 mit mehr Schwung.','Gib mir den Song „Dancing Cucumber“ unverändert wieder.']){
 await Promise.race([UI.sendAlternative(t),new Promise((_,reject)=>setTimeout(()=>reject(Error('Timeout')),6000))]);
 log.push(document.getElementById('messages').lastElementChild?.textContent.slice(-500));
 }
 const active=(await Storage.get('memory','core210:work:'+FidorlaProjects.id()))?.value;
 clearInterval(timer);
 const project=FidorlaProjects.id();
 const tasks=(await Storage.get('memory','task-memory:v1')).value.tasks;
 const revision=tasks.find(x=>x.request.includes('Liefere V2'));
 await testApp.Experience217.capture('Untersuche die Gedächtnisorganisation. Mehr Songtexte sollen erfasst werden.',[{role:'assistant',project,text:log.at(-1)}],project);
 const stored=(await Storage.get('memory','core210:experiences')).value;
 return {log,approvals,stored:stored.length,trace:revision?.memoryRefs,refs:active?.versions[1]?.memoryRefs,count:active?.versions.length,title:active?.versions[0]?.parts[0]};
 });

 const assert=require('node:assert/strict');
 assert.deepEqual(errors,[]);
 assert.equal(data.stored,1);
 assert.equal(data.approvals.length,3);
 assert.deepEqual(data.trace,data.refs);
 assert.equal(data.count,2);assert.equal(data.title,'Dancing Cucumber');
 const calls=data.log.filter(x=>x.mode);
 assert.equal(calls.length,4);
 for(const x of calls){assert.match(x.pref,/Tonart/);assert.match(x.rule,/Copycode/);}
 assert.equal(data.refs.length,2);assert.deepEqual(calls.map(x=>x.mode),['create','create','revise','revise']);assert.match(data.log[0],/Lokale Prüfung/);assert.match(data.log.at(-1),/Originalabruf/);
 console.log('P27 Chromium: local inspection, draft, V2, task trace, replay and capture passed');
 }finally{await browser.close()}
})()
