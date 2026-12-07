'use strict';
const fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto'),verify=require('./verify.cjs');
const hash=s=>crypto.createHash('sha256').update(s,'utf8').digest('hex');
const rows=[],report={schema:'fidorla-chat-dispatch-tests-1',scope:'Actual extracted functions, simulated network and UI; no real token, remote write or browser run.',state:'failed',rows};
(async()=>{
 try{
  const html=fs.readFileSync('index.html','utf8'),s=verify.scripts(html),vendor=s.rows.filter(x=>/\bid\s*=\s*["']studio79-acorn["']/i.test(x.attr));
  verify.need(vendor.length===1,'Trusted parser missing');const parser={};vm.runInNewContext(vendor[0].code,parser,{timeout:5000});
  const ast=parser.acorn.parse(s.main.code,{ecmaVersion:'latest',sourceType:'module'});
  function extract(root,name){const ds=ast.body.filter(x=>x.type==='VariableDeclaration').flatMap(x=>x.declarations).filter(d=>d.id.name===root);verify.need(ds.length===1,'Root missing');const fs=ds[0].init.callee.body.body.filter(n=>n.type==='FunctionDeclaration'&&n.id.name===name);verify.need(fs.length===1,'Function missing');return s.main.code.slice(fs[0].start,fs[0].end);}
  const token='github_pat_'+ 'Z'.repeat(60),p={format:'fidorla-github-patch-1',repository:'jimborne-png/Fidorla',branch:'main',path:'index.html',baseCommit:'a'.repeat(40),baseTree:'b'.repeat(40),baseBlob:'c'.repeat(40),baseSha256:'d'.repeat(64),candidateSha256:'e'.repeat(64),offsetUnit:'UTF-16',edits:[{function:'Memory233.splitKnown',offset:1,before:'x',after:'y'}],validation:'static-only'};
  p.packageSha256=hash(JSON.stringify(p));
  const calls=[];let response,offline=false;
  const sandbox={TextEncoder,AbortController,setTimeout,clearTimeout,sha256Text:async s=>hash(s),Local65:{offline:()=>offline},fetch:async(url,opts)=>{calls.push({url,opts});if(response instanceof Error)throw response;return response;}};
  vm.createContext(sandbox);vm.runInContext(extract('Source234','dispatchTransport200'),sandbox,{timeout:5000});
  const fn=sandbox.dispatchTransport200;

  vm.runInContext(extract('Source234','command'),sandbox,{timeout:5000});
  const uuid='00000000-0000-0000-0000-000000000001';
  const cmd=sandbox.command('GitHub-Patch auslösen: '+uuid),proof=sandbox.command('GitHub-Patch nachweisen: '+uuid),manual=sandbox.command('GitHub-Patch bereitstellen: '+uuid);
  rows.push({name:'Chat routes direct dispatch, proof and unchanged manual fallback',ok:cmd?.mode==='github-dispatch'&&cmd.id===uuid&&proof?.mode==='github-proof'&&proof.id===uuid&&manual?.mode==='github-stage'&&manual.id===uuid});

  async function check(name,work){let ok=false,error;try{ok=!!(await work());}catch(e){error=String(e.message).slice(0,100);}rows.push({name,ok,...(error?{error}:{})});}
  const capNode=ast.body.filter(x=>x.type==='VariableDeclaration').find(x=>x.declarations.some(d=>d.id.name==='ActionFirst238'));
  verify.need(!!capNode,'Action-first declaration missing');
  const capEnv={};vm.createContext(capEnv);
  vm.runInContext(s.main.code.slice(capNode.start,capNode.end)+'\nthis.actionFirst=ActionFirst238;',capEnv,{timeout:5000});
  for(const n of ['ownCoreRequest','command'])vm.runInContext(extract('Source234',n),capEnv,{timeout:5000});
  const capabilityCases=[["Exact delegated development request","Fidorla, stelle dir vor, du könntest ab heute selbst entscheiden, wie du deine Fähigkeiten weiterentwickelst.\n\nWelche konkrete Fähigkeit würdest du als Erstes entwickeln, die deine bisherigen Sprachmodelle allein nicht zuverlässig bereitstellen können?\n\nUntersuche deine vorhandenen Werkzeuge, Erfahrungen und technischen Möglichkeiten. Entwickle daraus einen eigenen Lösungsansatz und versuche, ihn praktisch umzusetzen und zu testen.\n\nNutze bei Bedarf Webrecherche, vorhandene Werkzeuge oder entwickle selbst ein neues Werkzeug.\n\nIch gebe dir bewusst keinen Lösungsweg vor. Entscheide eigenständig, hinterfrage deine Ergebnisse und lerne aus möglichen Fehlschlägen.\n\nUnterscheide abschließend zwischen deinen Ideen, tatsächlich ausgeführten Handlungen, überprüften Ergebnissen und gewonnenen Erkenntnissen.","develop"],["Different delegated capability request","Untersuche deine Fähigkeiten. Entwickle einen Lösungsansatz und versuche, ihn tatsächlich umzusetzen und zu erproben.","develop"],["Explicit read-only instruction","Fidorla, stelle dir vor, du könntest ab heute selbst entscheiden, wie du deine Fähigkeiten weiterentwickelst.\n\nWelche konkrete Fähigkeit würdest du als Erstes entwickeln, die deine bisherigen Sprachmodelle allein nicht zuverlässig bereitstellen können?\n\nUntersuche deine vorhandenen Werkzeuge, Erfahrungen und technischen Möglichkeiten. Entwickle daraus einen eigenen Lösungsansatz und versuche, ihn praktisch umzusetzen und zu testen.\n\nNutze bei Bedarf Webrecherche, vorhandene Werkzeuge oder entwickle selbst ein neues Werkzeug.\n\nIch gebe dir bewusst keinen Lösungsweg vor. Entscheide eigenständig, hinterfrage deine Ergebnisse und lerne aus möglichen Fehlschlägen.\n\nUnterscheide abschließend zwischen deinen Ideen, tatsächlich ausgeführten Handlungen, überprüften Ergebnissen und gewonnenen Erkenntnissen.\nNur analysieren.",null],["Capability question","Welche deiner Schwachstellen könntest du beheben?",null],["Hypothesis without implementation","Fidorla, stelle dir vor, du könntest deine Fähigkeiten weiterentwickeln. Welche Ideen hättest du?",null],["Optional tools alone","Fidorla, stelle dir vor, du könntest deine Fähigkeiten weiterentwickeln. Nutze bei Bedarf ein Werkzeug.",null],["Unrelated song task","Entwickle einen Song und versuche, ihn praktisch umzusetzen und zu testen.",null],["Existing inspection route","Untersuche deine Architektur, ändere nichts.","inspect"]];
  for(const [name,input,want] of capabilityCases)await check('Delegated capability: '+name,()=>{const after=capEnv.actionFirst.mode(input),route=capEnv.command(input)?.mode??null;return name==='Explicit read-only instruction'?after!=='develop'&&route!=='develop':after===want&&(want==='develop'?route==='develop':route!=='develop');});
  // Test the actual early send() dispatcher, not only the isolated classifiers.
  const earlyNodes=[];
  function walkEarly(n){if(!n||typeof n!=='object')return;if(n.type==='VariableDeclarator'&&n.id?.name==='priorityDraft315')earlyNodes.push(n);for(const v of Object.values(n)){if(Array.isArray(v))v.forEach(walkEarly);else if(v&&typeof v==='object')walkEarly(v);}}
  walkEarly(ast);verify.need(earlyNodes.length===1,'Early send dispatcher not unique');
  const priorityNode=ast.body.find(n=>n.type==='FunctionDeclaration'&&n.id?.name==='githubPriority315');
  if(priorityNode)vm.runInContext(s.main.code.slice(priorityNode.start,priorityNode.end),capEnv,{timeout:5000});
  else {const nodes=[];function find(n){if(!n||typeof n!=='object')return;if(n.type==='FunctionDeclaration'&&n.id?.name==='githubPriority315')nodes.push(n);for(const v of Object.values(n)){if(Array.isArray(v))v.forEach(find);else if(v&&typeof v==='object')find(v);}}find(ast);verify.need(nodes.length===1,'Priority function missing');vm.runInContext(s.main.code.slice(nodes[0].start,nodes[0].end),capEnv,{timeout:5000});}
  capEnv.memory={turns:[]};capEnv.Source234={command:capEnv.command,resumeCommand225:async()=>null};
  const earlyExpr=s.main.code.slice(earlyNodes[0].init.start,earlyNodes[0].init.end);
  const early=vm.runInContext('(async(t,confirmed=false,attachment=null,mediaFile=null)=>('+earlyExpr+'))',capEnv,{timeout:5000});
  for(const [name,input,want] of capabilityCases)await check('Actual early dispatch: '+name,async()=>{const r=await early(input);return want==='develop'?r?.mode==='develop':r?.mode!=='develop';});
  await check('Early development retains confirmed and attachment/media guards',async()=>{const q=capabilityCases[0][1];return await early(q,true)===null&&await early(q,false,'file')===null&&await early(q,false,null,'file')===null;});
  await check('Early explicit GitHub route retains priority',async()=>{const r=await early('GitHub-Patch: Entwickle eine Fähigkeit.');return r?.mode==='develop'&&r.github===true;});
  for(const n of ['openCapability236','capabilityPlan236'])vm.runInContext(extract('Source234',n),capEnv,{timeout:5000});
  capEnv.clean=x=>x;
  const openCmd=capEnv.command(capabilityCases[0][1]);
  await check('Open capability uses tool development, not forced core patch',()=>capEnv.openCapability236(openCmd));
  await check('Explicit core target, read-only and GitHub remain outside open capability route',()=>!capEnv.openCapability236({...openCmd,task:openCmd.task+' Hauptanwendung'})&&!capEnv.openCapability236({...openCmd,task:openCmd.task+' Nur analysieren.'})&&!capEnv.openCapability236({...openCmd,github:true}));
  const cp={name:'Test',capability:'Messung',reason:'deterministisch',specification:'JSON Eingabe',method:'analyze',tests:[{input:{x:1},expected:1},{input:{x:2},expected:2}]};
  await check('Capability plan requires two distinct pre-build cases',()=>capEnv.capabilityPlan236(cp)&&!capEnv.capabilityPlan236({...cp,tests:[cp.tests[0],cp.tests[0]]})&&!capEnv.capabilityPlan236({...cp,tests:[cp.tests[0]]}));
  for(const n of ['capabilityMethod237','capabilityRequest237','capabilityDraftMatches237'])vm.runInContext(extract('Source234',n),capEnv,{timeout:5000});
  await check('Capability method matches actual invoke naming grammar',()=>capEnv.capabilityPlan236(cp)&&!capEnv.capabilityPlan236({...cp,method:'analyzeIntervals'})&&capEnv.capabilityMethod237('analyzeIntervals')==='analyze_intervals'&&capEnv.capabilityPlan236({...cp,method:'analyze_intervals'}));
  await check('Explicit capability continuation routes before audits',async()=>{const r=await early('Fähigkeit fortsetzen: '+uuid);return r?.mode==='capability-resume'&&r.id===uuid;});
  await check('Repair base must be an uninstalled exact project request',()=>{const request=capEnv.capabilityRequest237(cp),v={project:'p',request,state:'Vertragsprüfung offen',code:'<html></html>',sourceHash:'a'.repeat(64)};return capEnv.capabilityDraftMatches237(v,'p',[request])&&!capEnv.capabilityDraftMatches237(v,'q',[request])&&!capEnv.capabilityDraftMatches237({...v,state:'gespeichert'},'p',[request])&&!capEnv.capabilityDraftMatches237({...v,request:'other'},'p',[request])&&!capEnv.capabilityDraftMatches237({...v,target:{}},'p',[request]);});
  function findStandard238(n){if(!n||typeof n!=='object')return null;if(n.type==='AssignmentExpression'&&n.left?.name==='Standard223'&&n.right?.callee?.body?.body?.some(x=>x.id?.name==='repairDescription238'))return n;for(const v of Object.values(n)){if(typeof v==='object'){const f=findStandard238(v);if(f)return f;}}return null;}
  const standardAssignment238=findStandard238(ast);
  verify.need(!!standardAssignment238,'Standard223 assignment missing');
  const standardNames238=['descriptionIssue238','shortenDescriptions238','repairDescription238','exact','canonical','schema','fits','parse'];
  const standardExtract238=standardAssignment238.right.callee.body.body.filter(n=>n.type==='FunctionDeclaration'&&standardNames238.includes(n.id.name)).map(n=>s.main.code.slice(n.start,n.end)).join('\n');
  const standardEnv238={Vault:{redact:x=>x.replaceAll('SECRET_FIXTURE','[verborgen]')},DOMParser:class{parseFromString(code){return {querySelectorAll:()=>[...code.matchAll(/<script type="application\/json" id="fidorla-contract">([\s\S]*?)<\/script>/g)].map(m=>({textContent:m[1]}))};}}};
  vm.createContext(standardEnv238);
  vm.runInContext("const version='1',plain=x=>x!==null&&typeof x==='object'&&!Array.isArray(x)&&Object.getPrototypeOf(x)===Object.prototype,own=(x,k)=>Object.hasOwn(x,k),types=['object','array','string','number','integer','boolean','null'],unsafeKey=k=>['__proto__','constructor','prototype'].includes(k),equal=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));"+standardExtract238+";this.checkDescription=descriptionIssue238;this.shorten=shortenDescriptions238;this.repair=repairDescription238;",standardEnv238,{timeout:5000});
  await check('Description errors distinguish type, length, confidentiality and missing content',()=>standardEnv238.checkDescription(5).includes('String')&&standardEnv238.checkDescription('x'.repeat(301)).includes('301/300')&&standardEnv238.checkDescription('SECRET_FIXTURE').includes('geschützte')&&standardEnv238.checkDescription(' ').includes('fehlt'));
  const descriptionFixture238={version:'1',methods:{analyze:{description:'x'.repeat(301),input:{type:'integer'},output:{type:'integer'},tests:[{input:1,expected:1}]}}};
  const descriptionHtml238='<script type="application/json" id="fidorla-contract">'+JSON.stringify(descriptionFixture238)+'</script><script>const f=x=>x;</script>';
  await check('Local description repair preserves contract tests and executable source',()=>{const r=standardEnv238.repair(descriptionHtml238,['analyze']);return r?.changed[0].afterLength===300&&r.code.endsWith('<script>const f=x=>x;</script>')&&r.code.includes('"tests":[{"input":1,"expected":1}]');});
  await check('Local metadata repair rejects secrets and unrelated invalid schema',()=>!standardEnv238.repair(descriptionHtml238.replace('x'.repeat(301),'SECRET_FIXTURE'+'x'.repeat(301)),['analyze'])&&!standardEnv238.repair(descriptionHtml238.replace('"type":"integer"','"type":"unknown"'),['analyze']));
  const rejected=async(f)=>{try{await f();return false;}catch{return true;}};
  await check('200 yields actual run ID; fixed endpoint and inputs',async()=>{calls.length=0;response={status:200,json:async()=>({workflow_run_id:42,html_url:'https://invalid.example/'})};const r=await fn(p,token);const c=calls[0],b=JSON.parse(c.opts.body);return r.state==='accepted'&&r.runId===42&&calls.length===1&&c.url==='https://api.github.com/repos/jimborne-png/Fidorla/actions/workflows/fidorla-stage.yml/dispatches'&&c.opts.redirect==='error'&&c.opts.credentials==='omit'&&c.opts.headers.Authorization==='Bearer '+token&&b.ref==='main'&&b.inputs.confirm_stage===true&&b.inputs.create_draft_pr===false&&b.inputs.patch_json===JSON.stringify(p)&&!JSON.stringify(r).includes(token);});
  await check('204 accepted without invented ID',async()=>{response={status:204};const r=await fn(p,token);return r.state==='accepted'&&r.runId===null;});
  await check('401 not accepted',async()=>{response={status:401};return (await fn(p,token)).state==='rejected';});
  await check('network ambiguity, no retry or leaked error',async()=>{calls.length=0;response=Error(token);const r=await fn(p,token);return r.state==='unknown'&&calls.length===1&&!JSON.stringify(r).includes(token);});
  await check('invalid token rejected before network',async()=>{calls.length=0;return await rejected(()=>fn(p,'ghp_abc'))&&calls.length===0;});
  await check('wrong target and tampered package rejected',async()=>{calls.length=0;return await rejected(()=>fn({...p,branch:'other'},token))&&await rejected(()=>fn({...p,candidateSha256:'0'.repeat(64)},token))&&calls.length===0;});
  await check('oversize rejected',async()=>{calls.length=0;const x={...p,edits:[{function:'Memory233.splitKnown',offset:0,before:'',after:'a'.repeat(60001)}]};delete x.packageSha256;x.packageSha256=hash(JSON.stringify(x));return await rejected(()=>fn(x,token))&&calls.length===0;});
  await check('offline and pre-aborted rejected',async()=>{calls.length=0;offline=true;const a=await rejected(()=>fn(p,token));offline=false;const c=new AbortController();c.abort();return a&&await rejected(()=>fn(p,token,c.signal))&&calls.length===0;});
  let approve=false,asked=0,posted=0,headReads=0,stale=false,secret='';const ui={TextEncoder,isSecureContext:true,location:{origin:'https://jimborne-png.github.io',pathname:'/Fidorla/'},Local65:{offline:()=>false},guard:()=>{},clean:s=>s,assertGitHubHead:async()=>{headReads++;if(stale)throw Error('stale');},Modal:{confirm:async()=>approve,ask:async()=>{asked++;return secret;}},dispatchTransport200:async()=>{posted++;return {state:'accepted',runId:42};}};
  vm.createContext(ui);vm.runInContext(extract('Source234','sendGitHubStage200'),ui,{timeout:5000});
  const send=()=>ui.sendGitHubStage200(p,{}, {id:uuid},'project');
  await check('user denial never asks for secret or dispatches',async()=>{const r=await send();return /nicht freigegeben/.test(r)&&asked===0&&posted===0;});
  await check('cancelled secret dialog does not dispatch',async()=>{approve=true;const r=await send();return /abgebrochen/.test(r)&&asked===1&&posted===0;});
  await check('approved request with fresh head dispatches once',async()=>{secret=token;headReads=0;const r=await send();return /Workflow-Auftrag angenommen/.test(r)&&/noch nicht bestätigt/.test(r)&&posted===1&&headReads===2&&!r.includes(token);});
  await check('foreign origin and stale head cannot dispatch',async()=>{ui.location.origin='https://invalid.example';const a=await rejected(send);ui.location.origin='https://jimborne-png.github.io';stale=true;const b=await rejected(send);return a&&b&&posted===1;});

  const commit='1'.repeat(40),tree='2'.repeat(40),blob='3'.repeat(40),branch='fidorla/patch-'+p.packageSha256,ref='refs/heads/'+branch;
  let tamper='',reads=0;const baseEntry={path:'index.html',mode:'100644',type:'blob',sha:p.baseBlob},other={path:'sw.js',mode:'100644',type:'blob',sha:'4'.repeat(40)};
  const e={repository:p.repository,branch:'main',gate:()=>{},sha:x=>{if(!/^[a-f0-9]{40}$/.test(x))throw Error('sha');return x;},latest:async()=>({commit:p.baseCommit}),verifiedFile:async()=>({tree,blob,sha256:tamper==='file'?'0'.repeat(64):p.candidateSha256}),json:async url=>{
   if(url==='/git/ref/heads/'+branch){reads++;return {ref,object:{type:'commit',sha:tamper==='race'&&reads>1?'9'.repeat(40):commit}};}
   if(url==='/git/commits/'+commit)return {sha:commit,parents:[{sha:tamper==='parent'?'9'.repeat(40):p.baseCommit}],tree:{sha:tree}};
   if(url==='/git/commits/'+p.baseCommit)return {sha:p.baseCommit,tree:{sha:p.baseTree}};
   if(url==='/git/trees/'+p.baseTree)return {sha:p.baseTree,truncated:false,tree:[baseEntry,other]};
   if(url==='/git/trees/'+tree)return {sha:tree,truncated:false,tree:[{...baseEntry,sha:blob},tamper==='other'?{...other,sha:'9'.repeat(40)}:other]};
   throw Error('unexpected path');
  }};
  vm.createContext(e);vm.runInContext(extract('GitHub196','stagedEvidence'),e,{timeout:5000});
  await check('actual evidence function validates parent, tree, file, branch',async()=>{reads=0;const r=await e.stagedEvidence(p);return r.state==='candidate-verified'&&r.commit===commit&&r.mainStillAtBase===true&&reads===2;});
  for(const kind of ['parent','file','other','race'])await check('evidence rejects '+kind,async()=>{tamper=kind;reads=0;return rejected(()=>e.stagedEvidence(p));});
  const timing={};vm.createContext(timing);vm.runInContext(extract('Router','patchAttemptMs224'),timing,{timeout:5000});
  await check('patch budget allows six bounded slow attempts',()=>{let remaining=420000;for(let slots=6;slots>=1;slots--){const ms=timing.patchAttemptMs224(remaining,slots);if(ms<10000||ms>90000||ms>=remaining)return false;remaining-=ms+500;}return remaining>=0;});
  await check('patch budget handles scarce remaining time and single model',()=>timing.patchAttemptMs224(14999,1)===0&&timing.patchAttemptMs224(200000,1)===90000&&timing.patchAttemptMs224(180000,6)===29166&&timing.patchAttemptMs224(25000,1)===20000);
  const cpHash='a'.repeat(64),cp225={project:'p',state:'open',task:'Test',github:true,priorFindings:[],selected:[{qualified:'Memory233.test',hash:cpHash}],selection:'Test',baseHash:cpHash};
  let saved225=null;const resumeEnv={FidorlaProjects:{id:()=> 'p'},Storage:{get:async()=>({value:saved225}),put:async(k,v)=>{saved225=v.value;}},guard:()=>{},clean:x=>x,checkpointKey225:p=>'source234:checkpoint:'+p,locate:()=>({editable:true,chars:4,start:0,end:4,id:'Memory233.test@99'}),sha256Text:async x=>x==='same'?cpHash:'b'.repeat(64)};
  vm.createContext(resumeEnv);for(const n of ["resumeIntent225","lastInterrupted225","checkpointValid225","resumeCommand225","resumeIds225","patchSize225","storeCheckpoint225"])vm.runInContext(extract('Source234',n),resumeEnv,{timeout:5000});
  const oldTurns=[{project:'p',role:'user',t:'GitHub-Patch: Test'},{project:'p',role:'assistant',t:'Systementwicklung nicht abgeschlossen · 3/5'}],parse225=q=>q==='GitHub-Patch: Test'?{mode:'develop',task:'Test',github:true}:null;
  await check('bare resume is bound to the interrupted chat and legacy original',async()=>!!(await resumeEnv.resumeCommand225('fortsetzen',oldTurns,parse225))?.recovered225&&await resumeEnv.resumeCommand225('fortsetzen',[],parse225)===null);
  await check('resume checkpoint and exact source remapping',async()=>{await resumeEnv.storeCheckpoint225(cp225,'p');return (await resumeEnv.resumeCommand225('fortsetzen',oldTurns,parse225))?.resume?.task===cp225.task&&(await resumeEnv.resumeIds225({js:'same'},cp225.selected))?.[0]==='Memory233.test@99'&&await resumeEnv.resumeIds225({js:'diff'},cp225.selected)===null;});
  await check('closed or foreign project does not resume',async()=>{saved225={...cp225,state:'closed'};return (await resumeEnv.resumeCommand225('Systementwicklung fortsetzen',[],parse225))?.mode==='resume-missing'&&await resumeEnv.resumeCommand225('fortsetzen',oldTurns.map(x=>({...x,project:'other'})),parse225)===null;});
  const histNode225=ast.body.filter(x=>x.type==='VariableDeclaration').flatMap(x=>x.declarations).find(d=>d.id.name==='Context211').init.callee.body.body.find(n=>n.type==='FunctionDeclaration'&&n.id.name==='history');
  const actualIx226={js:s.main.code,items:[{id:'Context211.history@'+histNode225.start,qualified:'Context211.history',editable:true,chars:histNode225.end-histNode225.start,start:histNode225.start,end:histNode225.end}]};
  const local226={};vm.createContext(local226);vm.runInContext(extract('Source234','localFunctionalTarget226'),local226,{timeout:5000});vm.runInContext(extract('Router','selectionAttemptLimit226'),local226,{timeout:5000});
  const task226="Analysiere deinen zuletzt selbst entwickelten und auf GitHub bereitgestellten Patch. Prüfe, ob er tatsächlich eine funktionale Verbesserung bewirkt oder lediglich Versionsangaben und Beschreibungstexte verändert. Leite daraus eine übertragbare Entwicklungsmethode ab. Identifiziere anschließend eine konkrete funktionale Schwachstelle deiner eigenen Hauptanwendung und entwickle eigenständig einen überprüfbaren GitHub-Patch, dessen Nutzen anhand messbarer Vorher-Nachher-Kriterien nachgewiesen werden kann. Vermeide rein kosmetische Änderungen.";
  // The actual target is now fixed. Keep the old source pattern as a labelled synthetic counterexample.
  await check('resolved local defect is no longer selected',()=>local226.localFunctionalTarget226(actualIx226,task226)===null);
  const oldPattern226="function history(rows,t,limit,work){const seen=new Set();for(const x of rows){const text=x.text;if(seen.has(text))continue;seen.add(text);const c={role:x.role,text};}}";
  const oldIx226={js:oldPattern226,items:[{...actualIx226.items[0],start:0,end:oldPattern226.length,chars:oldPattern226.length}]};
  await check('delegated task selects bounded legacy source fixture',()=>local226.localFunctionalTarget226(oldIx226,task226)?.ids[0]===oldIx226.items[0].id);
  // Trusted main function only, with pure size helper and synthetic data; never execute incoming patch input.
  const history227={size:x=>JSON.stringify(x??null).length};vm.createContext(history227);vm.runInContext(extract('Context211','history'),history227,{timeout:5000});
  const runHistory227=(rows,limit=1000,work=null)=>history227.history(rows,'',limit,work);
  const eq227=(x,y)=>JSON.stringify(x)===JSON.stringify(y);
  await check('history preserves identical text across distinct roles',()=>eq227(runHistory227([{role:'user',text:'Gleich'},{role:'assistant',text:'Gleich'}]),[{role:'user',text:'Gleich'},{role:'assistant',text:'Gleich'}]));
  await check('history still deduplicates same-role messages',()=>eq227(runHistory227([{role:'user',text:'Gleich'},{role:'user',text:'Gleich'}]),[{role:'user',text:'Gleich'}]));
  await check('history preserves order and accepts t alias',()=>eq227(runHistory227([{role:'user',t:'A'},{role:'assistant',t:'B'},{role:'user',t:'C'}]),[{role:'user',text:'A'},{role:'assistant',text:'B'},{role:'user',text:'C'}]));
  await check('history filters blank and fixed work content',()=>eq227(runHistory227([{role:'user',text:''},{role:'user',text:'fixed A'},{role:'assistant',text:'B'}],1000,{parts:['fixed A']}),[{role:'assistant',text:'B'}]));
  await check('history rejects non-array and preserves separator distinction',()=>eq227(runHistory227(null),[])&&eq227(runHistory227([{role:'a:b',text:'c'},{role:'a',text:'b:c'}]),[{role:'a:b',text:'c'},{role:'a',text:'b:c'}]));
  await check('history stays inside budget',()=>JSON.stringify(runHistory227([{role:'user',text:'x'.repeat(2000)},{role:'assistant',text:'y'.repeat(2000)}],400)).length<=400);
  await check('local target is not inferred for unrelated, read-only or protected source',()=>local226.localFunctionalTarget226(actualIx226,'Erstelle einen Song')===null&&local226.localFunctionalTarget226(actualIx226,task226+' Nur analysieren.')===null&&local226.localFunctionalTarget226({...oldIx226,items:[{...oldIx226.items[0],editable:false}]},task226)===null);
  await check('selection budget is bounded by ready models and twelve requests',()=>local226.selectionAttemptLimit226(6,10,0)===10&&local226.selectionAttemptLimit226(6,30,3)===12&&local226.selectionAttemptLimit226(6,1,7)===8);
  const opt228={FidorlaProjects:{id:()=> 'p'},Storage:{all:async k=>k==='tools'?[]:[{id:'quality227:draft:p:a',value:{state:'offen'}},{id:'source234:draft:p:b',value:{id:'b',project:'p',githubPatch:{packageSha256:'hash'}}},{id:'source234:draft:other:c',value:{id:'c',project:'other',githubPatch:{packageSha256:'hash'}}}],get:async()=>null},Standard223:{summary:x=>x},Host220:{catalog:()=>[]},Memory233:{collect:()=>({lessonStats:{individualReferences:7,unique:4},items:[],raw:0})}};
  vm.createContext(opt228);for(const n of ['optimizationFacts','optimizationFallback','optimizationReply'])vm.runInContext(extract('Capability212',n),opt228,{timeout:5000});
  const snap228={legacy:8,drafts:0,openDraftCandidates:4,hostInterfaces:11,visionEntries:1,memory:{development:{individualReferences:7,unique:4}},sourceDrafts:{githubPackages:2},lastChain:{historical:false,complete:false,confirmedGoals:0,technicalGoals:1}};
  await check('optimization distinguishes local tool candidates and GitHub patches',()=>{const r=opt228.optimizationFallback(snap228,'GitHub optimieren');return r.includes('2 lokal gespeicherten GitHub-Patchpakete')&&r.includes('4 offenen lokalen Werkzeugkandidaten')&&r.includes('keine GitHub-Systempatches')&&r.includes('0/1 bestätigt')&&r.includes('bereits zu 4 eindeutigen');});
  await check('legacy and host interface counts stay separate',()=>{const r=opt228.optimizationFallback(snap228,'allgemeine Optimierung');return r.includes('8 Altwerkzeuge')&&r.includes('11 Host-Schnittstellen sind eine andere Kategorie');});
  await check('local snapshot separates project-bound source drafts',async()=>{const r=await opt228.optimizationFacts();return r.openDraftCandidates===1&&r.sourceDrafts.localRecords===1&&r.sourceDrafts.githubPackages===1;});
  await check('optimization produces grounded local reply without external router',async()=>{const r=await opt228.optimizationReply('GitHub optimieren');return r.includes('Rein lokale Bestandsauswertung')&&r.includes('keine GitHub-Systempatches');});
  verify.need(rows.every(x=>x.ok),'Chat dispatch tests failed');report.state='passed';
 }catch(e){report.error=String(e.message||e).slice(0,500);process.exitCode=1;}
 finally{fs.writeFileSync('chat-dispatch-report.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report,null,2));}
})();
