"""P30 browser regressions. Run python .github/validation/p30-browser.py from the repository root.
Requires Playwright for Python, Chromium and Node. All provider responses are fixtures.
No production test hooks, real API requests, credentials or user data.
"""
import json
import re
import shutil
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

raw = Path("index.html").read_text()
for attrs, script in re.findall(r"<script([^>]*)>([\s\S]*?)</script>", raw, re.I):
    if 'application/json' in attrs:
        json.loads(script)
        continue
    subprocess.run(["node", "--input-type=module", "--check"], input=script, text=True, check=True)
subprocess.run(["node", "--check", "sw.js"], check=True)

def instrument(html):
    def sub(a,b):
        nonlocal html
        assert html.count(a)==1, a
        html=html.replace(a,b)
    sub("const keyFor=p=>{","const keyFor=p=>{if(p==='groq')return 'fixture';")
    sub("return {editTarget,creativeSelectTool", """window.T={send,FidorlaAssetBus,get turns(){return memory.turns},Storage,CognitiveEngine,Router,FidorlaTaskMemory304,Scope299,Recall268,Goal78,Core210,Dialogue71,Context211,Context216,ToolIntelligence213,WorkContinuity293,Audit276,Capability212,Host220,Chain222,FidorlaProjects,ExperienceTransfer296,AssessmentExperience302,AnswerReview301,CurrentAudit298,Experience217,LocalReference254,StudioDevelopment79,Language66,Reason68,AdaptiveMethod311,Standard223};
    return {editTarget,creativeSelectTool""")
    sub("then(()=>Everyday.init())","then(()=>Everyday.init()).then(()=>window.ready=true)")

    return html

html = instrument(raw)
errors = []
story="Mara stand im Hof. Ihre Hände waren auf dem Rücken gefesselt. Später griff sie nach der Tasse."
revision="Mara stand im Hof. Ihre Hände waren auf dem Rücken gefesselt. Jemand löste die Fesseln. Später griff sie nach der Tasse."
outputs=[]
calls=[]
def intercept(route):
    r=route.request
    if r.url=='http://localhost:3920/':
        return route.fulfill(content_type="text/html; charset=utf-8",body=html)
    if r.url.startswith("https://api.groq.com/"):
        if r.method=="GET":
            return route.fulfill(json={"data":[{"id":"llama-3.1-8b-instant"},{"id":"llama-3.3-70b-versatile"},{"id":"test-model"}]},headers={'Access-Control-Allow-Origin':'*'})
        if r.method=="POST":
            b=r.post_data_json
            messages=b['messages']
            prompt=messages[0]['content']
            user=messages[-1]['content']
            calls.append((prompt,user))
            reply=outputs.pop(0) if outputs else 'Hier bin ich.'
            if type(reply)!=str:reply=json.dumps(reply)
            return route.fulfill(json={"choices":[{"message":{"content":reply},"finish_reason":"stop"}],"usage":{"total_tokens":17}},headers={'Access-Control-Allow-Origin':'*'})
    return route.abort()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    page=browser.new_page()
    page.route('**/*',intercept)
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto('http://localhost:3920/')
    for i in range(60):
        if page.evaluate('window.ready'): break
        page.wait_for_timeout(100)
    assert page.evaluate('window.ready'),page.locator('body').inner_text()[:1000]
    ev=page.evaluate
    def send(q,*out):
        outputs[:]=out
        result=ev("""async t=>{await Promise.race([T.send(t),new Promise((r,j)=>setTimeout(()=>j(Error('timeout '+document.body.innerText.slice(-450))),6000))]);return [T.turns.at(-1),document.querySelector('#messages')?.lastElementChild?.innerText?.slice(0,200)]}""",q)
        x=result[0] or {}
        return x
    checks=ev("""async()=>{const r={};for(const k of Object.keys(T)){const f=T[k].test;if(typeof f==='function'){const a=await f();if(a.some(x=>!x.ok))throw Error(JSON.stringify(a.filter(x=>!x.ok)));r[k]=a.length}}return r}""")
    print('Selbsttests',checks)
    assert ev("T.Goal78.contractTests().passed")
    assert ev("T.Goal78.issue208({intent:'NEED_TOOL'})")=='GOAL_NEED_TOOL_SOURCE_REASON_METHOD_INPUT'
    assert ev("T.Goal78.issue208({intent:'DEVICE_SETTING',device:{}})")=='GOAL_DEVICE_SETTING_KEY_VALUE'
    assert ev('T.Reason68.audit()')==dict(passed=11,total=11)
    assert ev('T.Language66.audit().every(x=>x.ok)')
    ev('()=>{window.checks=T.Core210.selfTest(AbortSignal.timeout(10000))}')
    page.locator('dialog[open]').filter(has_text='Isoliertes invoke/1').get_by_text('Bestätigen',exact=True).click(timeout=5000)
    assert ev('window.checks.then(x=>x.checks.length===7 && x.checks.every(r=>r.ok))')
    ev(r'''async()=>{
        const id=crypto.randomUUID();
        const parts=['Mondgarten','Soft pop, 94 bpm, warm vocals, soft piano and strings','[Verse]\nLicht fällt leise in den Raum\nUnd der Mond malt einen Traum\n[Chorus]\nEin Garten voller Licht\nIch vergesse dich nicht'];
        await T.Storage.put('memory',{id:'core210:work:legacy',value:{
          workId:id,selected:id,requirements:'Songtext',versions:[{id,time:Date.now(),parts,warnings:[]}]
        }});
        await T.FidorlaAssetBus.put('document','Probe',{text:'Studio test'});
    }''')
    for method in ['Host220','Chain222','Standard223']:
        report=ev('T.'+method+'.selfTest(new AbortController().signal)')
        print(method,report.count('OK:'),[l for l in report.splitlines() if 'OFFEN' in l or 'FEHLER' in l])
        assert 'FEHLER' not in report and 'OFFEN' not in report
    assert not calls
    def text(q,*out):
        x=send(q,*out)
        assert not outputs and x.get('role')=='assistant',x
        return x['t']
    def reset():
        ev("""async()=>{T.turns.length=0;await T.Storage.put('memory',{id:'chat',value:{turns:[]}})}""")
    def principles():
        ev("""async()=>{for(const key of ['evidence-first','learn-then-holdout','preserve-and-measure','verify-expectations','change-on-stall']){
  const id='experience296:legacy:'+key;
  await T.Storage.put('memory',{id,value:{id,key,project:'legacy',status:'abgeleitet, Transfer offen',principle:'Testregel '+key,when:'Testfall',limit:'Testgrenze'}})
  }}""")
    principles()
    q='Schreibe eine Geschichte mit dem Wort „Mara“.'
    analyze='Analysiere deine Geschichte auf logische Widersprüche.'
    assert 'Hände' in text(q,story)
    assert 'Mondgarten' not in calls[-1][1]
    assert 'Möglicher Bruch' in text(analyze,'Alles ist stimmig.',{'edits':[]})
    assert ev("T.turns.at(-1).cognition.applied.length")==2
    assert len(json.loads(calls[-1][1])['localReview']['signals'])==1
    assert '1 → 0' in text('Korrigiere den Widerspruch in der Geschichte.',revision,{'edits':[]})
    assert ev("T.turns.at(-1).cognition.revisionAccepted")
    receipt=text('Was hast du dabei gelernt?')
    assert 'C6' in receipt and 'preserve-and-measure' in receipt and 'wiederverwendet' in receipt and 'nicht belegt' in receipt
    assert len(calls)==5
    answer=text('Wie kannst du deine Geschichtenanalyse verbessern?', 'Ich prüfe die Handlungsfreiheit in jeder Szene.',{'edits':[]})
    assert 'Handlungsfreiheit' in answer and 'Bestands' not in answer
    assert json.loads(calls[-1][1])['localReview']['source']=='C6'
    assert ev("""async()=>{const m=(await T.Storage.get('memory','chat')).value;return m.turns[5].cognition.selected.length===5&&m.turns[5].cognition.models['Prüfung'].tokens===17}""")
    result=text('Öffne den Kalender.',{'intent':'HUH'},{'answer':'Na'})
    assert 'keine Aktion' in result and ev("T.turns.at(-1).cognition.stalled")
    before=len(calls)
    assert 'keine Aktion' in text('Öffne den Kalender.') and len(calls)==before
    for t in ['😊','Ach so!','Was meinst du?','Haha 😘','Warum eigentlich?','Bist du noch da?', 'Das war aber komisch','Danke','Du bist ja lustig.']:
        assert 'Hier bin ich' in text(t,'Hier bin ich.')
        payload=json.loads(calls[-1][1])
        assert 'Kalender' not in calls[-1][1] and 'taskMemory304' not in payload and 'intent und answer' not in calls[-1][0]
    assert 'Hier bin ich' in calls[-1][1]
    assert text("Wirklich?", {"intent":"CHAT","answer":"Wirklich!"}).split(" [MOOD")[0]=="Wirklich!"
    assert 'kein lesbares JSON' in text('Öffne den Kalender bitte.', 'kaputt','kaputt')
    assert 'Lachen' in text('🤣','Lachen hilft!')
    assert '2' in text('Zähle die Wörter: Roter Mond')
    print('Weitergabe und Quellen')
    assert ev('T.turns.at(-1).cognition.route')=='Textmessung'
    for value,expected in [(story,1),(revision,0),('Die Tür war verschlossen. Danach ging sie durch die Tür.',1),('Die Tür war verschlossen. Lea schloss sie auf. Danach ging sie durch die Tür.',0),('Um 17:20 Uhr ging sie los. Später um 15:10 Uhr kam sie an.',1),('Der Strom ist ausgefallen. Der Aufzug fuhr hoch.',1),('Der Strom ist ausgefallen. Der Generator startete. Der Aufzug fuhr hoch.',0)]:
        assert ev('s=>T.CognitiveEngine.inspect(s).findings.length',value)==expected,value
    assert ev("""()=>{const turns=Array.from({length:2827},(_,i)=>({project:'legacy',role:i%2?'assistant':'user',t:'Suche letzte Analyse Geschichte Testfall '.repeat(20)}));
  turns[2824].t='Analysiere den Verlauf';turns[2825].t='Entscheidende Aussage';turns[2826].project='other';
  const a=t=>T.Recall268.select({turns},'legacy',t,1200).records.map(r=>r.id);
  return a('letzte Analyse Geschichte Testfall').includes(2826)&&a('C2826').includes(2826)&&!a('C2827').length}""")
    assert ev("""()=>T.Core210.focus('Bist du noch da?',[{role:'assistant',kind:'studio:game'}])===''&&T.Core210.focus('Mach weiter',[{role:'assistant',kind:'studio:game'}])==='game-edit'&&T.Core210.focus('Musikstudio-Entwicklung fortsetzen')==='audio-resume'""")
    assert ev("""async()=>{const f=T.FidorlaTaskMemory304;
  const task=await f.prepare('s',JSON.stringify({currentUserMessage:'Implementiere HTML und Javascript'}),300,{development:true});
  await f.checkpoint(task,{phase:'testing',partialOutput:'Zwischenstand'});
  await f.finish(task,null,Error('Vertragsabbruch'));
  const next=await f.prepare('s',JSON.stringify({currentUserMessage:'Implementiere HTML und Javascript'}),300,{development:true});
  return next.phase==='testing'&&next.user.includes('Zwischenstand')&&await f.prepare('s',JSON.stringify({currentUserMessage:'JavaScript?'}),300,{conversationOnly:true})===null;
 }""")
    principles()
    print(ev("""async()=>{const f=T.FidorlaTaskMemory304,r={};
 for(const name of ['song','text','analysis','game','model','audio','code','image','video']){
  const q=await f.quality(name,'Erhalte „Beta“. Bewahre „Alpha“.','Alpha Beta',{},new AbortController().signal);
  if(!q.localCheck('Alpha'))throw Error(name);
  q.state.round=1;
  if(q.localCheck('Alpha Beta')||!q.state.local.applied.includes('preserve-and-measure'))throw Error('holdout '+name);
  await q.save('testing');
  const resumed=await f.quality(name,'Erhalte „Beta“. Bewahre „Alpha“.','Alpha Beta',{},new AbortController().signal);
  if(resumed.state.local.checks.length!==2)throw Error('resume '+name);
  r[name]=resumed.state.local.applied;
 }
 const q=await f.quality('text','Ändere nur Zeile 2. Verwende „Rot“.','A\\nBlau\\nC',{},new AbortController().signal);
 if(!q.localCheck('A\\nBlau\\nC'))throw Error('missing target');
 q.state.round=1;
 if(!q.localCheck('A\\nRot\\nX')||!q.state.local.applied.includes('learn-then-holdout'))throw Error('lost control');
 return r}"""))
    print('Studio-Prüfung')
    assert ev("""async()=>{const stages=[];
  const ask=async (system,user,n,o)=>{
   const stage=o.qualityAttempt.stage;stages.push(stage);
   const x=JSON.parse(user);
   if(stage==='planning')return JSON.stringify({goals:x.criteria.map(key=>({key,problem:'Genauigkeit',action:'Ergänzen',before:'Alpha',preserve:false}))});
   if(stage==='execution')return stages.length===2?'Alpha':'Beta mit Alpha';
   return JSON.stringify({pass:true,evidence:x.goals.map(g=>({key:g.key,after:'Beta',benefit:'Zusatz',improved:true})),applications:[],skipped:[]});
  };
  const out=await T.FidorlaTaskMemory304.studio(ask,'Text',JSON.stringify({request:'Verbessere den Text. Erhalte „Alpha“. Verwende „Beta“.',previous:'Alpha'}),500,{qualityStudio:'text',json:false,signal:new AbortController().signal});
  return out==='Beta mit Alpha'&&stages.join()==='planning,execution,execution,testing'
 }""")
    print('Reihenfolge, Wiederverwendung und Vergleich')
    reset()
    text('Schreibe ein Gedicht mit genau 2 Zeilen.','Nur eine Zeile')
    text('Schreibe ein Gedicht mit genau 2 Zeilen.','Ein Tag\nEin Lied')
    assert json.loads(calls[-1][1])['localRequirements']==[{'kind':'zeilen','op':'genau','value':2}]
    text('Verfasse eine Fabel mit genau 3 Zeilen.','Eine Maus\nEine Katze\nEin Haus')
    assert json.loads(calls[-1][1])['localRequirements'][0]['value']==3
    assert not ev('T.turns.at(-1).cognition.failedKinds')

    assert 'zwei' in text('Verfasse ein Gedicht mit genau 2 Zeilen.','eins','eins\nzwei')
    assert '0 → 1' in text('Wie groß war deine Eigenleistung?')
    print('Erneute Korrektur OK')

    assert 'Korrektur' in text('Was war deine Eigenleistung bei C8?')
    assert not ev('T.CognitiveEngine.conversation("Erstelle ein 3D-Modell")')
    assert not ev('T.CognitiveEngine.conversation("Stelle die Lautstärke auf 30")')
    assert ev('T.CognitiveEngine.conversation("Ich mag deine Stimme!")')
    assert ev('T.CognitiveEngine.purpose("Analysiere deinen Quellcode")')==''
    assert ev('T.Core210.focus("Öffne das Spiele-Studio")')=='game-open'
    assert ev('T.Core210.focus("Entwickle das Musikstudio weiter")')=='audio-dev'
    assert ev('T.Goal78.issue208({intent:"DEVELOP_STUDIO",toolId:"studio:3d",source:"Test"})') is None
    assert ev('T.Goal78.issue208({intent:"DEVELOP_STUDIO",toolId:"other",source:"Test"})') is not None
    assert not errors,errors
    assert '1' in text('Zähle die Wörter: Sonnenschein')
    assert 'Sonnenschein' in text('Was war deine Eigenleistung?')
    assert 'Möglicher Bruch' in text('Schreibe eine Geschichte über einen Lift.', 'Der Strom ist ausgefallen. Der Aufzug fuhr hoch.')
    assert 'Aufzug' in text('Analysiere sie.', 'Kein Problem.', {'edits':[]})
    assert 'Rückschritte 0' in text('Korrigiere das.', 'Der Strom ist ausgefallen. Der Generator startete. Der Aufzug fuhr hoch.', {'edits':[]})

    # Compare the same IndexedDB work and identical specialist and review responses.
    # The historical comparison is optional in shallow checkouts missing P29.
    sha="c000a126c05653a900ec6dd07f592a153ea5c6de"
    ref=subprocess.run(['git','show',sha+':index.html'],capture_output=True,text=True)
    if not ref.returncode:
        sample=[dict(role='user',project='legacy',t=q),dict(role='assistant',project='legacy',t=story)]
        for old in [True,False]:
            html=instrument(ref.stdout) if old else instrument(raw)
            page.reload()
            for i in range(100):
                if ev('window.ready'): break
                page.wait_for_timeout(100)
            assert ev('window.ready')
            ev('''async rows=>{T.turns.splice(0,T.turns.length,...rows);await T.Storage.put('memory',{id:'chat',value:{turns:rows}})}''',sample)
            start=len(calls)
            replies=['Alles ist stimmig.',dict(edits=[])]
            if old:
                outputs[:]=[dict(route='context',refs=['C2'],reason='Original'),dict(actions=[],reason='Nur vorliegender Text'),*replies]
                answer=ev("q=>T.Scope299.handle(q,'legacy',new AbortController().signal)",analyze)
            else:
                answer=text(analyze,*replies)
            n=len(calls)-start
            assert not outputs and n==(4 if old else 2)
            assert ('Möglicher Bruch' in answer) != old
            print('P29' if old else 'P30',n,'POSTs',17*n,'synthetische Tokens')
    else:
        print('P29-Vergleich übersprungen, Commit nicht lokal vorhanden.')
    assert not errors,errors
    print('P30 OK')
    browser.close()
