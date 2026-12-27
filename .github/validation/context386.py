"""P10. Real Chromium and IndexedDB with synthetic data. Providers intercepted by p34."""
import importlib.util
import json
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

spec=importlib.util.spec_from_file_location('browser',Path(__file__).with_name('p34-browser.py'))
h=importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
src=Path('index.html').read_text().replace('return {editTarget,creativeSelectTool',
 'window.lab={Scope299,Core210,Chain222,EvidenceCycle300,Host220,OpenWork305,Source234,Quality227};return {editTarget,creativeSelectTool')
def privacy():
    result=h.ev("""async()=>{
      const rows=[],p='legacy',signal=new AbortController().signal;
      for(const [i,c] of [{},{scope:'once'},{stalled:true},{cancelled:true},{},{},{}].entries()){
        rows.push({role:'user',t:'Aufgabe '+i,requestId:'u'+i,project:p,withdrawn:i===4},
          {role:'assistant',t:'Ergebnis '+i,requestId:i===5?'wrong':'u'+i,project:p,cognition:c,localDisplay:i===6});
      }
      rows.push({role:'assistant',t:'Aussen',project:'andere'});
      const save=await T.Storage.get('memory','chat');
      await T.Storage.put('memory',{id:'chat',value:{turns:rows}});
      const ctx=await lab.Scope299.recentContext(p,signal);
      const data=[...ctx.pool.keys()],pick=id=>lab.Scope299.selection({refs:[id]},ctx).map(r=>r.id);
      const get=async(method,input)=>(await lab.Host220.invoke('host:memory',method,input,signal,p)).result.records.map(x=>x.id);
      if((await get('chat_read',{id:4})).length)throw Error('once read by ID');
      if((await get('chat_search',{query:'Ergebnis',maxChars:2200})).some(n=>![1,2,11,12].includes(n)))throw Error('private chat search');
      if((await get('chat_search',{query:'C12',maxChars:2200})).includes(11))throw Error('unpaired neighbor');
      if(save)await T.Storage.put('memory',save);
      return [data,pick('C2'),pick('C12'),T.CognitiveEngine.exchanges(rows,p).filter(b=>!b.skip&&!b.once).map(b=>b.a)];
    }""")
    assert result==[['C1','C2','C11','C12'],['C1','C2'],['C12'],['Ergebnis 0']],result
    print('PASS scope, local-only, withdrawal, request pairing')

def seed(rows):
    h.ev("""async rows=>{
      T.rows.splice(0,T.rows.length,...rows);
      await T.Storage.put('memory',{id:'chat',value:{turns:rows}});
    }""",rows)

def dialogue():
    # A real, stored image makes an accidental media lookup observable.
    h.submit('', 'Kobaltblau.',blob=h.blue,keep=True,approve=[True])
    row,calls=h.submit('Was ist auf dem ersten Bild tatsächlich zu sehen?')
    assert not calls and 'Kobaltblau' in row['t'],row['t']
    scene='Die Kapitänin legt zwei Karten vor dich. '+('Die Wellen schlagen gegen die Planken. '*44)+'Welchen Hafen wählst du, Jadehafen oder Westpier?'
    seed([dict(role='user',project='legacy',t='Wir spielen eine Szene auf einem Schiff.'),
          dict(role='assistant',project='legacy',t=scene,cognition=dict(route='Textentwurf',textFamily='prose'))])
    assert h.ev("""()=>!T.Media202.intent('Was siehst du auf dem Bild in der Kabine?',null,'legacy') &&
      !T.Media202.intent('Wir versiegeln die Zeichnung und gehen.',null,'legacy') &&
      !!T.Media202.intent('Was zeigt mein hochgeladenes Foto?',null,'legacy')""")
    for q,anchor,reply in [
      ('Du entscheidest diesmal.','Jadehafen','Westpier ist unser nächster Halt.'),
      ('Ich nehme das Foto aus dem Umschlag und reiche es der Kapitänin.','Westpier','Auf der Rückseite steht Lotsenhaus.'),
      ('Das ist stimmig. Der Ton war mir allerdings zu düster.','Lotsenhaus','Danke für die Rückmeldung.'),
      ('Und die Karte?','Lotsenhaus','Sie liegt am Steuerstand.')]:
        row,calls=h.submit(q,reply)
        assert len(calls)==1 and anchor in str(calls[0][0]) and 'Kobaltblau' not in str(calls[0][0]),(q,str(calls)[:550],row['t'][:90])
        assert 'Mediendatei' not in row['t'] and 'Arbeitszyklus' not in row['t']
    print('PASS 1/2/4/5/7 short replies, narrative, real media, feedback')
    assert h.ev("""()=>!lab.Core210.focus('Mach mit beim Rollenspiel.') && lab.Core210.focus('Programmiere ein HTML-Rollenspiel.')==='game-new'""")
    # Explicitly switch away from the work, then request the earlier subject.
    row,calls=h.submit('Jetzt ein anderes Thema. Wie entsteht Raureif?', 'Kleine Eiskristalle wachsen.')
    assert 'Eiskristalle' in row['t']
    row,calls=h.submit('Zurück zu unserem Lotsenhaus. Wie geht es dort weiter?', 'Am Kai liegt ein Kutter.')
    assert 'Lotsenhaus' in str(calls[0][0].get('context')),str(calls[0][0])[:580]
    print('PASS 6/8 topic switch and selective return')
    seed([dict(role='user',project='legacy',t='Gib mir eine Beschreibung.'),
          dict(role='assistant',project='legacy',t='Alte Fassung über Quarzsand.',cognition=dict(route='Textentwurf')),
          dict(role='user',project='legacy',t='Wie klingt der Wind?'),
          dict(role='assistant',project='legacy',t='Durch die Fenster pfeift der Nordwind.',cognition=dict(route='Gespräch'))])
    row,calls=h.submit('Überarbeite deine letzte Antwort und mache sie kürzer.', 'Der Nordwind pfeift.',json.dumps(dict(edits=[])))
    assert 'Nordwind' in str(calls[0][0]) and 'Quarzsand' not in str(calls[0][0]) and 'Nordwind' in row['t'],str(calls[0][0])[:600]
    print('PASS 3 revision uses last answer, excludes earlier work')
    row,calls=h.submit('Zähle „xy“ im Text: xy0xyXYxy')
    assert not calls and '3 Treffer' in row['t'],row['t']
    print('PASS 15 local deterministic measurement')

def sections():
    out=h.ev("""async()=>{
      const cycle=lab.EvidenceCycle300,read=(method,input)=>lab.Host220.invoke('host:source',method,input,new AbortController().signal);
      const none=await read('search',{query:'fidorla-invoke'});
      const found=await read('search',{query:'dialogWindow'}),item=found.result.items.find(x=>x.qualified.endsWith('.dialogWindow'));
      const obs=[{kind:'source_search',status:'returned',requestId:found.id,data:found.result}];
      const invalid=cycle.rejection({kind:'source_read',term:found.id},'','legacy',false,obs);
      let code='',offset=0;
      for(let i=0;i<2;i++){
       const op=cycle.sourceAction({kind:'source_read',term:item.id,offset,limit:270},'',obs);
       const {result}=await read(op.method,op.input);
       if(result.offset!==offset||result.id!==item.id||result.sha256!==found.result.sha256)throw Error('section');
       code+=result.code;offset=result.nextOffset;
      }
      return [none.result.items.length,none.result.searchScope,invalid.code,invalid.available.some(x=>x.id===item.id),code];
    }""")
    assert out[:4]==[0,'qualified-declaration-names-only','LOCAL_REFERENCE_INVALID',True],out[:4]
    assert len(out[4])==540 and out[4] in Path('index.html').read_text()
    print('PASS 10/11 real source bound to declaration, RequestID rejected, pages verified')

def methods():
    # Simulate the planner only. Code inspection, policy and the application UI are real.
    import hashlib,uuid
    tid=str(uuid.uuid4())
    code="""<!doctype html><html><head><title>Messbank</title><meta name="fidorla-invoke" content="triple"></head>
<body><output id="out"></output><script>
function triple(n){return n*3}
window.addEventListener('message',e=>{
 const m=e.data;
 if(e.source!==parent||m?.channel!=='fidorla-invoke'||m.method!=='triple')return;
 parent.postMessage({channel:'fidorla-invoke-result',request:m.request,ok:true,result:triple(m.input.n)},'*')
})
</script></body></html>"""
    tool=dict(id=tid,projectId='legacy',name='Messbank',active=0,language='html',versions=[dict(time=12345678,code=code)])
    h.ev("""async t=>{
      await T.Storage.put('tools',t);
      window.packets=[];
      window.inspector=async(prompt,raw,budget,opts)=>{
        const d=JSON.parse(raw),i=packets.length;packets.push(d);
        const call=input=>({action:'call',toolId:'host:tools',method:'inspect_source',input,reason:'Quelltext aus dem gewählten Werkzeug lesen'});
        const meta={toolId:t.id},source=(d.observations||[]).find(o=>o.data?.functionSource);
        const a=i===0?{criteria:d.originalSections.map(s=>'Funktion belegen'),strategy:'Lesende Prüfung'}:
         i===1?call(meta):!source&&i<4?call({...meta,functionName:'triple'}):
         {action:'finish',answer:'Multiplikation mit drei.',lesson:null,requirements:d.plan.requirements.map(x=>({id:x.id,status:'supported',evidence:source?[source.evidenceId]:[],note:'Formel im Abschnitt'}))};
        if(!opts.validate(a))throw Error(opts.validationReason()+' step '+i);
        return JSON.stringify(a);
      };
    }""",tool)
    q='Untersuche den Quellcode von Werkzeug-ID '+tid+' und erkläre die Berechnung.'
    row,calls=h.submit(q,approve=[False])
    assert not calls and 'Nur lokale Metadaten' in row.get('localDisplay','') and not h.ev('packets.length'),row['t'][:400]
    row,calls=h.submit(q,approve=[True,True])
    rec=h.ev("async()=>(await T.Storage.all('memory')).find(r=>r.id.startsWith('open-work305:legacy:'))?.value")
    assert rec and not calls,(row['t'][:420],h.ev('packets.length'))
    assert all(o['toolId']!='host:source' for o in rec['observations'] if 'toolId' in o)
    reads=[o for o in rec['observations'] if o.get('sourceApproved')]
    assert len(reads)==1 and reads[0]['data']['functionSource'] in code and reads[0]['data']['sourceHash']==hashlib.sha256(code.encode()).hexdigest(),str(rec['observations'])[-600:]
    assert rec['result']['gates']['boundFunctionRead'] and rec['result']['state']=='model-supported-with-host-evidence',str(rec['result'])[:650]
    print('PASS 9 UI target, refusal, approved actual AST source + hash, no host code substitution')
    # Grow a real register above the single-response budget in this disposable database.
    h.ev("""async t=>{for(let n=0;n<18;n++)await T.Storage.put('tools',{...t,id:crypto.randomUUID(),name:'Messstation '+n,description:'Synthetische Messstation im Prüfbestand '+n});}""",tool)
    h.ev("""id=>{
     const call=(toolId,method,input={})=>({action:'call',toolId,method,input});
     const registry=call('host:registry','list');
     const finish=d=>({action:'finish',answer:'Messung',evidenceIds:d.allowedEvidenceRequestIds});
     const run=async(task,first,decide,override={})=>{
      const signal=new AbortController().signal;
      return lab.Chain222.engine(task,{uuid:()=>crypto.randomUUID(),guard:()=>{},clean:String,aborted:()=>false,
       catalog:async()=>lab.Host220.catalog(await T.Storage.all('tools')),
       invoke:p=>lab.Host220.invoke(p.toolId,p.method,p.input,signal),share:async()=>true,
       checkpoint:trace=>T.Storage.put('memory',{id:'probe386',value:trace}),
       decide,...override},first);
     };
     window.checks386=(async()=>{
      const read=call('host:tools','inspect_source',{toolId:id,functionName:'triple'});
      let i=0;
      const task='Untersuche den Quellcode im Werkzeug '+id+' nur lesend und erkläre die Formel.';
      const a=await run(task,registry,d=>++i===2?read:finish(d));
      const saved=(await T.Storage.get('memory','probe386')).value;
      const check=(a,b)=>call('host:quality','check_tool',{toolId:id,method:'triple',tests:[{input:{n:4},expect:a},{input:{n:9},expect:b}]});
      const b=await run('Führe den Sollwerttest für Werkzeug '+id+' tatsächlich durch.',check(12,12),d=>d.observations.length?finish(d):check(12,27));
      const c=await run('Führe den Sollwerttest für Werkzeug '+id+' tatsächlich durch.',check(12,27),d=>check(12,27),{invoke:()=>{throw Error('Zustand unbekannt')}});
      const denied=await run(task,registry,()=>{throw Error('retry')},{share:async()=>false});
      return [a.trace,saved,JSON.stringify(a.local[0]?.result||[]).length,b.trace,c.trace,denied.trace];
     })();
    }""",tid)
    try:h.page.get_by_role('button',name='Bestätigen',exact=True).last.click(timeout=25000)
    except Exception:
        print(h.ev("async()=>[document.body.innerText.slice(-450),(await T.Storage.get('memory','probe386'))?.value?.failures]"),h.errors)
        raise
    a,saved,size,b,c,denied=h.ev('checks386')
    assert size>18000 and a==saved and len(a['observations'])==2 and a['receipts'][0]['projection'] and a['progress'][0]['requestId']==a['receipts'][1]['id'],(size,str(a)[:630])
    assert a['decisions']==3 and a['progress'][0]['done'] and 'fachliche Antwort' in a['state'],a['state']
    assert len(json.dumps(a['observations'][0]['result']))<18000
    assert denied['state']=='Rückgabe bleibt lokal' and not denied['observations'] and not denied['decisions']
    print('PASS 12/14 real registry',size,'chars; projected, checkpoint read back, premature finish stopped and targeted read completed, refusal respected')
    assert b['attempts'][0]['errorCode']=='CHECK_PREFLIGHT' and not b['recoveryOnly'] and len(b['observations'])==1 and b['observations'][0]['result']['passed'],str(b)[:850]
    assert c['recoveryOnly'] and len(c['attempts'])==1 and c['decisions']==3,str(c)[:580]
    assert h.ev("id=>T.Storage.get('tools',id)",tid)==tool
    print('PASS 13 actual invalid preflight, corrected sandbox verification; simulated unknown action remains locked')

if __name__=='__main__':
    import sys
    for test in (privacy,dialogue,sections,methods):
        if len(sys.argv)>1 and test.__name__ not in sys.argv:continue
        with sync_playwright() as pw, tempfile.TemporaryDirectory() as path:
            h.pw=pw
            h.boot(path,src.replace('{inspection:target}', "{inspection:target,ask:window.inspector,model:()=> 'simulation'}"))
            try:
                test()
                assert not h.errors,h.errors
            finally:
                h.browser.close()
