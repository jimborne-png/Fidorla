'use strict';
// Independent static validation. Never execute candidate application code.
const REPOSITORY='jimborne-png/Fidorla', FORMAT='fidorla-github-patch-1';
const EDITABLE=new Set(['Memory233','Experience217','Context216','Context211','Capability212','Growth77','Goal78','Development74','Local65','Reason68']);
const RISK=new Set(['LocalLanguage267','eval','Function','fetch','XMLHttpRequest','WebSocket','EventSource','localStorage','sessionStorage','indexedDB','Vault','CryptoBox','Storage','Router','parent','top','opener','cookie','sendBeacon','Worker','SharedWorker','serviceWorker','innerHTML','outerHTML','srcdoc','constructor','__proto__','importScripts','globalThis','window','document','navigator','GitHub196','WebResearch307','AutoWeb308','Host220','Source234','Hygiene232','Modal','ChatFirst237','location','postMessage','import()']);
const FIELDS=['format','repository','branch','path','baseCommit','baseTree','baseBlob','baseSha256','candidateSha256','offsetUnit','edits','validation','packageSha256'];
const hex40=/^[a-f0-9]{40}$/,hex64=/^[a-f0-9]{64}$/;
function need(ok,msg){if(!ok)throw Error(msg);}
function exactKeys(v,keys){return v&&typeof v==='object'&&!Array.isArray(v)&&Object.keys(v).length===keys.length&&keys.every(k=>Object.hasOwn(v,k));}
function scripts(html){
 need(typeof html==='string'&&html.length<=4000000&&/<\/body>\s*<\/html>\s*$/i.test(html),'HTML shape or budget');
 const rows=[...html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script\s*>/gi)].map(m=>({attr:m[1],code:m[2],offset:m.index+m[0].indexOf('>')+1}));
 const modules=rows.filter(s=>/\btype\s*=\s*["']module["']/i.test(s.attr));
 need(modules.length===1,'Expected one inline main module');
 return {rows,main:modules[0]};
}
function parseAll(html,parse){
 const s=scripts(html);
 for(const x of s.rows){need(!/\bsrc\s*=/i.test(x.attr),'External script unsupported');if(/\btype\s*=\s*["']application\/json["']/i.test(x.attr))JSON.parse(x.code);else parse(x.code,{ecmaVersion:'latest',sourceType:x===s.main?'module':'script'});}
 return s;
}
function walk(n,fn){if(!n||typeof n!=='object')return;if(Array.isArray(n)){for(const v of n)walk(v,fn);return;}if(typeof n.type==='string')fn(n);for(const v of Object.values(n))if(v&&typeof v==='object')walk(v,fn);}
function refs(n){const counts=Object.create(null);walk(n,x=>{const k=x.type==='Identifier'?x.name:x.type==='Literal'&&typeof x.value==='string'?x.value:x.type==='ImportExpression'?'import()':null;if(RISK.has(k))counts[k]=(counts[k]||0)+1;});return counts;}
function targets(ast){
 const out=new Map();
 for(const statement of ast.body){
  if(statement.type!=='VariableDeclaration')continue;
  for(const d of statement.declarations){
   const root=d.id?.name;
   if(!EDITABLE.has(root)||d.init?.type!=='CallExpression'||!['ArrowFunctionExpression','FunctionExpression'].includes(d.init.callee?.type))continue;
   for(const fn of d.init.callee.body?.body||[]){
    if(fn.type!=='FunctionDeclaration'||!fn.id?.name)continue;
    const k=root+'.'+fn.id.name;need(!out.has(k),'Ambiguous editable function');out.set(k,fn);
   }
  }
 }
 return out;
}
function checkPackage(p,identity,hash,declaredHash){
 need(exactKeys(p,FIELDS),'Invalid package fields');
 need(p.format===FORMAT&&p.repository===REPOSITORY&&p.branch==='main'&&p.path==='index.html'&&p.offsetUnit==='UTF-16'&&p.validation==='static-only','Invalid package scope');
 need([p.baseCommit,p.baseTree,p.baseBlob].every(x=>typeof x==='string'&&hex40.test(x))&&[p.baseSha256,p.candidateSha256,p.packageSha256].every(x=>typeof x==='string'&&hex64.test(x)),'Invalid hash format');
 need(p.baseCommit===identity.commit&&p.baseTree===identity.tree&&p.baseBlob===identity.blob&&p.baseSha256===identity.sha256,'Stale or mismatching original identity');
 const canonical={};for(const k of FIELDS.slice(0,-1))canonical[k]=p[k];
 need(hash(JSON.stringify(canonical))===p.packageSha256,'Package hash mismatch');
 need(!declaredHash||declaredHash===p.packageSha256,'Declared package hash mismatch');
 need(Array.isArray(p.edits)&&p.edits.length>=1&&p.edits.length<=4,'Invalid edit count');
}
function validatePatch(original,p,identity,parse,hash,declaredHash){
 checkPackage(p,identity,hash,declaredHash);
 need(hash(original)===identity.sha256,'Original SHA-256 mismatch');
 const old=scripts(original),ast=parse(old.main.code,{ecmaVersion:'latest',sourceType:'module'}),allowed=targets(ast),seen=new Set();
 let out='',pos=0,last=-1,delta=0,editBudget=0;
 for(const e of p.edits){
  need(exactKeys(e,['function','offset','before','after'])&&typeof e.function==='string'&&!seen.has(e.function),'Invalid or duplicate function edit');
  const fn=allowed.get(e.function);need(fn&&fn.end-fn.start<=16000,'Function not independently editable');
  need(Number.isSafeInteger(e.offset)&&e.offset>=pos&&e.offset>last&&typeof e.before==='string'&&typeof e.after==='string'&&e.before!==e.after&&e.before.length<=16000&&e.after.length<=20000,'Invalid edit or ordering');
  const a=e.offset-old.main.offset, end=a+e.before.length;
  need(a>=fn.start&&end<=fn.end&&(e.before.length||a<fn.end)&&original.slice(e.offset,e.offset+e.before.length)===e.before,'Edit outside declared function or original mismatch');
  const prior=old.main.code.slice(fn.start,fn.end),rel=a-fn.start,next=prior.slice(0,rel)+e.after+prior.slice(rel+e.before.length);
  need(next.length<=20000&&!/<\/?script\b/i.test(next),'Function size or HTML boundary');
  editBudget+=next.length;need(editBudget<=42000,'Changed function budget');
  const t=parse(next,{ecmaVersion:'latest',sourceType:'module'}),n=t.body[0];
  need(t.body.length===1&&n?.type==='FunctionDeclaration'&&n.id?.name===fn.id.name&&n.start===0&&n.end===next.length&&n.async===fn.async&&n.generator===fn.generator,'Function identity or boundary changed');
  need(JSON.stringify(n.params.map(x=>next.slice(x.start,x.end)))===JSON.stringify(fn.params.map(x=>old.main.code.slice(x.start,x.end))),'Function signature changed');
  const oldRefs=refs(fn),newRefs=refs(n);for(const [k,v] of Object.entries(newRefs))need(v<=(oldRefs[k]||0),'Additional restricted reference: '+k);
  out+=original.slice(pos,e.offset)+e.after;pos=e.offset+e.before.length;last=e.offset;delta+=e.after.length-e.before.length;seen.add(e.function);
 }
 out+=original.slice(pos);
 need(out.length===original.length+delta&&hash(out)===p.candidateSha256,'Candidate SHA-256 mismatch');
 const next=parseAll(out,parse);
 need(next.rows.length===old.rows.length&&next.main.offset===old.main.offset&&next.main.code.length===old.main.code.length+delta,'HTML script structure changed');
 for(let i=0;i<old.rows.length;i++){need(old.rows[i].attr===next.rows[i].attr,'Script attributes changed');if(old.rows[i]!==old.main)need(old.rows[i].code===next.rows[i].code,'Unrelated script changed');}
 const newTargets=targets(parse(next.main.code,{ecmaVersion:'latest',sourceType:'module'}));
 need([...seen].every(k=>newTargets.has(k)),'Changed function missing after reconstruction');
 return {packageSha256:p.packageSha256,candidateSha256:p.candidateSha256,functions:[...seen],checks:['package scope and SHA-256','exact commit/tree/blob/original SHA-256','bounded disjoint original anchors','independent editable-function allowlist','function signatures and boundaries','restricted reference counts','candidate SHA-256','all inline scripts parsed; unrelated scripts unchanged'],scope:'Static checks only; no candidate execution, semantic correctness or security guarantee.'};
}


function selfTestCapabilityNativesExport(parse,html){
 const scriptsFound=scripts(html),code=scriptsFound.main.code;
 const moduleStart=code.indexOf('const Capability212=(()=>{');
 const moduleEnd=code.indexOf('})();',moduleStart);
 need(moduleStart>=0&&moduleEnd>moduleStart,'Capability212 module boundaries missing');
 const body=code.slice(moduleStart,moduleEnd+4);
 need(/function\s+natives\s*\(/.test(body),'Capability212.natives implementation missing');
 const exported=/return\s*\{[^}]*\bnatives\b[^}]*\}/s.test(body);
 need(exported,'Capability212.natives exists internally but is not exported');
 need(/studioCapabilities\s*:\s*Capability212\.natives\s*\(\)/.test(code),'Studio capability consumer missing');
 return ['natives implementation exists','natives is exported from Capability212','studio capability consumer resolves exported API'];
}

function selfTestStudioExecution313(parse,html){
 const s=scripts(html),ast=parse(s.main.code,{ecmaVersion:'latest',sourceType:'module'});let fn=null;
 (function visit(n){if(!n||typeof n!=='object'||fn)return;if(n.type==='FunctionDeclaration'&&n.id?.name==='studioExecutionAllowed313'){fn=n;return;}for(const v of Object.values(n)){if(Array.isArray(v))for(const x of v)visit(x);else if(v&&typeof v==='object')visit(v);}})(ast);
 need(!!fn,'Studio execution transition gate missing');
 const sandbox={};require('node:vm').runInNewContext(s.main.code.slice(fn.start,fn.end)+';this.studioExecutionAllowed313=studioExecutionAllowed313;',sandbox,{timeout:3000});
 const allow=sandbox.studioExecutionAllowed313,checks=[
  allow('planned','prompt_prepared'),allow('prompt_prepared','production_started'),allow('production_started','result_returned'),allow('result_returned','asset_readback'),allow('studio_opened','runtime_test_pending'),allow('runtime_test_failed','repair_started'),allow('repair_started','production_started'),
  !allow('planned','completed'),!allow('result_returned','runtime_test_passed'),!allow('completed','failed'),allow('production_started','failed')
 ];
 need(checks.every(Boolean),'Studio execution state test failed: '+JSON.stringify(checks));
 return checks.length;
}

function selfTestOpenWorkEvidence149(parse,html){
 const main=scripts(html).main,ast=parse(main.code,{ecmaVersion:'latest',sourceType:'module'});
 let moduleNode=null;
 walk(ast,n=>{if(n.type==='VariableDeclarator'&&n.id?.name==='OpenWork305'&&n.init?.type==='CallExpression'&&n.init.callee?.type==='ArrowFunctionExpression')moduleNode=n.init.callee.body;});
 need(!!moduleNode,'OpenWork305 module missing');
 const wanted=new Set(['providerAction149','verifiedExecutionEvidence149','computedStatus149','finalize']);
 const found=new Map();
 walk(moduleNode,n=>{if(n.type==='FunctionDeclaration'&&wanted.has(n.id?.name))found.set(n.id.name,n);});
 need([...wanted].every(k=>found.has(k)),'Open-work evidence functions missing');
 const source=[...wanted].map(k=>main.code.slice(found.get(k).start,found.get(k).end)).join('\n')+
  ';this.providerAction149=providerAction149;this.verifiedExecutionEvidence149=verifiedExecutionEvidence149;this.computedStatus149=computedStatus149;';
 const sandbox={};require('node:vm').runInNewContext(source,sandbox,{timeout:3000});
 const verify=sandbox.verifiedExecutionEvidence149,computed=sandbox.computedStatus149;
 const req={quote:'Kannst du eine Anfrage über einen dieser Anbieter ausführen?',criterion:'Echte Anfrage an Novita oder Featherless'};
 const policy={wantsTest:true,noExec:false},id='req-provider-1';
 const good={origin:'model-call',toolId:'host:models',method:'generate',input:{provider:'novita',model:'test-model'},status:'returned',requestId:id,evidenceId:id,dataIncluded:true,resultHash:'a'.repeat(64),testReadbackVerified:true,data:{provider:'novita',status:'ok'}};
 const badReturn={...good,dataIncluded:false,resultHash:null};
 const registry={...good,toolId:'host:registry',method:'list',input:{},data:{capabilities:[]}};
 const checks=[
  {name:'zero test requests and zero evidence remain open',ok:verify(req,[],[],policy)===false},
  {name:'model claim without host request is rejected',ok:verify(req,[id],[],policy)===false},
  {name:'missing returned payload/hash is rejected',ok:verify(req,[id],[badReturn],policy)===false},
  {name:'registry listing is not a provider invocation',ok:verify(req,[id],[registry],policy)===false},
  {name:'provider invocation with request ID, readback and hash is supported',ok:verify(req,[id],[good],policy)===true},
  {name:'read-only task does not require external execution',ok:verify(req,[id],[registry],{wantsTest:false,noExec:true})===true},
  {name:'correct deterministic arithmetic is separately computed_verified',ok:computed({quote:'Prüfe folgende Berechnung: 847 × 936 − 28.475.'},'Ergebnis: 764.317')==='computed_verified'},
  {name:'incorrect arithmetic remains open',ok:computed({quote:'Prüfe folgende Berechnung: 847 × 936 − 28.475.'},'Ergebnis: 764.318')==='open'},
  {name:'arithmetic cannot satisfy a combined external provider test',ok:computed({quote:'Funktionstest mit Anbieteranfrage und Berechnung: 847 × 936 − 28.475.'},'Ergebnis: 764.317',policy)===null}
 ];
 const finalizeSource=main.code.slice(found.get('finalize').start,found.get('finalize').end);
 const finalizeChecks={provider:finalizeSource.includes('verifiedExecutionEvidence149(r,evidence,obs,pol)'),computed:finalizeSource.includes('computedStatus149(r,v?.answer,pol)'),separated:finalizeSource.includes("computed==='computed_verified'&&executionEvidence")};
 need(Object.values(finalizeChecks).every(Boolean),'Finalizer does not enforce the tested evidence helpers: '+JSON.stringify(finalizeChecks));
 const moduleSource=main.code.slice(moduleNode.start,moduleNode.end);
 need(moduleSource.includes("'computed_verified'")&&moduleSource.includes("['supported','computed_verified'].includes"),'computed_verified is not accepted by closeout accounting');
 need(moduleSource.includes("providerTesting=!qualityTesting&&providerAction149(a)"),'Provider detection must not bypass quality-report readback');
 need(checks.every(x=>x.ok),'Open-work evidence tests failed: '+JSON.stringify(checks));
 return checks;
}

function selfTest(parse,hash){
 const base='<html><body><script type="module">const Reason68=(()=>{function demo(x){return x+1;}return {demo};})();</script></body></html>';
 const identity={commit:'a'.repeat(40),tree:'b'.repeat(40),blob:'c'.repeat(40),sha256:hash(base)};
 const edit={function:'Reason68.demo',offset:base.indexOf('x+1'),before:'x+1',after:'x+2'};
 function pack(edits=[edit],overrides={}){let end=0,out='';for(const e of edits){out+=base.slice(end,e.offset)+e.after;end=e.offset+e.before.length;}out+=base.slice(end);const p={format:FORMAT,repository:REPOSITORY,branch:'main',path:'index.html',baseCommit:identity.commit,baseTree:identity.tree,baseBlob:identity.blob,baseSha256:identity.sha256,candidateSha256:hash(out),offsetUnit:'UTF-16',edits,validation:'static-only',...overrides};return {...p,packageSha256:hash(JSON.stringify(p))};}
 const checks=[];function check(name,fn){let ok=false;try{ok=!!fn()}catch{}checks.push({name,ok});}
 function rejected(p,declared){try{validatePatch(base,p,identity,parse,hash,declared);return false;}catch{return true;}}
 const pr={GITHUB_EVENT_NAME:'pull_request',GITHUB_BASE_REF:'main',GITHUB_REF:'refs/pull/34/merge',GITHUB_SHA:identity.commit};
 check('PR mode requires explicit opt-in',()=>!candidateRun(pr,[])&&candidateRun(pr,['--candidate']));
 for(const [key,value] of Object.entries({GITHUB_EVENT_NAME:'workflow_dispatch',GITHUB_BASE_REF:'other',GITHUB_REF:'refs/heads/main',GITHUB_SHA:''})){
  check('PR mode rejects invalid '+key,()=>{
   try{candidateRun({...pr,[key]:value},['--candidate']);return false;}catch{return true;}
  });
 }
 check('valid patch',()=>validatePatch(base,pack(),identity,parse,hash).functions[0]==='Reason68.demo');
 check('wrong package digest',()=>rejected({...pack(),packageSha256:'0'.repeat(64)}));
 check('wrong declared digest',()=>rejected(pack(),'0'.repeat(64)));
 check('stale commit',()=>rejected(pack([edit],{baseCommit:'d'.repeat(40)})));
 check('wrong candidate digest',()=>rejected(pack([edit],{candidateSha256:'0'.repeat(64)})));
 check('wrong original anchor',()=>rejected(pack([{...edit,before:'x+9'}])));
 check('unapproved target',()=>rejected(pack([{...edit,function:'Source234.demo'}])));
 check('outside function',()=>rejected(pack([{...edit,offset:0,before:'<html>',after:'<html >'}])));
 check('duplicate edit',()=>rejected(pack([edit,edit])));
 check('new privileged reference',()=>rejected(pack([{...edit,after:'fetch(x)'}])));
 check('invalid JavaScript',()=>rejected(pack([{...edit,after:'x+('}])));
 check('HTML closing tag',()=>rejected(pack([{...edit,after:'"</script>"'}])));
 const sig=base.indexOf('demo(x)')+5;
 check('changed function signature',()=>rejected(pack([{function:'Reason68.demo',offset:sig,before:'x',after:'y'}])));
 check('extra package field',()=>rejected({...pack(),extra:true}));
 need(checks.every(c=>c.ok),'Independent validator self-test failed: '+JSON.stringify(checks));return checks;
}

// Only the read-only candidate workflow opts into PR merge refs. Never use
// a PR report as evidence from the independent main validation workflow.
function candidateRun(env,argv){
 if(!argv.includes('--candidate'))return false;
 need(env.GITHUB_EVENT_NAME==='pull_request'&&env.GITHUB_BASE_REF==='main'&&
      /^refs\/pull\/[1-9]\d*\/merge$/.test(env.GITHUB_REF)&&hex40.test(env.GITHUB_SHA),
      'Expected pull request merge ref targeting main');
 return true;
}
module.exports={validatePatch,selfTest,parseAll,scripts,need,candidateRun};
if(require.main===module){
const fs=require('node:fs'),crypto=require('node:crypto'),vm=require('node:vm'),cp=require('node:child_process');
const hash=s=>crypto.createHash('sha256').update(s,'utf8').digest('hex');
const git=(...args)=>cp.execFileSync('git',args,{encoding:'utf8',maxBuffer:5*1024*1024}).trim();
const report={schema:'fidorla-validation-1',validator:'2.3.383',runId:process.env.GITHUB_RUN_ID||null,runAttempt:process.env.GITHUB_RUN_ATTEMPT||null,commit:null,event:process.env.GITHUB_EVENT_NAME||'local',state:'failed',checks:[],scope:'Static validation; no candidate execution or deployment.'};
try{
 const original=fs.readFileSync('index.html','utf8'),sw=fs.readFileSync('sw.js','utf8');
 const sha=git('rev-parse','HEAD');report.commit=sha;
 need(!process.env.GITHUB_SHA||process.env.GITHUB_SHA===sha,'Checkout SHA mismatch');
 const candidate=candidateRun(process.env,process.argv.slice(2));
 if(candidate){
  report.schema='fidorla-candidate-validation-1';
  report.releaseAuthorized=false;
 }else need(!process.env.GITHUB_REF||process.env.GITHUB_REF==='refs/heads/main','Trusted main ref required');
 const identity={commit:sha,tree:git('rev-parse','HEAD^{tree}'),blob:git('rev-parse','HEAD:index.html'),sha256:hash(original)};
 const raw=Buffer.from(original,'utf8'),gitBlob=crypto.createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex');
 need(gitBlob===identity.blob,'Checkout bytes differ from Git blob');
 report.original=identity;
 const vendor=scripts(original).rows.filter(x=>/\bid\s*=\s*["']studio79-acorn["']/i.test(x.attr));
 need(vendor.length===1,'Trusted bundled parser missing');
 const sandbox={};vm.runInNewContext(vendor[0].code,sandbox,{timeout:5000});
 need(typeof sandbox.acorn?.parse==='function','Trusted parser did not initialize');
 const parse=sandbox.acorn.parse;
 report.selfTests=selfTest(parse,hash);
 report.studioExecutionTests=selfTestStudioExecution313(parse,original);
 report.capabilityNativesTests=selfTestCapabilityNativesExport(parse,original);
 report.openWorkEvidenceTests=selfTestOpenWorkEvidence149(parse,original);
 parseAll(original,parse);parse(sw,{ecmaVersion:'latest',sourceType:'script'});
 const version=sw.match(/const CACHE\s*=\s*['"]fidorla-v([^'"]+)['"]/)?.[1];
 need(version===report.validator&&original.includes('<title>Fidorla '+version+' ')&&
      original.includes('<strong>FIDORLA <small style="font-size:.7em">'+version+'</small>')&&
      !original.includes('__FIDORLA_VERSION__'),'HTML/Service Worker version mismatch');
 report.htmlVersion=version;report.checks.push('checkout identity and blob integrity','trusted validator self-tests','baseline inline scripts and Service Worker parsed','HTML/cache version consistency');
 if(report.event==='workflow_dispatch'){
  const event=JSON.parse(fs.readFileSync(process.env.GITHUB_EVENT_PATH,'utf8')),rawPatch=event.inputs?.patch_json,declared=event.inputs?.package_sha256;
  need(typeof rawPatch==='string'&&Buffer.byteLength(rawPatch,'utf8')<=60000&&typeof declared==='string'&&hex64.test(declared),'Patch input budget or hash');
  const p=JSON.parse(rawPatch);report.requestedPackageSha256=declared;
  const result=validatePatch(original,p,identity,parse,hash,declared);report.patch=result;report.checks.push(...result.checks);
 }else need(candidate||report.event==='push'||report.event==='local','Unsupported event');
 report.state='passed';
}catch(e){report.error=String(e?.message||e).slice(0,1000);process.exitCode=1;}
finally{fs.writeFileSync('validation-report.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report,null,2));if(process.env.GITHUB_STEP_SUMMARY)fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY,'## Fidorla '+(report.event==='pull_request'?'candidate regression':'validation')+'\n\nState: **'+report.state+'**\n\nCommit: '+(report.commit||'unknown')+'\n\nPackage: '+(report.patch?.packageSha256||report.requestedPackageSha256||'baseline')+'\n\nStatic checks only; no candidate execution or deployment.\n');}

}
