'use strict';
// node --test .github/validation/song-continuity.cjs
const test=require('node:test'),assert=require('node:assert/strict');
const html=require('node:fs').readFileSync('index.html','utf8');
function section(start,end){
 const a=html.indexOf(start),b=html.indexOf(end,a);
 assert.ok(a>=0&&b>a,start);
 return html.slice(a,b);
}
const moduleSource=name=>section('const '+name+'=(()=>{','\n})();')+'\n})();\n';
const code=['ActionFirst238','Works221','Core210','SongRecall279','Experience217','FidorlaTaskMemory304','CognitiveEngine','WorkContinuity293','ExperienceTransfer296','Identity','Appearance','Education270','Recall268'].map(moduleSource).join('\n')+
 section('const Growth77=','const Goal78=')+
 section('const Creative64=','const Language66=')+
 section('function promptRevision266','const Profile227=')+
 section('function creativeText264','function creativeModel264')+
 section('async function askWithTaskMemory','return {ask:askWithTaskMemory')+
 section('function turnController()', 'function bindTrace()')+
 section('function diagnosisIntent382(', 'async function diagnosis382(')+'const Forge={diagnosisIntent382};'+
 section('async function send(t,confirmed=false)','async function send210(')+
 'let busy=false,sending210=false,chatCapture274,attachment,mediaFile,refinement=null;const FidorlaAdaptiveFallback={has:()=>false};'+
 section('async function offerRefinement','function clearMedia')+
 '\nconst Router={ask:askWithTaskMemory,creativeText264};return {send,Core210,SongRecall279,Experience217,offerRefinement};';
const queen='Queen of the Set',cold='Cold Silver Tinsel';
const parts=(title,bpm=110)=>[title,bpm+' BPM, pop, drums and vocals',
 '[Verse]\nWe light the stage tonight\nWe keep the rhythm in our hands\n[Chorus]\n'+title+'\nThe room is shining bright'];
const blocks=xs=>xs.map(x=>'\x60\x60\x60text\n'+x+'\n\x60\x60\x60').join('\n\n');
const turn=title=>({role:'assistant',text:blocks(parts(title)),project:'p'});
const chat=[turn(cold),turn(queen)];
const pass={identity:true,changes:true,language:true,format:true};
function fixture(){
 const db=new Map(),calls=[],consents=[];
 const Storage={get:async(_,id)=>structuredClone(db.get(id)),put:async(_,row)=>db.set(row.id,structuredClone(row)),
  all:async()=>structuredClone([...db.values()]),remove:async(_,id)=>db.delete(id)};
 for(const [id,title] of [['core210:work:p',cold],['core210:work-archive:p:q',queen]]){
  db.set(id,{id,value:{workId:title,selected:title,versions:[{id:title,parts:parts(title),time:1}],requirements:'Pop'}});
 }
 const answers=[];
 const env={Storage,Modal:{confirm:async()=>consents.shift()??true},memory:{turns:structuredClone(chat)},$:()=>({checked:false}),
  add:(role,text)=>{if(role==='assistant')answers.push(text)},Voice:{pause(){},done(){}},
  assertProjectActive265(){},status(){},Dialogue71:{record(){},isError:()=>false},persist:async()=>{},
  TextMeasure309:{currentStyleQuestion:()=>false},SelfRepair281:{capture:async()=>{}},
  Vault:{redact:String},FidorlaProjects:{id:()=>'p'},notice(){},isNonSensitiveWorkText:()=>true,
  Development74:{read:async()=>({})},Memory233:{development:()=>({userRules:[]})},sha256Text:async t=>require('node:crypto').createHash('sha256').update(t).digest('hex'),
  ask:async(_,user,budget,opts)=>{
   const packet=JSON.parse(user);
   if(opts.songPlanning){
    f.planning.push(packet);
    return JSON.stringify(f.planner(packet));
   }
   if(opts.songReview)return JSON.stringify(f.review(packet));
   calls.push(packet);
   return f.model(packet,opts);
  }};
 const api=new Function(...Object.keys(env),code)(...Object.values(env));
 const f={...api,planning:[],planner:x=>({goals:x.criteria.map((key,i)=>({
  key,field:'lyrics',preserve:i>0,before:i?'[Chorus]':'The room is shining bright',
  problem:i?'Chorus remains useful':'Generic ending',action:i?'Preserve the chorus marker for '+key:'End on the dancing pickle and a punchline'
 }))}),chat:env.memory.turns,consents,answers,db,calls,review:()=>pass,model:x=>blocks(parts(x.work.title,125)),
  active:()=>db.get('core210:work:p').value,
  plan:(t,h=chat)=>api.Core210.songPlan(t,h,'p'),
  run:async plan=>{
   const signal=new AbortController().signal;
   const brief=await api.offerRefinement('',signal,null,[],'',plan);
   return api.Core210.renderSong(plan,brief,signal);
  }};
 return f;
}
test('Recent conversation beats stale selected song and generic shared words',async()=>{
 const f=fixture(),plan=await f.plan('Überarbeite den Refrain mit mehr silbernem Licht');
 assert.equal(plan.work.title,queen);
 assert.equal(plan.work.revision,1);
 assert.equal(plan.work.workId,queen);
 assert.equal(plan.work.parts[2],parts(queen)[2]);
});
test('Targeted revision advances only the chosen work and filters experiences',async()=>{
 const f=fixture();
 f.db.set('core210:experiences',{id:'core210:experiences',value:[queen,cold].map(title=>({title,scope:'projektbezogen',projectId:'p',text:title+' mehr BPM'}))});
 await f.run(await f.plan('Ändere den Song auf 125 BPM'));
 assert.equal(f.active().workId,queen);
 assert.equal(f.active().versions.length,2);
 assert.equal(f.calls[0].creativeExperiences.length,1);
 assert.ok(!JSON.stringify(f.calls[0]).includes(cold));
 assert.equal((await f.plan('Mach den Refrain stärker',[...chat,{role:'assistant',text:blocks(parts(queen,125))}])).work.revision,2);
});
test('Read-only recall of an older song does not replace active work',async()=>{
 const f=fixture(),t='Zeige mir den Songtext von „Cold Silver Tinsel“';
 const request=f.SongRecall279.spec(t);
 assert.ok(request);
 const read=f.SongRecall279.pick({turns:chat},[...f.db.values()],'p',request);
 assert.equal(read.parts[0],cold);
 assert.equal(await f.plan(t),null);
 assert.equal((await f.plan('Mach den Refrain stärker',[...chat,{...turn(cold),kind:'song-recall279'}])).work.title,queen);
});
test('Wrong title on the first model is rejected before saving the fallback',async()=>{
 const f=fixture();
 f.model=()=>blocks(parts(f.calls.length===1?cold:queen,125));
 const answer=await f.run(await f.plan('Überarbeite den Refrain'));
 assert.equal(answer,blocks(parts(queen,125)));
 assert.equal(f.calls.length,2);
 assert.deepEqual(f.calls[0].work,f.calls[1].work);
 assert.equal(f.active().versions.length,2);
});
test('Interrupted edit resumes with the same task and incomplete stream',async()=>{
 const f=fixture();
 f.model=(_,opts)=>{opts.chunk('unfinished');throw Error('Antwortlimit')};
 await assert.rejects(f.run(await f.plan('Mach den Refrain stärker')),/Antwortlimit/);
 const retry=await f.plan('Weiter',[]);
 assert.equal(retry.work.title,queen);
 assert.deepEqual(retry.changes,['Mach den Refrain stärker']);
 f.model=x=>blocks(parts(x.work.title,125));
 await f.run(retry);
 assert.equal(f.calls[1].taskMemory304.active.partialOutput,'unfinished');
 assert.equal(f.calls[1].taskMemory304.active.id,f.calls[0].taskMemory304.active.id);
 assert.ok(!f.active().pendingSong);
});
test('Correction explicitly redirects the preceding request',async()=>{
 const f=fixture();
 const plan=await f.plan('Nein, ich meinte „Queen of the Set“, nicht „Cold Silver Tinsel“!',
  [turn(queen),{role:'user',text:'Mehr Bass im Refrain'},turn(cold)]);
 assert.equal(plan.work.title,queen);
 assert.equal(plan.changes[0],'Mehr Bass im Refrain');
 await f.run(plan);
 assert.equal(f.active().workId,queen);
});
test('Ordinary revisions run before technical routing with no host available',async()=>{
 const f=fixture();
 await f.send('Überarbeite den Song');
 assert.deepEqual(f.answers,[blocks(parts(queen,125))]);
 assert.equal(await f.plan('Entwickle ein Werkzeug für den Songtext'),null);
});
test('Limits include directions and failed language review cannot advance the revision',async()=>{
 const f=fixture(),plan=await f.plan('Überarbeite den Song auf Englisch'),brief=f.Core210.refineSong(plan);
 const xs=parts(queen,125);
 xs[1]=xs[1].padEnd(1000,'x');xs[2]=xs[2].padEnd(5000,'y');
 assert.equal(f.Core210.songIssue(xs,plan,brief),'');
 for(const i of [1,2])assert.match(f.Core210.songIssue(xs.map((x,j)=>i===j?x+'z':x),plan,brief),/Zeichenlimit/);
 f.review=()=>({...pass,language:false,reason:'Sprache'});
 await assert.rejects(f.run(plan),/Sprache/);
 assert.equal(f.active().versions.length,1);
});

test('Styles-only edits preserve the lyrics and become the active revision',async()=>{
 const f=fixture(),plan=await f.plan('Überarbeite nur den Style-Prompt auf 125 BPM');
 const output=await f.run(plan);
 assert.equal(output,blocks([parts(queen,125)[1]]));
 const next=await f.plan('Ändere den Song',[...chat,{role:'assistant',kind:'song-revision353',text:output}]);
 assert.equal(next.work.revision,2);
 assert.equal(next.work.parts[1],parts(queen,125)[1]);
});
test('Limits, language, tempo and title are checked even when the reviewer accepts',async()=>{
 const f=fixture();
 for(const request of ['Überarbeite den Song auf Deutsch','Mach den Song mit 130 BPM','Überarbeite den Style-Prompt auf maximal 12 Zeichen']){
  const plan=await f.plan(request),brief=f.Core210.refineSong(plan);
  assert.ok(f.Core210.songIssue(parts(queen,125),plan,brief),request);
 }
});
test('Two actual new requests have distinct IDs, repeated instructions do not cross works',async()=>{
 const f=fixture();
 f.db.clear();
 const ids=new Set();
 for(const title of [cold,queen]){
  const plan=await f.plan('Schreibe einen neuen Song mit dem Titel „'+title+'“',[]);
  ids.add(plan.work.workId);
  await f.run(plan);
  assert.equal(f.active().workId,plan.work.workId);
  assert.equal(f.active().versions.length,1);
 }
 assert.equal(ids.size,2);
 assert.deepEqual(f.calls[1].taskMemory304.related,[]);
});
test('Rejection of an unrelated request and ambiguous corrections',async()=>{
 const f=fixture();
 assert.equal(await f.plan('Mach ein Rezept für Apfelkuchen'),null);
 assert.equal(await f.plan('Weiter',[...chat,{role:'assistant',text:'Ein Backrezept'}]),null);
 assert.ok((await f.plan('Nein, falscher Song!')).error);
});
const cucumber='Dancing Cucumber';
const order='Schreibe einen vollständig neuen Song mit dem Titel „Dancing Cucumber“, englischer Rock ’n’ Roll im Elvis-Stil.';
test('A matching first draft needs no correction and no prior work',async()=>{
 const f=fixture();f.db.clear();
 f.review=()=>({...pass,changes:false,reason:'Keine offenen Korrekturen.'});
 assert.equal(await f.run(await f.plan(order,[])),blocks(parts(cucumber,125)));
 assert.equal(f.calls.length,1);
 assert.equal(f.active().requirements,order);
 assert.equal(f.active().versions.length,1);
 assert.deepEqual(f.active().corrections,[]);
});
test('The actual chat dispatch creates a distinct work and checks stored defaults',async()=>{
 const f=fixture();
 const pref='Grundsätzlich sollen meine Style-Prompts BPM, Tonart und Taktart enthalten.';
 f.db.set('core210:experiences',{id:'core210:experiences',value:[
  {text:pref,scope:'projektübergreifend'},
  {text:'Dieser Song braucht 80 BPM',title:cold,scope:'projektbezogen',projectId:'p'},
  {text:'Grundsätzlich mehr Bass in meinen Songs',scope:'projektbezogen',projectId:'other'}
 ]});
 f.review=x=>{
  assert.equal(x.mode,'create');
  assert.equal(x.currentUserMessage,order);
  assert.deepEqual(x.creativeExperiences.map(v=>v.text),[pref]);
  return {identity:true,language:true,format:true};
 };
 await f.send(order);
 assert.deepEqual(f.answers,[blocks(parts(cucumber,125))]);
 const x=f.calls[0];
 assert.equal(x.work.revision,0);
 assert.ok(!x.work.parts);
 assert.deepEqual(x.changes,[]);
 assert.deepEqual(x.creativeExperiences.map(v=>v.text),[pref]);
 assert.ok(!JSON.stringify(x).includes(cold));
 assert.equal(f.active().versions[0].revision,1);
 assert.ok([...f.db.values()].some(r=>r.value.workId===cold));
});
test('Song modes distinguish creation, revision, review, formatting and replay',async()=>{
 const f=fixture();
 for(const [request,mode] of [
  ['Neuer Song: „Dancing Cucumber“','create'],
  ['Mach mir einen englischen Rock ’n’ Roll Song namens „Dancing Cucumber“','create'],
  ['Entwickle ein neues Lied mit dem Titel „Dancing Cucumber“','create'],
  ['Schreibe den bestehenden Song um','revise'],
  ['Überarbeite den Song','revise'],
  ['Prüfe den Songtext fachlich auf Reimqualität und Grammatik.','analysis'],
  ['Analysiere den Song ohne Änderungen.','analysis'],
  ['Korrigiere ausschließlich die Zeilenumbrüche im Songtext.','format'],
  ['Gib mir den Song „Cold Silver Tinsel“ unverändert wieder.','replay']
 ])assert.equal(f.Core210.songIntent(request),mode,request);
 assert.equal(await f.plan('Analysiere den Song ohne Änderungen.'),null);
 assert.equal(f.calls.length,0);
});
test('A matching identity cannot replace a required revision',async()=>{
 const f=fixture();
 f.review=()=>({...pass,changes:false,reason:'Keine Korrektur umgesetzt'});
 const plan=await f.plan('Überarbeite den Song auf 125 BPM');
 await assert.rejects(f.run(plan),/Keine Korrektur umgesetzt/);
 assert.equal(f.active().workId,cold);
 assert.equal(f.active().versions.length,1);
});
test('New title and language checks remain mandatory',async()=>{
 const f=fixture();
 f.model=()=>blocks(parts(cold));
 await assert.rejects(f.run(await f.plan(order)),/Falscher Titel/);
 assert.equal(f.active().workId,cold);
 f.model=()=>blocks(parts(cucumber));
 f.review=()=>({...pass,language:false,reason:'Falsche Sprache'});
 await assert.rejects(f.run(await f.plan(order)),/Falsche Sprache/);
 assert.equal(f.active().workId,cold);
});
test('A first draft can resume without being converted into a revision',async()=>{
 const f=fixture(),plan=await f.plan(order);
 f.model=()=>{throw Error('offline')};
 await assert.rejects(f.run(plan),/offline/);
 const retry=await f.plan('Weiter',[]);
 assert.equal(retry.mode,'create');
 assert.equal(retry.work.workId,plan.work.workId);
 assert.deepEqual(retry.changes,[]);
 f.model=x=>blocks(parts(x.work.title));
 f.review=()=>({...pass,changes:false});
 await f.run(retry);
 assert.equal(f.active().requirements,order);
 assert.equal(f.active().versions.length,1);
});
test('A technical correction replaces literal newlines only and preserves the original',async()=>{
 const f=fixture(),original=f.active().versions[0].parts;
 original[2]+='\\nLast line';
 const plan=await f.plan('Ersetze im Songtext nur die sichtbaren \\n durch echte Zeilenumbrüche.',[]);
 const answer=await f.run(plan);
 assert.equal(f.calls.length,0);
 assert.equal(f.active().workId,cold);
 assert.equal(f.active().versions.length,2);
 assert.deepEqual(f.active().versions[0].parts,original);
 assert.equal(answer,blocks([original[0],original[1],original[2].replace('\\n','\n')]));
});
const mixed='Prüfe meine gespeicherten kreativen Präferenzen. Überarbeite „Dancing Cucumber“ und liefere V2 mit mehr Schwung.';
test('P27 combines local read with a real V2, deduplicates by priority and records only supplied entries',async()=>{
 const f=fixture();
 await f.send(order);
 const v=f.active(),pref='Grundsätzlich sollen meine Songs 120 BPM haben.';
 const rows=[
  {id:'dup',text:pref,scope:'projektübergreifend'},
  {id:'expired',text:'Grundsätzlich Songs in Moll',scope:'projektübergreifend',expiresAt:1},
  {id:'old',text:'Grundsätzlich Songs mit Chor',scope:'projektübergreifend',time:1},
  {id:'new',text:'Grundsätzlich Songs mit Chor!',scope:'projektübergreifend',time:2},
  {id:'task',text:'Untersuche die Gedächtnisorganisation für meine Songs. Mehr BPM!',scope:'projektübergreifend'},
  {id:'work',workId:v.workId,text:'Der Refrain gefällt mir',scope:'projektbezogen',projectId:'p'}
 ];
 f.db.set('core210:experiences',{id:'core210:experiences',value:rows});
 f.db.set('development74:ledger',{id:'development74:ledger',value:{rules:[{id:'a',text:pref},{text:'Songs in Dur',source:'Modell'},{text:'Songs mit Bass',projectId:'q'}]}});
 f.db.set('knowledge:v1',{id:'knowledge:v1',value:{entries:[{id:'k',category:'Persönliche Vorlieben',text:'Song mit Klavier'}]}});
 f.model=x=>blocks(parts(x.work.title,135));
 await f.send(mixed);
 assert.equal(f.calls.length,2,JSON.stringify(f.answers));
 const x=f.calls.at(-1);
 assert.equal(x.mode,'revise');
 assert.equal(x.work.workId,v.workId);
 assert.deepEqual(x.userRules,[pref]);
 assert.deepEqual(x.creativeExperiences.map(x=>x.text),['Der Refrain gefällt mir','Grundsätzlich Songs mit Chor!','Song mit Klavier','Songs in Dur']);
 assert.equal(x.creativeExperiences.at(-1).origin,'Modell');
 assert.equal(f.active().versions.length,2);
 const refs=f.active().versions[1].memoryRefs;
 assert.equal(refs.length,5);
 assert.ok(refs.some(m=>m.ref==='core210:experiences/new'));
 assert.deepEqual(f.db.get('core210:experiences').value,rows);
});
test('P27 memory organization, instructions and local formatting are not feedback',async()=>{
 const f=fixture();
 for(const t of ['Untersuche und verbessere die Organisation deines Gedächtnisses. Mehr kreative Rückmeldungen sollen erkannt werden.','Das Gedächtnis soll mehr Songs speichern. Prüfe die Gedächtnisorganisation.','Überarbeite den Song mit mehr Bass und weniger Gesang.',mixed,'Ersetze im Song die falschen Zeilenumbrüche.']){
  assert.equal(await f.Experience217.capture(t,chat,'p'),null,t);
 }
 assert.ok(await f.Experience217.capture('Der Refrain ist zu lang und die Stimme zu laut.',chat,'p'));
 assert.equal(f.db.get('core210:experiences').value.length,1);
});
test('P27 explicit read before creation and V2 without song keyword',async()=>{
 const f=fixture();
 await f.send('Lies meine gespeicherten Präferenzen. '+order);
 assert.equal(f.calls[0]?.mode,'create',JSON.stringify(f.answers));
 f.model=x=>blocks(parts(x.work.title,140));
 await f.send('Lies meine gespeicherten Präferenzen und erstelle V2 von „Dancing Cucumber“.');
 assert.equal(f.calls[1]?.mode,'revise',JSON.stringify(f.answers));
 assert.equal(f.active().versions.length,2);
});
test('P27 local-only and declined handoff never invoke a provider or pin a revision',async()=>{
 for(const t of [mixed+' Nur lokal.',mixed]){
  const f=fixture();
  f.consents.push(true,false);
  await f.send(t.replace('Dancing Cucumber',queen));
  assert.equal(f.calls.length,0);
  assert.ok(!f.active().pendingSong);
 }
});
test('P27 combined format request stays local',async()=>{
 const f=fixture();
 f.active().versions[0].parts[2]+='\\nLast line';
 f.chat.length=0;
 await f.send('Prüfe meine gespeicherten Präferenzen und ersetze bei „Cold Silver Tinsel“ nur sichtbare \\n durch Zeilenumbrüche.');
 assert.equal(f.calls.length,0);
 assert.equal(f.active().versions.length,2,JSON.stringify(f.answers));
 assert.deepEqual(f.active().versions[1].memoryRefs,[]);
});
test('P27 count separate revisions, keep retry attempts and old tasks out of creative learning',async()=>{
 const f=fixture();
 await f.send(order);
 f.model=x=>blocks(parts(x.work.title,135));
 await f.send('Prüfe meine gespeicherten Präferenzen in IndexedDB. Verbessere den Song „Dancing Cucumber“ mit mehr Bass.');
 f.model=x=>blocks(parts(x.work.title,150));
 await f.send('Überarbeite den Song „Dancing Cucumber“ mit weniger Bass.');
 const report=await f.Core210.workReport();
 assert.match(report,/Wiederkehrende Aufgabe · 2 Überarbeitungen/);
 assert.equal(f.db.has('core210:experiences'),false);
});
test('P27 inspection with a song mention cannot trigger a new work or revision',()=>{
 const f=fixture();
 for(const q of ['Welche Präferenzen sind für meine überarbeiteten Songs gespeichert?','Prüfe nur meine gespeicherten Präferenzen zu „Dancing Cucumber“. Keine neue Version.']){
  assert.equal(f.Experience217.songAction(q),'');
  assert.equal(f.Experience217.preferenceIntent(q),true);
 }
});
test('P27 continuation returns all three revised blocks for a multi-step brief',async()=>{
 const f=fixture();
 await f.send(order);
 const t='Prüfe zunächst meine gespeicherten kreativen Nutzerpräferenzen.\nFür „Dancing Cucumber“ wünsche ich mir unter Berücksichtigung der Vorgaben eine zweite Fassung (V2) mit mehr Schwung.\nAusgabe in drei separaten Copycodes.';
 f.model=x=>blocks(parts(x.work.title,145));
 await f.send(t);
 assert.equal(f.answers.at(-1),blocks(parts(cucumber,145)));
 assert.equal(f.active().versions.length,2);
 assert.equal(f.calls.at(-1).currentUserMessage,t);
 assert.equal(f.Experience217.preferenceIntent(t),false);
});
test('Original Dancing Cucumber V2 must deliver revised lyrics and stored musical preferences',async()=>{
 const t=require('node:fs').readFileSync(__dirname+'/dancing-cucumber-v2.txt','utf8').trim();
 const f=fixture();
 await f.send(order);
 const v1=f.active(),pref='Grundsätzlich sollen meine Style-Prompts BPM, Tonart und Taktart enthalten.';
 f.db.set('core210:experiences',{id:'core210:experiences',value:[{id:'p27',text:pref,scope:'projektübergreifend'}]});
 const revised=[cucumber,'145 BPM, E major, 4/4, rock and roll with slap bass','[Verse]\nThe pickle jumped the counter with a rhythm in his shoes\nHe took the diner floor and shook the mustard loose\n[Chorus]\nDancing Cucumber, spin me round tonight\nWe got the whole jar jumping in the jukebox light'];
 f.model=x=>x.creativeExperiences.some(y=>y.text===pref)&&x.goals?.[0].before==='The room is shining bright'?blocks(revised):'missing preference or plan';
 f.review=x=>({...pass,evidence:x.goals.map(({key},i)=>({key,improved:!i,after:i?'[Chorus]':'We got the whole jar jumping in the jukebox light',benefit:i?'Preserves the chorus':'The jar punchline completes the pickle image'})),applications:[{ref:'core210:experiences/p27',after:'145 BPM, E major, 4/4',effect:'Tempo, key and meter specified'}]});
 await f.send(t);
 assert.equal(f.answers.at(-1),blocks(revised));
 assert.equal(f.active().workId,v1.workId);
 assert.equal(f.active().versions.length,2);
 assert.deepEqual(f.active().versions[1].parts,revised);
 assert.deepEqual(f.planning[0].work.parts,v1.versions[0].parts);
 assert.equal(f.planning[0].creativeExperiences[0].text,pref);
 assert.equal(f.active().versions[1].qualityReview.baseVersionId,v1.versions[0].id);
 assert.equal(f.active().versions[1].qualityReview.goals[0].before,'The room is shining bright');
 assert.equal(f.calls.at(-1).currentUserMessage,t);
 assert.equal(f.calls.at(-1).mode,'revise');
});
test('Mixed records retain source, priority and song scope without rewriting storage',async()=>{
 const f=fixture();
 await f.send(order);
 const row={id:'mixed',scope:'projektübergreifend',origin:'Nutzer',text:'Verbindlich sind drei Copycodes für Songs. Ich bevorzuge Songs mit Bass. Für „Dancing Cucumber“ im Refrain klatschen. Für „Cold Silver Tinsel“ nur Chor.'};
 const id='core210:experiences';
 f.db.set(id,{id,value:[structuredClone(row)]});
 f.model=x=>blocks(parts(x.work.title,137));
 await f.send(mixed);
 const packet=f.calls.at(-1);
 assert.deepEqual(packet.userRules,['Verbindlich sind drei Copycodes für Songs.']);
 assert.deepEqual(packet.creativeExperiences.map(x=>x.type),['Werkentscheidung','Präferenz']);
 assert.deepEqual(f.active().versions.at(-1).memoryRefs.map(x=>x.ref),['mixed#1','mixed#3','mixed#2'].map(k=>id+'/'+k));
 assert.deepEqual(f.db.get(id).value,[row]);
});
const originalV2=require('node:fs').readFileSync(__dirname+'/dancing-cucumber-v2.txt','utf8').trim();
test('Repeated unchanged provider replies cannot advance the original V2 task',async()=>{
 const f=fixture();
 await f.send(order);
 const before=structuredClone(f.active().versions);
 f.model=x=>blocks(x.work.parts);
 await f.send(originalV2);
 assert.equal(f.calls.length,3);
 assert.deepEqual(f.active().versions,before);
 assert.match(f.answers.at(-1),/Modellantwort.*unverändert/);
});
test('A plan quoting another song cannot reach generation',async()=>{
 const f=fixture();await f.send(order);
 f.planner=()=>({goals:[{field:'lyrics',before:cold,problem:'Wrong song',action:'Rewrite'}]});
 await f.send(originalV2);
 assert.equal(f.calls.length,1);
 assert.match(f.answers.at(-1),/Änderungsplan/);
 assert.equal(f.active().versions.length,1);
});
test('Cosmetics, irrelevant changes and invented evidence fail the quality gate',async()=>{
 for(const mutation of ['cosmetic','tempo','unproven']){
  const f=fixture();await f.send(order);
  let reviews=0;
  f.model=x=>{
   const parts=x.work.parts.slice();
   if(mutation==='tempo')parts[1]='135 BPM, pop drums and vocals';
   else parts[2]+=mutation==='cosmetic'?'!!!':'\nWe dance around tonight';
   return blocks(parts);
  };
  f.review=()=>{reviews++;return {...pass,evidence:[{improved:true,after:'Invented evidence',benefit:'Good'}]}};
  await f.send(originalV2);
  assert.equal(f.active().versions.length,1);
  assert.equal(reviews,mutation==='unproven'?2:0);
  assert.match(f.answers.at(-1),/Fassung nicht freigegeben/);
 }
});
test('Single edits, format and replay do not trigger quality planning',async()=>{
 const f=fixture();
 await f.send('Ändere im Song „Queen of the Set“ nur das Tempo auf 125 BPM.');
 assert.equal(f.calls.at(-1).brief.autonomous,false);
 assert.equal(f.planning.length,0);
 assert.equal(f.Core210.songIntent('Gib mir den Song „Queen of the Set“ unverändert wieder.'),'replay');
 assert.equal(f.Core210.songIntent('Ersetze nur sichtbare \\n im Songtext durch Zeilenumbrüche.'),'format');
});
test('A pending older version cannot replace the selected source for autonomous revision',async()=>{
 const f=fixture();await f.send(order);
 const v=f.active(),first=v.versions[0];
 const next={...first,id:'updated-source',time:first.time+100,parts:parts(cucumber,151)};
 v.versions.push(next);v.selected=next.id;
 v.pendingSong={work:{workId:v.workId,versionId:first.id,title:cucumber,parts:first.parts,revision:1},changes:['stale']};
 const plan=await f.plan(originalV2,[]);
 assert.equal(plan.work.versionId,next.id);
 assert.deepEqual(plan.work.parts,next.parts);
 assert.deepEqual(plan.changes,[originalV2]);
});
test('Lector rejection is distinguished from a locally unchanged reply',async()=>{
 const f=fixture();await f.send(order);
 f.model=x=>blocks(x.work.parts.map((v,i)=>i===2?v.replace('The room is shining bright','The jar is jumping in the light'):v));
 f.review=()=>({...pass,changes:false,reason:'Keine Änderung'});
 await f.send(originalV2);
 assert.match(f.answers.at(-1),/Lektorat: Keine Änderung/);
 assert.equal(f.active().versions.length,1);
});
test('P28: two changed lines cannot satisfy an outstanding style dependency',async()=>{
 const f=fixture();await f.send(order);
 const base=f.active().versions[0],planner=f.planner;
 f.planner=x=>{
  const result=planner(x);
  result.goals[0]={key:x.criteria[0],field:'style',before:'125 BPM',problem:'Tempo lacks swing',action:'Define swing and tonality',preserve:false};
  return result;
 };
 f.model=x=>blocks([x.work.title,x.work.parts[1],x.work.parts[2].replace('We light the stage tonight','A pickle spins tonight').replace('The room is shining bright','The jar catches the light')]);
 await f.send(originalV2);
 assert.match(f.answers.at(-1),/Änderungen fehlen in style/);
 assert.equal(f.active().versions.length,1);
 assert.deepEqual(f.active().versions[0],base);
});
test('P28: a first draft citing a tempo alone cannot claim to include key and meter',async()=>{
 const f=fixture();await f.send(order);
 const id='core210:experiences';
 f.db.set(id,{id,value:[{id:'tempo',text:'Grundsätzlich sollen meine Style-Prompts BPM, Tonart und Taktart enthalten.',scope:'projektübergreifend'}]});
 f.model=x=>blocks([cucumber,x.issue?'145 BPM, E major, 4/4, swing drums and vocals':'145 BPM, swing drums and vocals',x.work.parts[2].replace('The room is shining bright','The jar jumps in the light')]);
 f.review=x=>({...pass,evidence:x.goals.map(g=>({key:g.key,improved:!g.preserve,after:g.preserve?g.before:'The jar jumps in the light',benefit:'Character-specific punchline'})),
  applications:[{ref:id+'/tempo',after:'145 BPM',effect:'Tempo, key and meter'}]});
 await f.send(originalV2);
 assert.equal(f.calls.length,3);
 assert.match(f.calls[2].issue,/Taktart.*Tonart/);
 assert.match(f.calls[2].draft,/The jar jumps/);
 assert.equal(f.active().versions.length,2);
 assert.equal(f.active().versions[1].qualityReview.applications[0].ref,id+'/tempo');
});
test('P28: a single ungrounded dimension cannot stand in for the full optimization plan',async()=>{
 const f=fixture();await f.send(order);
 const original=f.planner;
 f.planner=x=>({goals:original(x).goals.slice(0,1)});
 await f.send(originalV2);
 assert.match(f.answers.at(-1),/Änderungsplan/);
 assert.equal(f.calls.length,1);
});
const fence360=(s,k='text')=>'\x60\x60\x60'+k+'\n'+s+'\n\x60\x60\x60';
const V2=parts(queen,135);
const [title360,style360,lyrics360]=V2;
for(const [kind,reply] of [
 ['language tags',V2.map((v,i)=>fence360(v,['title','style','lyrics'][i])).join('\n')],
 ['JSON envelope',JSON.stringify({result:{title:title360,style_prompt:style360,lyrics:lyrics360},review:'internal'})],
 ['single labelled block',fence360('Titel: '+title360+'\nStyle-Prompt: '+style360+'\nSongtext:\n'+lyrics360)],
 ['headings','## Title\n'+title360+'\n## Style\n'+style360+'\n## Lyrics\n'+lyrics360],
 ['reordered named blocks',fence360(lyrics360,'lyrics')+'\n'+fence360(title360,'title')+'\n'+fence360(style360,'style')],
 ['report separation',fence360('{"goals":["internal"]}','json')+'\n'+blocks(V2)],
 ['title outside fences','Titel: '+title360+'\n'+blocks(V2.slice(1))],
 ['fixed title',blocks(V2.slice(1))],
 ['alternative fences',blocks(V2).replaceAll('\x60\x60\x60','~~~').replaceAll('\n','\r\n')]
]){
 test('Lossless delivery: '+kind,async()=>{
  const f=fixture();f.model=()=>reply;
  const answer=await f.run(await f.plan('Überarbeite den Song auf 135 BPM'));
  assert.equal(answer.replaceAll('\r\n','\n'),blocks(V2));assert.equal(f.calls.length,1);
  assert.deepEqual(f.active().versions.at(-1).parts,kind==='alternative fences'?V2.map(v=>v.replaceAll('\n','\r\n')):V2);
 });
}
test('Only missing style requested, original completed fields preserved',async()=>{
 const f=fixture();
 f.model=x=>x.repair?fence360(style360):blocks([title360,lyrics360]);
 const result=await f.run(await f.plan('Überarbeite den Song auf 135 BPM'));
 assert.equal(result,blocks(V2));
 assert.equal(f.calls.length,2);
 assert.equal(f.calls[1].repair.field,'Style-Prompt');
 assert.equal(f.calls[1].repair.retained[2],lyrics360);
});
test('Token cut inside lyrics keeps prefix and requests only its continuation',async()=>{
 const f=fixture(),prefix=lyrics360.slice(0,31);
 f.model=(x,o)=>{
  if(x.repair)return fence360(lyrics360.slice(prefix.length));
  o.chunk(blocks(V2.slice(0,2))+'\n\x60\x60\x60lyrics\n'+prefix);
  throw Object.assign(Error('Antwortlimit erreicht'),{outputLimit:true});
 };
 assert.equal(await f.run(await f.plan('Überarbeite den Song auf 135 BPM')),blocks(V2));
 assert.equal(f.calls[1].repair.prefix,prefix);
 assert.equal(f.calls[1].repair.field,'Songtext');
});
test('Interrupted missing-field repair resumes with retained draft and no extra full generation',async()=>{
 const f=fixture();
 f.model=x=>{if(x.repair)throw Error('offline');return blocks(V2.slice(0,2))};
 await assert.rejects(f.run(await f.plan('Überarbeite den Song auf 135 BPM')),/offline/);
 assert.equal(f.active().pendingSong.fragment.out[1],style360);
 f.model=x=>x.repair?fence360(lyrics360):'bad';
 assert.equal(await f.run(await f.plan('Weiter',[])),blocks(V2));
 assert.equal(f.calls.length,3);
});
test('Ambiguous extra works and plan-only output cannot replace a song',async()=>{
 for(const bad of [blocks(V2)+'\n'+fence360(lyrics360),JSON.stringify({goals:[]})]){
  const f=fixture();f.model=()=>bad;
  await assert.rejects(f.run(await f.plan('Überarbeite den Song')),/Zu viele Werkblöcke|JSON ohne Werkfelder/);
  assert.equal(f.active().versions.length,1);
 }
});
test('Scoped edit accepts only the revised style without regenerating lyrics',async()=>{
 const f=fixture();
 f.model=()=>fence360(style360);
 assert.equal(await f.run(await f.plan('Überarbeite nur den Style-Prompt auf 135 BPM')),blocks([style360]));
 assert.equal(f.calls.length,1);
});
test('A field repair accepts an unambiguous JSON answer without review metadata',async()=>{
 const f=fixture();
 f.model=x=>x.repair?JSON.stringify({answer:style360,review:'internal'}):blocks([title360,lyrics360]);
 assert.equal(await f.run(await f.plan('Überarbeite den Song auf 135 BPM')),blocks(V2));
});
test('P29 topic switch closes implicit song focus without deleting the work',async()=>{
 const f=fixture(),old=f.active();
 for(const request of ['Verbessere das Spiel, V2 mit mehr Tempo','Meine Beziehung soll besser werden','Reflektiere deine Antwort. Was hast du gelernt?','Feedback: Deine Einschätzung gefällt mir nicht','Das Ende unserer Beziehung macht mich traurig']){
  assert.equal(await f.plan(request),null,request);
  assert.equal(await f.Core210.work(request,chat),null);
 }
 const game=[...chat,{role:'assistant',kind:'studio:game',text:'Fertig'}];
 assert.equal(await f.plan('Optimieren',game),null);
 assert.equal(f.Core210.focus('Optimieren',game),'game-edit');
 assert.ok((await f.plan('Optimieren')).work.parts);
 assert.deepEqual(f.active(),old);
});
for(const problem of ['wrong quote','conflict','missing','unknown','repaired']){
 test('P29 four memory items, fixed candidate, review-only recovery: '+problem,async()=>{
  const f=fixture();await f.send(order);
  const id='core210:experiences';
  f.db.set(id,{id,value:['Style-Prompts sollen BPM, Tonart und Taktart enthalten','Songtexte sollen natürliche Reime enthalten','Songtexte sollen eine musikalische Struktur besitzen','Regieanweisungen im Songtext sollen auf Englisch sein'].map((s,i)=>({text:'Grundsätzlich '+s+'.',id:'r'+i,scope:'projektübergreifend'}))});
  let reviews=0;
  f.model=x=>{
   assert.equal(x.creativeExperiences.length,4);
   return blocks([cucumber,'145 BPM, E major, 4/4, swing drums and vocals',x.work.parts[2].replace('The room is shining bright','The jar jumps in the light')]);
  };
  f.review=x=>{
   reviews++;
   assert.deepEqual(x.creativeExperiences,f.calls.at(-1).creativeExperiences);
   const refs=x.memoryRefs.map(r=>r.ref);
   const applications=[{ref:refs[0],effect:'Tempo',after:'145 BPM'}];
   const skipped=refs.slice(1).map(ref=>({ref,reason:'Existing arrangement retained'}));
   if(problem==='wrong quote'||problem==='repaired'&&reviews===1)applications[0].after='Invented melody';
   if(problem==='conflict')skipped.push({ref:refs[0],reason:'Not used'});
   if(problem==='missing')applications.pop();
   if(problem==='unknown')applications.push({ref:'invented',after:'145 BPM',effect:'Tempo'});
   return {...pass,evidence:x.goals.map(g=>({key:g.key,improved:!g.preserve,after:g.preserve?g.before:'The jar jumps in the light',benefit:'Character-specific punchline'})).reverse(),applications,skipped};
  };
  await f.send(originalV2);
  assert.equal(reviews,2,f.answers.at(-1));
  assert.equal(f.calls.length,2);
  const version=f.active().versions[1];
  assert.equal(f.answers.at(-1),blocks(version.parts));
  const audit=version.qualityReview;
  assert.equal(audit.applications.length,['unknown','repaired'].includes(problem)?1:0);
  assert.equal(audit.unverified.length,audit.applications.length?0:1);
  assert.equal(audit.foreign,problem==='unknown'?1:0);
  assert.doesNotMatch(JSON.stringify(audit),/Invented melody/);
 });
}
test('P39 correction selects Queen without the pending tempo of Cold',async()=>{
 const f=fixture(),v=f.active();
 v.pendingSong={work:{workId:v.workId,versionId:cold,title:cold,parts:parts(cold),revision:1},requestId:'old',changes:['Cold auf 115 BPM']};
 const t='Nein, überarbeite den Song „Queen of the Set“ auf 125 BPM.';
 const plan=await f.plan(t,[]);
 assert.equal(plan.work.title,queen);
 assert.deepEqual(plan.changes,[t]);
 await f.run(plan);
 const tasks=f.db.get('task-memory:v1').value.tasks;
 assert.ok(tasks.some(x=>x.phase==='paused'&&x.source39.snapshot.requestId==='old'));
 assert.ok(tasks.some(x=>x.phase==='completed'&&x.checkpoint.tests[0].passed&&x.binding.requestId===plan.requestId));
});

test('Conversation transformation uses the current project text and honors a local-only restriction before any model call',async()=>{
 const verse='The river runs beneath a bridge.\nA paper boat sails out of sight.';
 const t='Verwandle diese Fabel in einen neuen Song mit dem Titel „Paper Boat“.';
 for(const local of [false,true]){
  const f=fixture();
  f.chat.push({role:'user',text:'Schreibe eine Fabel.',project:'p'},{role:'assistant',text:verse,project:'p'});
  await f.send(t+(local?' Nur lokal, keine Modellübertragung.':''));
  if(local){
   assert.equal(f.calls.length,0);
   assert.equal(f.active().workId,cold);
   assert.match(f.answers.join(' '),/lokal|übertragung/iu);
  }else{
   assert.equal(f.calls[0]?.work?.sourceText,verse,JSON.stringify(f.answers).slice(0,320));
   assert.ok(!JSON.stringify(f.calls[0]).includes(cold));
   assert.notEqual(f.active().workId,cold);
  }
 }
});

test('395: interest in a title, arrangement or playlist does not request revision of the recent song',async()=>{
 const f=fixture();
 for(const q of [
  'Mir gefällt der Refrain von „Queen of the Set“ mit 138 BPM besser.',
  'Wie gefällt dir der Song „Queen of the Set“ mit dem schnelleren Tempo?',
  'Wie wäre es, wenn wir für die Playlist lieber 110 BPM nehmen?',
  'Mir gefällt die Überarbeitung von „Queen of the Set“, besonders der Refrain.',
  'Ich würde den Song „Queen of the Set“ mit mehr Bass auf unsere Playlist setzen.',
  'Was hältst du von der neuen Version des Songs mit 120 BPM?'
 ])assert.equal(await f.plan(q),null,q);
 for(const q of ['Überarbeite den Song auf 125 BPM.','Mach den Song langsamer.',
   'Mir gefällt der Refrain. Ändere das Tempo auf 130 BPM.'])
  assert.equal((await f.plan(q))?.mode,'revise',q);
 assert.equal((await f.plan('Schreib mir einen neuen Song über Papier.'))?.mode,'create');
 assert.equal(f.calls.length,0);
});
