'use strict';
// Deliberately small, data-only AST interpreter. No eval of candidate source,
// no host objects, network, filesystem, dynamic property invocation or JS globals.
const fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto'),cp=require('node:child_process'),verify=require('./verify.cjs');
const {reconstruct}=require('./stage.cjs'),need=verify.need;
const hash=x=>crypto.createHash('sha256').update(x,'utf8').digest('hex');
const builtins=new Set(['Array.isArray','Math.abs','Math.floor','Math.max','Number','Number.isFinite','String','Error','arr','size']);
const forbidden=new Set(['constructor','prototype','__proto__','caller','callee','arguments']);
function evaluate(fn,args){
 let fuel=10000;
 const tick=()=>need(--fuel>0,'Interpreter step budget');
 const key=k=>{need((typeof k==='string'||typeof k==='number')&&!forbidden.has(String(k)),'Unsupported property');return String(k);};
 const own=(o,k)=>{k=key(k);need(o!==null&&o!==undefined,'Invalid member');if(typeof o==='string'&&k==='length')return o.length;if(Array.isArray(o)&&k==='length')return o.length;return Object.hasOwn(Object(o),k)?o[k]:undefined;};
 const root=Object.create(null),bind=(e,n,v)=>{need(n.type==='Identifier'&&!forbidden.has(n.name),'Unsupported binding');e[n.name]=v;};
 const read=(e,n)=>{need(n in e,'Unsupported identifier '+n);return e[n];};
 const prop=(n,e)=>n.computed?ex(n.property,e):n.property.name;
 const marker=Symbol('arrow'),err=Symbol('expected error');
 function invoke(n,e){
  const c=n.callee;
  let name=c.type==='Identifier'?c.name:c.type==='MemberExpression'&&!c.computed&&c.object.type==='Identifier'?c.object.name+'.'+c.property.name:'';
  const a=n.arguments.map(x=>ex(x,e));
  if(builtins.has(name)){
   switch(name){
    case 'Array.isArray':return Array.isArray(a[0]);
    case 'Math.abs':return Math.abs(a[0]);case 'Math.floor':return Math.floor(a[0]);case 'Math.max':return Math.max(...a);
    case 'Number':return Number(a[0]);case 'Number.isFinite':return Number.isFinite(a[0]);case 'String':return String(a[0]);
    case 'Error':return {[err]:String(a[0])};case 'arr':return Array.isArray(a[0])?a[0]:[];case 'size':return JSON.stringify(a[0]??null).length;
   }
  }
  need(c.type==='MemberExpression'&&!c.computed,'Unsupported call');
  const o=ex(c.object,e),m=c.property.name;
  if(typeof o==='string'&&m==='replace'){need(a.length===2&&a.every(x=>typeof x==='string'),'Only literal string replacement');return o.replace(a[0],a[1]);}
  if(Array.isArray(o)&&m==='push'){need(o.length<100&&a.length===1,'Array budget');return o.push(a[0]);}
  if(Array.isArray(o)&&['every','some','filter'].includes(m)){need(o.length<=100&&a.length===1&&a[0]?.[marker],'Unsupported array callback');const cb=a[0];return Array.prototype[m].call(o,(x,i)=>{tick();const local=Object.create(cb.env);cb.node.params.forEach((p,j)=>bind(local,p,[x,i][j]));return ex(cb.node.body,local);});}
  throw Error('Unsupported member call '+m);
 }
 function ex(n,e){
  tick();need(n&&typeof n.type==='string','Invalid expression');
  switch(n.type){
   case 'Literal':need(!n.regex&&!n.bigint,'Unsupported literal');return n.value;
   case 'Identifier':return read(e,n.name);
   case 'ChainExpression':return ex(n.expression,e);
   case 'MemberExpression':{const o=ex(n.object,e);if(n.optional&&o==null)return undefined;return own(o,prop(n,e));}
   case 'ArrowFunctionExpression':need(n.body.type!=='BlockStatement'&&!n.async,'Unsupported callback');return {[marker]:true,node:n,env:e};
   case 'ObjectExpression':{const o=Object.create(null);for(const p of n.properties){need(p.type==='Property'&&p.kind==='init'&&!p.method,'Unsupported object member');const k=key(p.computed?ex(p.key,e):p.key.type==='Identifier'?p.key.name:p.key.value);o[k]=ex(p.value,e);}return o;}
   case 'ArrayExpression':return n.elements.map(x=>ex(x,e));
   case 'CallExpression':return invoke(n,e);
   case 'AssignmentExpression':{need(n.left.type==='Identifier'&&n.operator==='+='&&Object.hasOwn(e,n.left.name),'Unsupported assignment');const v=read(e,n.left.name)+ex(n.right,e);e[n.left.name]=v;return v;}
   case 'UnaryExpression':{const a=ex(n.argument,e);switch(n.operator){case '!':return !a;case 'typeof':return typeof a;case '-':return -a;case '+':return +a;default:throw Error('Unsupported unary');}}
   case 'LogicalExpression':{const a=ex(n.left,e);if(n.operator==='&&')return a&&ex(n.right,e);if(n.operator==='||')return a||ex(n.right,e);if(n.operator==='??')return a??ex(n.right,e);throw Error('Unsupported logical');}
   case 'ConditionalExpression':return ex(n.test,e)?ex(n.consequent,e):ex(n.alternate,e);
   case 'BinaryExpression':{const a=ex(n.left,e),b=ex(n.right,e);switch(n.operator){case '===':return a===b;case '!==':return a!==b;case '>':return a>b;case '<':return a<b;case '>=':return a>=b;case '<=':return a<=b;case '+':return a+b;case '-':return a-b;case '*':return a*b;case '/':return a/b;case 'in':return b!=null&&Object.hasOwn(Object(b),key(a));default:throw Error('Unsupported binary '+n.operator);}}
   default:throw Error('Unsupported expression '+n.type);
  }
 }
 function stmt(n,e){tick();switch(n.type){
  case 'BlockStatement':for(const s of n.body){const r=stmt(s,e);if(r)return r;}return null;
  case 'VariableDeclaration':need(n.kind==='const'||n.kind==='let','Unsupported declaration');for(const d of n.declarations)bind(e,d.id,ex(d.init,e));return null;
  case 'IfStatement':return ex(n.test,e)?stmt(n.consequent,e):n.alternate?stmt(n.alternate,e):null;
  case 'ExpressionStatement':ex(n.expression,e);return null;
  case 'ForOfStatement':{need(n.left.type==='VariableDeclaration'&&n.left.declarations.length===1&&!n.await,'Unsupported iteration');const xs=ex(n.right,e);need(Array.isArray(xs)&&xs.length<=100,'Iteration budget');for(const x of xs){tick();bind(e,n.left.declarations[0].id,x);const r=stmt(n.body,e);if(r)return r;}return null;}
  case 'ReturnStatement':return {returned:true,value:n.argument?ex(n.argument,e):undefined};
  case 'ThrowStatement':{const v=ex(n.argument,e);need(v?.[err]!==undefined,'Unsupported throw');return {thrown:true,message:v[err]};}
  default:throw Error('Unsupported statement '+n.type);
 }}
 need(fn.type==='FunctionDeclaration'&&!fn.async&&!fn.generator,'Unsupported function');
 fn.params.forEach((p,i)=>bind(root,p,args[i]));
 const result=stmt(fn.body,root);need(result,'Missing result');
 if(result.thrown)return {kind:'throw',message:result.message};
 return {kind:'value',value:result.value};
}
const value=x=>({kind:'value',value:x}),throws=message=>({kind:'throw',message});
const range='Zahl außerhalb des lokalen Rechenbereichs.';
const status=(overrides={})=>({id:null,state:'unbekannt',historical:true,technicalGoals:0,confirmedGoals:0,complete:false,receipts:0,...overrides});
const suites={
 'Context211.take':[
  [[['a','b'],10],value(['a','b'])],[[['a','b'],6],value(['a'])],[[['oversized','a'],6],value(['a'])],[[[],2],value([])],[[null,100],value([])]],
 'Context211.shape':[
  [[null],value('')],[[[]],value('')],[[{currentUserMessage:'a',context:{}}],value('main')],[[{currentUserMessage:'a',history:[],work:{}}],value('creative')],[[{task:'a',tools:[],history:[],work:{}}],value('select')],[[{task:'a',tools:[],history:[]}],value('')]],
 'Context211.cap':[
  [['groq',1800,0],value(20000)],[['gemini',1800,0],value(64000)],[['unknown',1800,0],value(24000)],[['groq',2800,1],value(12060)],[['groq',1800,2],value(8600)],[['groq',100000,2],value(6000)]],
 'Local65.num':[
  [['1,25'],value(1.25)],[['-4'],value(-4)],[['0'],value(0)],[['1000000000000'],value(1e12)],[['1000000000001'],throws(range)],[['abc'],throws(range)]],
 'Memory233.orderStatus':[
  [[{}],value(status())],
  [[{id:'a',state:'offen',plan:{goals:['g']},progress:[{key:'g',done:true,requestId:'r'}],receipts:[]}],value(status({id:'a',state:'offen',historical:false,technicalGoals:1}))],
  [[{id:'a',state:'offen',plan:{goals:['g']},progress:[{key:'g',done:true,requestId:'r'}],receipts:[{id:'r'}]}],value(status({id:'a',state:'offen',historical:false,technicalGoals:1,confirmedGoals:1,complete:true,receipts:1}))],
  [[{id:'a',state:'Modell meldet Ziel erreicht',plan:{goals:['g','h']},progress:[{key:'g',done:true,requestId:'r'}],receipts:[{id:'r'}]}],value(status({id:'a',state:'Modell meldet Ziel erreicht',technicalGoals:2,confirmedGoals:1,receipts:1}))]]
};
function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function runCases(fn,cases){return cases.map(([args,expected],i)=>{try{const actual=evaluate(fn,JSON.parse(JSON.stringify(args)));return {case:i+1,ok:same(actual,expected),expected,actual};}catch(e){return {case:i+1,ok:false,expected,error:String(e.message||e).slice(0,200)};}});}
function getTargets(html,parse){
 const m=verify.scripts(html).main,ast=parse(m.code,{ecmaVersion:'latest',sourceType:'module'}),out=new Map();
 for(const x of ast.body)if(x.type==='VariableDeclaration')for(const d of x.declarations){const root=d.id.name;if(!root||d.init?.type!=='CallExpression')continue;for(const f of d.init.callee?.body?.body||[])if(f.type==='FunctionDeclaration'&&Object.hasOwn(suites,root+'.'+f.id.name))out.set(root+'.'+f.id.name,f);}
 return out;
}
const report={schema:'fidorla-functional-regression-1',state:'failed',coverage:'none',scope:'Independent fixed expected values, actual source AST, restricted data-only interpreter. Not browser/runtime coverage or release authorization.',selfTests:[],baseline:[],candidate:[],uncovered:[]};
try{
 const original=fs.readFileSync('index.html','utf8'),git=(...args)=>cp.execFileSync('git',args,{encoding:'utf8'}).trim();
 const identity={commit:git('rev-parse','HEAD'),tree:git('rev-parse','HEAD^{tree}'),blob:git('rev-parse','HEAD:index.html'),sha256:hash(original)};
 report.original=identity;need(!process.env.GITHUB_SHA||process.env.GITHUB_SHA===identity.commit,'Checkout mismatch');
 const vendor=verify.scripts(original).rows.filter(x=>/\bid\s*=\s*["']studio79-acorn["']/i.test(x.attr));need(vendor.length===1,'Trusted parser missing');
 const sandbox={};vm.runInNewContext(vendor[0].code,sandbox,{timeout:5000});const parse=sandbox.acorn.parse;
 const parseFn=s=>parse(s,{ecmaVersion:'latest'}).body[0];
 const self=(name,ok)=>report.selfTests.push({name,ok});
 self('intentional regression rejected',!runCases(parseFn('function n(x){return 0;}'),[[[2],value(2)]])[0].ok);
 self('host access rejected',!runCases(parseFn('function n(x){return process.env;}'),[[[2],value(2)]])[0].ok);
 self('constructor access rejected',!runCases(parseFn('function n(x){return x.constructor;}'),[[[{}],value(2)]])[0].ok);
 self('unsupported loop rejected',!runCases(parseFn('function n(x){while(true){}return x;}'),[[[2],value(2)]])[0].ok);
 need(report.selfTests.every(x=>x.ok),'Interpreter guard self-tests failed');
 const base=getTargets(original,parse);
 for(const [name,cases] of Object.entries(suites)){need(base.has(name),'Baseline target missing: '+name);report.baseline.push({function:name,rows:runCases(base.get(name),cases)});}
 need(report.baseline.every(x=>x.rows.every(r=>r.ok)),'Baseline functional tests failed');
 const pr=verify.candidateRun(process.env,process.argv.slice(2));
 const event=process.env.GITHUB_EVENT_NAME||'local';let candidate=original,changed=[];
 if(event==='workflow_dispatch'){
  const e=JSON.parse(fs.readFileSync(process.env.GITHUB_EVENT_PATH,'utf8')),raw=e.inputs?.patch_json,declared=e.inputs?.package_sha256;
  need(typeof raw==='string'&&Buffer.byteLength(raw,'utf8')<=60000&&typeof declared==='string','Patch input invalid');
  const p=JSON.parse(raw),validated=verify.validatePatch(original,p,identity,parse,hash,declared);candidate=reconstruct(original,p.edits);changed=validated.functions;
  report.packageSha256=p.packageSha256;report.candidateSha256=p.candidateSha256;
 }else need(pr||event==='push'||event==='local','Unsupported event');
 const next=getTargets(candidate,parse);
 for(const [name,cases] of Object.entries(suites)){need(next.has(name),'Candidate target missing: '+name);report.candidate.push({function:name,changed:changed.includes(name),rows:runCases(next.get(name),cases)});}
 report.uncovered=changed.filter(n=>!Object.hasOwn(suites,n));report.coverage=event!=='workflow_dispatch'?'baseline-only':report.uncovered.length?'partial':'all-changed-functions-have-fixtures';
 need(report.candidate.every(x=>x.rows.every(r=>r.ok)),'Candidate regression or unsupported AST');
 report.state='passed';report.releaseAuthorized=false;
}catch(e){report.error=String(e.message||e).slice(0,1000);process.exitCode=1;}
finally{fs.writeFileSync('functional-regression-report.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report,null,2));}
