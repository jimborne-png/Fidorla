'use strict';
// node --test .github/validation/preferences.cjs
const test=require('node:test'),assert=require('node:assert/strict');
const html=require('node:fs').readFileSync('index.html','utf8');
function slice(start,end){
 const a=html.indexOf(start),b=html.indexOf(end,a);
 assert.ok(a>=0&&b>a,start);
 return html.slice(a,b);
}
const source='const '+slice('AdaptiveMethod311=(()=>{','\n})();')+'\n})();\n'+['Context211','ActionFirst238','Memory233','Experience217','ExperienceTransfer296','SongRecall279'].map(k=>slice('const '+k+'=(()=>{','\n})();')+'\n})();\n').join('')+
 'const '+slice('Chain222=(()=>{','\nfunction studioExecutionAllowed313')+
 '\nreturn {Chain222,Experience217,ExperienceTransfer296}';
const current='Überprüfe meine aktuell gespeicherten kreativen Nutzerpräferenzen.';
const historic='Analysiere die gespeicherten Originalbeiträge im Chatverlauf zu meinen kreativen Präferenzen.';
const methods=['works','versions','read_version','chat_search','chat_read'];
const catalog=[{id:'host:memory',methods:[...methods,'typed','development','audit','search'],contracts:Object.fromEntries([...methods,'typed','search'].map(m=>[m,{input:{}}]))},{id:'host:tools',methods:['build','list']},{id:'private',methods:['run']}];
function fixture(){
 const db=new Map(),reads=[],calls=[],consents=[];
 let project='p';
 const env={FidorlaProjects:{id:()=>project},Vault:{redact:String},isNonSensitiveWorkText:t=>!String(t).includes('SECRET'),Growth77:{lessons:()=>[]},
  TransferTask297:{intent:()=>false,compoundAssessment:()=>false},
  assertProjectActive265:()=>{},Standard223:{equal:(a,b)=>JSON.stringify(a)===JSON.stringify(b)},
  WorkContinuity293:{episode296:async row=>row.episode},
  Storage:{all:async()=>[...db.values()],get:async(_,id)=>{reads.push(id);return db.get(id)}},
  Router:{ask:async(_,user)=>{calls.push(JSON.parse(user));return 'Ergebnis'}},Modal:{confirm:async()=>consents.shift()??true}};
 return {...new Function(...Object.keys(env),source)(...Object.values(env)),db,reads,calls,consents,change:()=>{project='q'}};
}
test('State, history and write requests are distinct, including prefixed tasks',()=>{
 const {Chain222:c,Experience217:e}=fixture();
 for(const t of [current,'Werkzeugkette: '+current,'Welche kreativen Vorlieben hast du dauerhaft hinterlegt?']){
  const p=c.plan230(t);
  assert.ok(p.readOnly&&p.noNew&&p.preferenceRead&&!p.historyRead);
  assert.ok(c.gate230(p,[],{toolId:'host:memory',method:'typed'}));
 }
 assert.ok(c.plan230(historic).historyRead);
 assert.ok(!e.preferenceIntent(current+' Lösche sie.'));
 assert.ok(!e.preferenceIntent('Was habe ich eben zu meinen Vorlieben gesagt?'));
});
test('Use persisted preferences only, with project, scope and confidentiality checks',async()=>{
 const f=fixture();
 f.db.set('core210:experiences',{value:[{text:'Chor',scope:'projektbezogen',projectId:'p'},{text:'Andere',scope:'projektbezogen',projectId:'q'},{text:'SECRET',scope:'projektübergreifend'}]});
 f.db.set('knowledge:v1',{value:{entries:[{category:'Persönliche Vorlieben',text:'Song mit Bass'},{category:'Laufende Projekte',text:'Song privat'}]}});
 f.db.set('development74:ledger',{value:{rules:[{text:'Lyrics mit Regieanweisungen'}],events:[{detail:'Abgeleitet'}]}});
 f.db.set('chat',{value:{rules:['Song in Englisch'],turns:[{t:'Song aus Verlauf'}]}});
 const result=await f.Chain222.run(current);
 for(const x of ['Chor','Song mit Bass','Lyrics mit Regieanweisungen','Song in Englisch'])assert.ok(result.includes(x),result);
 assert.doesNotMatch(result,/Andere|SECRET|Song privat|Abgeleitet|Song aus Verlauf/);
 assert.equal(f.calls.length,0);
 assert.equal(f.reads.length,4);
});
test('No permission means no reads, a declined handoff never contacts a model',async()=>{
 const f=fixture();
 f.consents.push(false);
 await f.Chain222.run(current);assert.equal(f.reads.length,0);
 f.db.set('core210:experiences',{value:[{text:'Musik'}]});
 const t=current+' Anschließend schreibe einen Vorschlag.';
 f.consents.push(true,false);
 await f.Chain222.run(t);assert.equal(f.calls.length,0);
 assert.match(await f.Chain222.run(t),/Ergebnis/);
 assert.equal(f.calls[0].currentUserMessage,t);
});
test('A project switch invalidates consent and an empty store does not imply preferences',async()=>{
 const f=fixture();
 assert.match(await f.Chain222.run(current),/Keine passenden/);
 const pending=f.Chain222.run(current);f.change();
 await assert.rejects(pending,/Projekt gewechselt/);
});
test('Policy feedback, bounded change-on-stall and original task completion',async()=>{
 const f=fixture(),contexts=[],invoked=[];
 const out=await f.Chain222.engine(historic,{
  uuid:()=> 'trace',guard(){},aborted:()=>false,clean:String,catalog:async()=>catalog,
  stallRule:async()=>'change-on-stall',
  decide:async context=>{
   contexts.push(structuredClone(context));
   if(contexts.length<3)return {action:'call',toolId:'host:memory',method:'typed',input:{}};
   return {action:'finish',answer:'Originalbeitrag geprüft',evidenceIds:['proof']};
  },
  invoke:async call=>{invoked.push(call.method);return {...call,id:'proof',readOnly:true,result:{project:'p',records:[{id:1,project:'p',role:'user',text:'Chor'}]}}},
  share:async()=>'memory-scope'
 });
 assert.deepEqual(invoked,['chat_search'],JSON.stringify(out.trace.failures));
 for(const c of contexts){
  assert.equal(c.task,historic);assert.equal(c.catalog.length,1);
  assert.deepEqual(c.catalog[0].methods,methods);assert.deepEqual(Object.keys(c.catalog[0].contracts),methods);
 }
 assert.equal(contexts[1].policyFeedback.rejected,'host:memory / typed');
 assert.equal(contexts[1].policyFeedback.alternative.call.method,'chat_search');
 assert.ok(out.trace.failures.some(x=>x.includes('change-on-stall')));
 assert.match(out.answer,/Originalbeitrag geprüft/);
});

test('Stored change-on-stall requires matching project evidence and an unchanged principle',async()=>{
 const {db,ExperienceTransfer296:e}=fixture();
 const episode={episodeId:'case',project:'p',toolId:'tool',stagnationBefore:true,activated:true,afterPassed:3,afterTotal:3,progress:{fixed:1,regressed:0,newTotal:1,newPassed:1}};
 const rule=e.derive([episode],'p').find(r=>r.key==='change-on-stall');
 db.set(rule.id,{id:rule.id,value:rule});
 assert.equal(await e.stallRule('p'),null);
 const id='continuity293:diagnosis292:p:case';
 db.set(id,{id,value:{learning295:true,state:'activated',episode}});
 assert.equal(await e.stallRule('p'),'change-on-stall');
 rule.principle='Andere Regel';
 assert.equal(await e.stallRule('p'),null);
});
test('Without evidence, a narrower catalog is offered and no automatic call is made',async()=>{
 const f=fixture(),contexts=[];
 const out=await f.Chain222.engine(historic,{
  uuid:()=> 'trace',guard(){},aborted:()=>false,clean:String,catalog:async()=>catalog,
  stallRule:()=>f.ExperienceTransfer296.stallRule('p'),
  decide:async context=>{
   contexts.push(context);
   if(contexts.length<3)return {action:'call',toolId:'host:memory',method:'development',input:{text:'private input'}};
   return {action:'missing',answer:'Fehlende Belege',evidenceIds:[]};
  },
  invoke:async()=>{throw Error('Unexpected invocation')}
 });
 assert.deepEqual(contexts[2].catalog[0].methods,['chat_search']);
 assert.equal(out.trace.attempts.length,0);
 assert.ok(!JSON.stringify(out.trace).includes('private input'));
});
test('Local-only instruction prohibits any external continuation',async()=>{
 const f=fixture();
 f.db.set('core210:experiences',{value:[{text:'Chor'}]});
 await f.Chain222.run(current+' Nur lokal. Anschließend erstelle einen Vorschlag.');
 assert.equal(f.calls.length,0);
});
test('Negated historical analysis and mixed requests stay distinct',()=>{
 const f=fixture();
 assert.equal(f.Experience217.preferenceIntent(current+' Keine historische Auswertung.'),true);
 assert.equal(f.Experience217.preferenceIntent(current+' Vergleiche mit dem Chatverlauf.'),false);
 assert.equal(f.Experience217.preferenceIntent(current+' Ändere sie.'),false);
 assert.equal(f.Chain222.plan230('Prüfe die gespeicherten Originalbeiträge im Chatverlauf.').historyRead,true);
});
test('A stored historical misclassification is rechecked on continuation',async()=>{
 const f=fixture();
 const previous={task:current,plan:{version:2,kind:'inspection',historyRead:true},observations:[]};
 const result=await f.Chain222.run('Auftrag fortsetzen',undefined,null,previous);
 assert.match(result,/Lokale Prüfung/);assert.equal(f.calls.length,0);
});
test('P27 inventory separates legacy tasks, attributed lessons and rules without mutating persisted data',async()=>{
 const f=fixture(),text='Grundsätzlich sollen meine Songs mit einem Intro beginnen.';
 const rows=[{text},{text:'Untersuche deine Gedächtnisorganisation für Songtexte.'},
  {text:'Mehr Gesang',title:'Werk A'},{text:'Mehr Gesang',title:'Werk B'},
  {text:'Kurze Strophen',source:'Modell'},{text:'Veraltet',valid:false}];
 f.db.set('core210:experiences',{value:structuredClone(rows)});
 f.db.set('development74:ledger',{value:{rules:[{text}]}});
 const result=await f.Chain222.run(current);
 assert.equal(result.split(text).length,2);
 assert.match(result,/Historische Arbeitsaufträge ausgeklammert · 1/);
 assert.match(result,/Werkentscheidungen · 2/);
 assert.match(result,/Modellgenerierte Hinweise/);
 assert.doesNotMatch(result,/Veraltet|Untersuche/);
 assert.deepEqual(f.db.get('core210:experiences').value,rows);
 assert.equal(f.calls.length,0);
});
test('Explicit inventory about a version remains local even with a delivery verb',async()=>{
 const f=fixture();
 f.db.set('core210:experiences',{value:[{text:'Grundsätzlich Songs in Dur'}]});
 const t='Erstelle mir ausschließlich eine lokale Gedächtnisinventur meiner gespeicherten Präferenzen für V2 von „Dancing Cucumber“.';
 assert.equal(f.Experience217.songAction(t),'');
 assert.match(await f.Chain222.run(t),/Grundsätzlich Songs in Dur/);
 assert.equal(f.calls.length,0);
});
