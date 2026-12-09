'use strict';
// Live probe with fixed public queries only; no secrets, model, or project data.
const fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto'),verify=require('./verify.cjs');
const origin='https://jimborne-png.github.io';
const report={schema:'web-research-live-1',state:'unconfirmed',scope:'Real public API GETs using a browser Origin header; Node transport, not a browser or model test.',providers:[]};
(async()=>{
 try{
  const s=verify.scripts(fs.readFileSync('index.html','utf8')),v=s.rows.filter(x=>/\bid\s*=\s*["']studio79-acorn["']/i.test(x.attr));
  verify.need(v.length===1,'Trusted parser missing');const parser={};vm.runInNewContext(v[0].code,parser,{timeout:5000});
  const ast=parser.acorn.parse(s.main.code,{ecmaVersion:'latest',sourceType:'module'}),ds=ast.body.filter(x=>x.type==='VariableDeclaration').flatMap(x=>x.declarations).filter(d=>d.id.name==='WebResearch307');
  verify.need(ds.length===1,'Module missing');
  const headersByProvider=new Map();
  const box={URL,URLSearchParams,TextEncoder,TextDecoder,AbortController,setTimeout,clearTimeout,crypto:{randomUUID:()=>crypto.randomUUID()},isNonSensitiveWorkText:x=>typeof x==='string',Local65:{allowed(){}},FidorlaProjects:{id:()=>'probe'},Modal:{confirm:async()=>true},fetch:async(url,opts)=>{
   const response=await fetch(url,{...opts,headers:{...opts.headers,Origin:origin,'User-Agent':'Fidorla public research integration test'}});
   headersByProvider.set(new URL(url).hostname,{http:response.status,allowOrigin:response.headers.get('access-control-allow-origin')});return response;
  }};
  vm.createContext(box);vm.runInContext('const '+s.main.code.slice(ds[0].start,ds[0].end)+';this.web=WebResearch307;',box,{timeout:5000});
  const queries=[['wiki-de','Photovoltaik'],['wiki-en','Photovoltaics'],['crossref','photovoltaic solar cell efficiency'],['europe-pmc','malaria vaccine'],['github','javascript parser'],['news-context','climate'],['news-index','climate']];
  for(const [provider,query] of queries){
   const result=await box.web.collect({query,providers:[provider]});const a=result.attempts[0],host=new URL(box.web.endpoint(provider,query)).hostname,h=headersByProvider.get(host)||{};
   report.providers.push({provider,query,status:a?.state||'unconfirmed',count:result.sources.length,http:h.http??null,allowOrigin:h.allowOrigin??null,corsHeaderCompatible:h.allowOrigin==='*'||h.allowOrigin===origin,sourceTypes:[...new Set(result.sources.map(x=>x.kind))],firstSource:result.sources[0]?{title:result.sources[0].title,url:result.sources[0].url}:null,...(a?.error?{error:a.error}:{})});
  }
  report.state=report.providers.every(x=>x.status==='hits'&&x.corsHeaderCompatible)?'passed':report.providers.some(x=>x.status==='hits')?'partial':'unavailable';
 }catch(e){report.error=String(e.message||e).slice(0,500);process.exitCode=1;}
 finally{fs.writeFileSync('web-research-live-report.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report,null,2));}
})();
