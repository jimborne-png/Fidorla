"""P39. Chromium, IndexedDB and normal chat dispatch. No external models."""
import importlib.util
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

spec=importlib.util.spec_from_file_location('browser',Path(__file__).with_name('p34-browser.py'))
h=importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
src=Path('index.html').read_text().replace('MainMenu80.mount();','window.jobs=FidorlaTaskMemory304;window.projects=FidorlaProjects;MainMenu80.mount();')
def chat(q):
    row,calls=h.submit(q)
    assert not calls
    return row['t']
def phase(i):
    return h.ev('async i=>(await jobs.inventory()).find(x=>x.id===i)?.phase',i)
def project(p):
    h.ev("""async p=>{
      const r=await T.Storage.get('memory','projects:v1');
      if(!r.value.projects.some(x=>x.id===p))r.value.projects.push({...structuredClone(r.value.projects[0]),id:p,tasks:[]});
      r.value.active=p;await T.Storage.put('memory',r);
    }""",p)
    h.page.reload()
    h.wait('window.ready')
    assert h.ev('projects.id()')==p

with sync_playwright() as pw,tempfile.TemporaryDirectory() as profile:
    h.pw=pw
    h.boot(profile,src)
    a,b,d,size=h.ev("""async()=>{
      const put=(id,value)=>T.Storage.put('memory',{id,value});
      await put('task-memory:v1',{version:2,tasks:[{id:'a'.repeat(24),project:'legacy',request:'Historische Akte',phase:'execution',partialOutput:'ALT'}]});
      await put('source234:checkpoint:legacy',{project:'legacy',task:'Entwicklung Orion',state:'open',priorFindings:[],github:false});
      await put('order230:legacy:'+'b'.repeat(36),{id:'b'.repeat(36),task:'Kette',state:'angehalten'});
      const prep=t=>jobs.prepare('',t,500,{development:true});
      const a=await prep('Programmiere eine Uhr');
      await jobs.finish(a,'Uhr-ALT',null);
      const b=await prep('Programmiere eine Wetterkarte');
      if(b.user.includes('Uhr-ALT')||JSON.parse(b.user).taskMemory304.related.length)throw Error('polluted');
      await jobs.checkpoint(b,{phase:'planning',partialOutput:'X'.repeat(15000),summary:'S'.repeat(1600)});
      const retry=await prep('Programmiere eine Wetterkarte');
      const d=await prep('Entwurf Rubin');
      await jobs.checkpoint(d,{phase:'planning',draft39:{t:'Rubin',optimized:'Test',introText:'Rubin',mode:'Test',kind:'Test'}});
      await projects.ingest({tasks:[{text:'Musteraufgabe Birke'}]});
      return [a.id,b.id,d.id,JSON.stringify(JSON.parse(retry.user).taskMemory304).length]
    }""")
    assert size<=5200,size
    inv=chat('Auftragsinventur')
    print(inv)
    assert 'Altbestand prüfen' in inv and 'Entwurf ohne Karte' in inv and 'Entwicklung Orion' in inv
    assert phase(d)=='paused'
    key=lambda word:next(line.split(' · ')[0] for line in inv.splitlines() if word in line)
    source=key('Orion')
    board=key('Musteraufgabe')
    for i in [source,board,b,'b'*36]:
        assert 'paused' in chat('Auftrag pausieren: '+i)
    assert h.ev("async()=>await jobs.blockedSource('order230:legacy:'+'b'.repeat(36),'legacy')")
    assert 'closed' in chat('Auftrag abschließen: '+a)
    assert phase(a)=='closed'
    assert 'archived' in chat('Auftrag archivieren: '+a)
    assert not h.ev("async()=>(await projects.context('Musteraufgabe Birke')).tasks.length")
    h.browser.close()
    h.boot(profile,src)
    assert phase(b)=='paused' and phase(a)=='archived'
    project('other')
    assert 'Orion' not in chat('Auftragsregister')
    assert 'Keine eindeutige' in chat('Auftrag abbrechen: '+b)
    h.ev("""async()=>{for(let i=0;i<100;i++)await jobs.prepare('','Fremd '+i,500,{development:true})}""")
    project('legacy')
    for i in [source,board,b,'b'*36,d]:
        assert 'wiederaufgenommen' in chat('Auftrag wiederaufnehmen: '+i)
    assert h.loc('.forge textarea[aria-label="Veredelten Auftrag bearbeiten"]').first.input_value()=='Test'
    assert 'cancelled' in chat('Auftrag abbrechen: '+d)
    assert not h.loc('.forge textarea[aria-label="Veredelten Auftrag bearbeiten"]').count()
    assert h.ev("""async()=>{
      const saved=(await T.Storage.get('memory','source234:checkpoint:legacy')).value;
      const t=await jobs.prepare('','Programmiere eine Wetterkarte',500,{development:true});
      return saved.task==='Entwicklung Orion'&&JSON.parse(t.user).taskMemory304.active.partialOutput.length>1000&&
       (await projects.context('Musteraufgabe Birke')).tasks.length===1&&
       !(await jobs.blockedSource('order230:legacy:'+'b'.repeat(36),'legacy'))&&
       JSON.parse(await jobs.exportSnapshot()).tasks.find(x=>x.id==='a'.repeat(24)).partialOutput==='ALT'
    }""")
    assert phase(d)=='cancelled' and phase(a)=='archived'
    assert not h.errors and not h.posts,(h.errors,h.posts)
    h.browser.close()
    print('P39 OK, projection',size,'characters, 0 POSTs, restart, 100 foreign tasks, board, draft, chain, development')
