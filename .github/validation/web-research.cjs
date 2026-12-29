'use strict';
const fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto'),verify=require('./verify.cjs');
const report={schema:'web-research-307-tests',state:'failed',rows:[],scope:'Actual extracted module, mocked HTTP/UI/model; no live provider or browser test.'};
(async()=>{
 try{
  const html=fs.readFileSync('index.html','utf8'),s=verify.scripts(html),vendor=s.rows.filter(x=>/\bid\s*=\s*["']studio79-acorn["']/i.test(x.attr));
  verify.need(vendor.length===1,'Trusted parser missing');const parser={};vm.runInNewContext(vendor[0].code,parser,{timeout:5000});
  const ast=parser.acorn.parse(s.main.code,{ecmaVersion:'latest',sourceType:'module'}),ds=ast.body.filter(x=>x.type==='VariableDeclaration').flatMap(x=>x.declarations).filter(d=>d.id.name==='WebResearch307');
  verify.need(ds.length===1,'Research module must be visible to main UI');
  const calls=[],modelCalls=[],confirmations=[];let consent=true,offline=false,project='p',responseMode='normal',hasText=true;
  const wiki={query:{pages:[{pageid:123,index:1,title:'Photovoltaik',extract:'Solarzellen wandeln Licht in elektrische Energie um.',revisions:[{revid:456,timestamp:'2025-01-01T00:00:00Z'}]}]}};
  const cross={message:{items:[{DOI:'10.1234/abc',title:['Solar study'],abstract:'<p>Measured conversion efficiency under laboratory conditions.</p>',published:{'date-parts':[[2024,2,1]]}}]}};
  const epmc={resultList:{result:[{id:'123',source:'MED',doi:'10.1234/abc',title:'Solar study',abstractText:'Measured conversion efficiency under laboratory conditions.',firstPublicationDate:'2024-02-01'}]}};
  const gh={items:[{full_name:'owner/project',description:'Project for analyzing solar data.',pushed_at:'2025-01-01'}]};
  const sandbox={URL,URLSearchParams,TextEncoder,TextDecoder,AbortController,setTimeout,clearTimeout,crypto:{randomUUID:()=>crypto.randomUUID()},isNonSensitiveWorkText:x=>typeof x==='string'&&!/passwort|api.key|bearer/i.test(x),Local65:{allowed:()=>{if(offline)throw Error('offline');}},FidorlaProjects:{id:()=>project},Modal:{confirm:async(t,o)=>{confirmations.push({t,details:o.details});return typeof consent==='function'?consent(t):consent;}},Router:{hasText:()=>hasText,ask:async(system,payload)=>{modelCalls.push({system,payload});return JSON.stringify({findings:[{claim:'Solarzellen wandeln Licht um.',evidence:[{id:'S1',quote:'Solarzellen wandeln Licht in elektrische Energie um.'}]}],open:['Wirkungsgrad?'],followup:['solar conversion efficiency']});}},fetch:async(url,opts)=>{
   calls.push({url,opts});if(responseMode==='failure')return {ok:false,status:503};const host=new URL(url).hostname,j=host.includes('wikipedia')?wiki:host==='api.crossref.org'?cross:host==='www.ebi.ac.uk'?epmc:gh;
   const bytes=new TextEncoder().encode(JSON.stringify(j));let used=false;
   return {ok:true,status:200,body:{getReader:()=>({read:async()=>used?{done:true}:(used=true,{done:false,value:bytes}),releaseLock(){},cancel:async()=>{}})}};
  }};
  vm.createContext(sandbox);vm.runInContext('const '+s.main.code.slice(ds[0].start,ds[0].end)+';this.web=WebResearch307;',sandbox,{timeout:5000});const w=sandbox.web;
  const check=async(name,fn)=>{try{report.rows.push({name,ok:!!await fn()});}catch(e){report.rows.push({name,ok:false,error:String(e.message||e).slice(0,200)});}};
  const reject=async fn=>{try{await fn();return false;}catch{return true;}};
  await check('Chat routing and unrelated command',()=>w.command('Recherchiere Photovoltaik')==='Photovoltaik'&&w.command('Webrecherche: Solar')==='Solar'&&w.command('Hallo')===null&&w.command('Solar',true)==='Solar');
  await check('Fixed endpoints and private input rejection',async()=>new URL(w.endpoint('crossref','solar')).hostname==='api.crossref.org'&&await reject(()=>w.endpoint('other','solar'))&&await reject(()=>w.queryTerms('github_pat_secret'))&&await reject(()=>w.queryTerms('mail a@b.de'))&&await reject(()=>w.queryTerms('https://example.com')));
  await check('Wikipedia extract and revision identity',()=>{const r=w.extract('wiki-de',wiki)[0];return r.text.includes('Solarzellen')&&r.kind==='article-extract'&&r.url.endsWith('oldid=456');});
  await check('Abstract vs metadata and DOI deduplication',()=>{const a=w.extract('crossref',cross),b=w.extract('europe-pmc',epmc),r=w.merge([],a.concat(b));return r.length===1&&r[0].kind==='abstract'&&r[0].alsoFound.length===2&&w.extract('crossref',{message:{items:[{DOI:'10.1234/x',title:['Only title']}]}})[0].kind==='metadata';});
  await check('Repository description not proof of function',()=>w.extract('github',gh)[0].kind==='repository-description');
  await check('Quote binding rejects invented IDs and quotes',()=>{const rows=w.merge([],w.extract('wiki-de',wiki));const v=w.validateAnalysis({findings:[{claim:'valid',evidence:[{id:'S1',quote:'Solarzellen wandeln Licht in elektrische Energie um.'}]},{claim:'fake',evidence:[{id:'S1',quote:'This is a made up quotation.'}]},{claim:'fake id',evidence:[{id:'S99',quote:rows[0].text}]}],open:[],followup:[]},rows);return v.findings.length===1&&v.discarded===2;});
  await check('Denied and offline searches never hit network',async()=>{calls.length=0;consent=false;const a=await w.collect({query:'solar'});consent=true;offline=true;const b=await reject(()=>w.collect({query:'solar'}));offline=false;return a.state==='declined'&&b&&calls.length===0;});
  await check('Actual multi-source path, no cookies and bounded results',async()=>{calls.length=0;const r=await w.collect({query:'solar'});return r.state==='sources-retrieved'&&r.attempts.length===4&&r.sources.length===3&&calls.every(x=>x.opts.method==='GET'&&x.opts.credentials==='omit'&&x.opts.redirect==='error');});
  await check('Two-round constructive run and separate model permission',async()=>{calls.length=0;modelCalls.length=0;confirmations.length=0;const r=await w.run('solar',undefined,'p');return r.state==='analyzed'&&r.attempts.length===8&&r.analysis.findings.length===1&&modelCalls.length===2&&confirmations.length===3&&!modelCalls[0].payload.includes('history')&&w.format(r).includes('Abrufprotokoll');});
  await check('No model permission leaves sources available',async()=>{modelCalls.length=0;consent=t=>!t.includes('Text-KI-Anbieter');const r=await w.run('solar',undefined,'p');consent=true;return r.state==='sources-retrieved'&&r.sources.length>0&&modelCalls.length===0;});
  await check('Provider failure is not fabricated evidence',async()=>{responseMode='failure';const r=await w.collect({query:'solar'});responseMode='normal';return r.state==='unavailable'&&r.sources.length===0&&r.attempts.every(x=>x.state==='unavailable');});
  await check('Project switch and abort prevent external requests',async()=>{calls.length=0;const c=new AbortController();c.abort();return await reject(()=>w.collect({query:'solar'},c.signal))&&await reject(()=>w.collect({query:'solar'},undefined,'wrong'))&&calls.length===0;});
  const ads=ast.body.filter(x=>x.type==='VariableDeclaration').flatMap(x=>x.declarations).filter(d=>d.id.name==='AutoWeb308');
  verify.need(ads.length===1,'Automatic research module missing');
  sandbox.Local65.offline=()=>offline;
  sandbox.WebResearch307=w;
  vm.runInContext('const '+s.main.code.slice(ads[0].start,ads[0].end)+';this.auto=AutoWeb308;',sandbox,{timeout:5000});
  const auto=sandbox.auto;
  await check('Current question automatically triggers research without command',()=>{const r=auto.decide('Wer ist aktuell Bundeskanzler?',{intent:'CHAT',answer:'draft'});return r.needed&&r.current&&r.query==='Bundeskanzler';});
  await check('Ordinary uncertain topic automatically triggers research',()=>{const r=auto.decide('Was ist ein Quasikristall?',{intent:'CHAT',researchNeeded:true,researchTerm:'Quasikristall'});return r.needed&&!r.current&&r.query==='Quasikristall';});
  await check('Known stable questions and tool actions do not trigger',()=>!auto.decide('Was ist Wasser?',{intent:'CHAT'}).needed&&!auto.decide('Aktuell Werkzeug bauen',{intent:'BUILD_TOOL',researchNeeded:true}).needed);
  await check('Explicit prohibition and personal facts never sent',()=>!!auto.decide('Wer ist aktuell Präsident? Keine Webrecherche.',{intent:'CHAT'}).blocked&&!!auto.decide('Wie geht es meiner Frau heute?',{intent:'CHAT'}).blocked);
  await check('News endpoint and metadata distinction',()=>{const data={articles:[{title:'Recent news',url:'https://example.org/article',context:'A concrete public news sentence.',seendate:'20261206T150000Z'}]},r=w.extract('news-context',data)[0],m=w.extract('news-index',data)[0];return new URL(w.endpoint('news-context','solar power')).hostname==='api.gdeltproject.org'&&r.kind==='news-excerpt'&&r.indexedAt==='20261206T150000Z'&&r.date===null&&m.kind==='metadata'&&!m.text;});
  await check('Public terms preauthorized, off respected',async()=>{calls.length=0;confirmations.length=0;const p={intent:'CHAT',researchNeeded:true,researchTerm:'solar'};await auto.resolve('Was ist solar?',p);await auto.resolve('Was ist solar?',p);const ok=confirmations.length===0&&calls.length===8;auto.configure('off','p');const before=calls.length;await auto.resolve('Was ist solar?',p);auto.configure('on','p');return ok&&calls.length===before;});
  await check('No private or credential-bearing query',async()=>{calls.length=0;for(const q of ['mein Wohnort Berlin','Chatbeitrag C84','Token abc','vertrauliche Akte','Wiesenweg 17','+49 123 456 789'])if(!await reject(()=>w.run(q,undefined,'p')))return false;return !calls.length;});
  await check('Minimize question before external lookup',()=>auto.decide('Wer ist aktuell Bundeskanzler? Viele Grüße von Ada',{intent:'CHAT',researchNeeded:true,researchTerm:'Ada'}).query==='Bundeskanzler');
  await check('No ungrounded model search term',()=>!auto.decide('Was ist ein Prisma?',{intent:'CHAT',researchNeeded:true,researchTerm:'Geheimbegriff'}).needed);
  await check('Reject unrelated, undated and future news',()=>{const row={kind:'news-excerpt',text:'Forschung über Solar',indexedAt:new Date().toISOString()};return auto.eligibleRows([row,{...row,text:'Andere'},{...row,indexedAt:''},{...row,indexedAt:'20990101T000000Z'}],true,'Solar').length===1;});

  await check('Unavailable current information never echoes guessed draft',async()=>{auto.configure('on','p');responseMode='failure';const r=await auto.resolve('Wer ist aktuell Präsident?',{intent:'CHAT',answer:'GUESS_123'});responseMode='normal';return !r.includes('GUESS_123')&&r.includes('nicht belastbar');});
  verify.need(report.rows.every(x=>x.ok),'Web research tests failed');report.state='passed';
 }catch(e){report.error=String(e.message||e).slice(0,500);process.exitCode=1;}
 finally{fs.writeFileSync('web-research-report.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report,null,2));}
})();
