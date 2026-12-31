"""Run from repository root. Actual UI, IndexedDB and router. No live providers."""
import importlib.util
import json
from pathlib import Path
import tempfile
from playwright.sync_api import sync_playwright

spec=importlib.util.spec_from_file_location('browser',Path(__file__).with_name('p34-browser.py'))
h=importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
app=Path('index.html').read_text().replace('MainMenu80.mount();','window.pack395=Context211;MainMenu80.mount();')

def guardrails():
    results=h.ev(r"""()=>{
     const c=T.CognitiveEngine,p='legacy';
     const ask=(turns,t='Knüpfe an C2 an.')=>{
       const ref=c.dialogueReference(t,turns.at(-1),p);
       const ctx=T.Dialogue71.context({turns},t,p,false,ref);
       return [!!ref,!!ctx.error,ctx.recent.map(x=>[x.role,x.source,x.text.length])];
     };
     const pair=[{role:'user',text:'Faltplan'},{role:'assistant',text:'Tinte'}];
     const changed=(a,b)=>[{...pair[0],...a},{...pair[1],...b}];
     const blocked=[changed({project:'foreign'},{project:'foreign'}),changed({withdrawn:true},{}),
       changed({kind:'once'},{}),changed({requestId:'a'},{requestId:'b'}),
       changed({text:'mein Passwort ist vertraulich'},{}),changed({},{localDisplay:'lokale Daten'}),
       changed({},{cognition:{scope:'once'}}),changed({},{cognition:{privateContext:true}}),
       changed({},{cognition:{cancelled:true}}),changed({},{cognition:{stalled:true}}),
       changed({},{cognition:{route:'Werkzeugbau'}}),changed({},{kind:'media'}),
       changed({},{kind:'display274',cognition:{route:'Fachauftrag'}}),changed({},{text:'y'.repeat(3200)})];
     const queries=['Weiter ab C0','Knüpfe an C3 an.','Setze bei C2 bis C1 fort.',
       'Knüpfe an C1 oder C2 an.','Knüpfe an C2 bis C999999 an.','Weiter ab C2, nur lokal.'];
     const ignore=['Lies C2.','C2','Überarbeite C2 im Patch.','Knüpfe bitte an Konflikt C1 an.',
       'Setze die Reparatur von C2 fort.','Setze bei Auftrag C2 fort.','Wir reden über C2.',
       'Bitte nicht an C2 anknüpfen.','Weiter mit Akkord C2.'];
     const answer=ask(pair);
     const aside=changed({text:'Was magst du?'},{kind:'selfTalk',text:'Farbe',cognition:{route:'Selbstgespräch'}});
     const follow=changed({text:'Und nun?'},{text:'Gleich.'});
     const after=T.Dialogue71.context({turns:[...pair,...aside,...follow]},'Was dann?',p);
     if(after.recent.map(x=>x.text).join('|')!=='Faltplan|Tinte|Und nun?|Gleich.')throw Error('Profile aside cut off the next turn');

     const join=middle=>ask([...pair,...middle,...changed({},{})],'Knüpfe an C2 und C6 an.');
     const linked=join(changed({},{}));
     blocked.push(changed({},{withdrawn:true}));
     const gap=join(changed({},{withdrawn:true}));
     const d=T.Dialogue71.context({turns:pair},'Knüpfe an C2 an.',p,false,{ids:[2]});
     const more=changed({text:'Weiter ab C2'},{text:'Okay',cognition:{route:'Gespräch',dialogueSource:d.link}});
     const revoked=T.Dialogue71.context({turns:[...changed({withdrawn:true},{}),...more]},'Und jetzt?',p);
     const packet=pack395.prepare('kurz',JSON.stringify({currentUserMessage:'Dann?',context:{
       profile211:'conversation',history:[...d.recent,...Array.from({length:28},(_,i)=>({role:i%2?'assistant':'user',text:'T'+i+' '+'Z'.repeat(500)}))]
     }}),'groq',1024,1);
     const history=JSON.parse(packet.user).context.history;
     return {answer,linked,gap,blocked:blocked.map(r=>ask(r)),queries:queries.map(t=>ask(pair,t)),
       ignore:ignore.filter(t=>ask(pair,t)[0]),revoked:JSON.stringify(revoked),
       packed:[packet.chars,packet.limit,history.length,history[0].source,history.at(-1).text.slice(0,3)]};
    }""")
    assert results['answer']==[True,False,[['user','C1',8],['assistant','C2',5]]],results
    assert len(results['linked'][2])==6 and results['gap']==[True,True,[]],results
    assert all(r==[True,True,[]] for r in results['blocked']+results['queries']),results
    assert not results['ignore'] and 'Tinte' not in results['revoked'],results
    size,limit,n,first,last=results['packed']
    assert size<=limit and 4<=n<30 and first=='C1' and last=='T27',results
    print('Access, legacy, malformed, conflict, revocation and budget checks',results['packed'],flush=True)

def submit(q,expected=(),excluded=(),offline=False):
    """The stub only succeeds if the evidence is in the request, in order."""
    probes=[]
    def intercept(route):
        req=route.request
        if req.method!='POST':return route.fallback()
        d=req.post_data_json
        packet=json.loads(d['messages'][-1]['content'])
        ctx=packet.get('context',{})
        history=ctx.get('history',[])
        words=' '.join(x['text'] for x in history)
        loc=[words.rfind(x) for x in expected]
        ok=all(i>=0 for i in loc) and loc==sorted(loc) and not any(x in str(packet) for x in excluded)
        probes.append([ok,loc,len(history),d['model'],[x.get('source') for x in history if x.get('source')]])
        response='Ich warte mit der Übergabe, bis wir das Zeichen sehen.' if ok else 'Noch keine passende Szene.'
        if 'intent und answer' in d['messages'][0]['content']:response=json.dumps(dict(intent='CHAT',answer=response))
        return route.fulfill(headers={'Access-Control-Allow-Origin':'*'},json={'choices':[{'finish_reason':'stop','message':{'content':response}}],'usage':{'total_tokens':1}})
    url='https://api.groq.com/**'
    h.page.route(url,intercept)
    try:row,_=h.submit(q)
    finally:h.page.unroute(url,intercept)
    print(q,probes,row.get('cognition',{}).get('route'),flush=True)
    if offline:assert not probes,(q,probes)
    else:
        assert probes and all(r[0] for r in probes) and 'Übergabe' in row['t'],(q,row['t'][:260],probes)
    return row

def run(path):
    h.boot(path,app)
    try:
        guardrails()
        h.page.set_viewport_size(dict(width=390,height=844))
        h.ev("""async()=>{
         const rows=Array.from({length:5800},(_,i)=>({role:i%2?'assistant':'user',text:'Frühe Reise '+i}));
         const items=['In der Fähre hast du einen blauen Mantel.','Ich überreiche dem Wirt das Bündel.',
          'Neues Thema. Wir kommen zum Bergpass.','Ich bin die Kurierin mit dem roten Umhang.',
          'Erst beim Nordlicht ist die Übergabe erlaubt.','Ich warte mit dem Siegel.',
          'Das Paket ist für Ada.','Ich nehme das Paket.',
          'Ein anderes Thema. Erzähl vom Kiosk.','Ich stelle die Vasen auf die Theke.'];
         for(const text of items)rows.push({role:rows.length%2?'assistant':'user',text});
         T.rows.splice(0,T.rows.length,...rows);
         await T.Storage.put('memory',{id:'chat',value:{turns:rows}});
        }""")
        await_scene=['Bergpass','Kurierin','Nordlicht','Siegel','Ada']
        exclude=['Wirt','Kiosk','Vasen','letzte 0 Aufrufe','Verbindungsstatus ·']
        row=submit('C5805 bis C5808',offline=True)
        assert row['cognition']['executions'][0]['page']['ids']==[5805,5806,5807,5808]
        submit('Und nun?', ['Kiosk','Vasen'],['Bergpass','Siegel'])
        submit('Knüpfe bitte an C5808 an.',await_scene,exclude)
        submit('Sprachdiagnose',offline=True)
        submit('Verbindungsstatus',offline=True)
        submit('Routerprotokoll',offline=True)
        submit('Kleine Korrektur. Das Paket gehört Bea.',await_scene,exclude)
    finally:h.browser.close()
    h.boot(path,app)
    try:
        assert h.ev('T.rows.length')==5824
        submit('Wir gehen jetzt zum Brunnen.',await_scene+['Bea'],exclude)
        submit('Und dann?',await_scene+['Bea','Brunnen'],exclude)
        submit('Routerprotokoll',offline=True)
        submit('Ich zeige nach oben.',await_scene+['Bea','Brunnen'],exclude)
        submit('Neues Thema. Wie entsteht ein Hologramm?',[],await_scene+['Brunnen'])
        submit('Was ist daran so spannend?', ['Hologramm'],await_scene)
        submit('Knüpfe an C5803 bis C5808 an.',await_scene,exclude)
        submit('Beende das Rollenspiel.',[],await_scene)
        submit('Wie geht es dir?',[],await_scene)
        submit('Weiter ab C9999999',offline=True)
        assert h.ev("""async()=>{const r=(await T.Storage.get('memory','chat')).value.turns;
         return r[5805].text==='Ich warte mit dem Siegel.'&&r[0].text==='Frühe Reise 0'}""")
        print('Restart, history, unrelated local read, explicit return, correction, boundaries OK')
    finally:h.browser.close()

if __name__=='__main__':
    with h.sync_playwright() as h.pw,tempfile.TemporaryDirectory() as profile:
        run(profile)
        assert not h.errors,h.errors
