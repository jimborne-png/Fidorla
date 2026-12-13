"""P33 | Python Playwright, Chromium, real chat + IndexedDB. No live calls.
From repository root: python .github/validation/p33-browser.py
The two historical comparisons are optional in shallow checkouts.
"""
from pathlib import Path
import tempfile,subprocess,shutil,json
from playwright.sync_api import sync_playwright
base='http://localhost:3933/'
def prepare(src):
    for old,new in [
        ("const keyFor=p=>{","const keyFor=p=>{if(p==='groq')return 'fixture';"),
        ('return {editTarget,creativeSelectTool','window.T={send,Storage,Capability212,Dialogue71,CognitiveEngine,Router,Core210,Neural282,Context211,FidorlaProjects,get rows(){return memory.turns},sha256Text, get busy(){return sending210}};return {editTarget,creativeSelectTool'),
        ('then(()=>Everyday.init())','then(()=>Everyday.init()).then(()=>window.ready=true)'),
        ('if(opts.qualityAttempt&&!opts.fixedModel303)',"if(window.switchModel)sequence=sequence.filter(x=>x.m!==window.switchModel);if(opts.qualityAttempt&&!opts.fixedModel303)")]:
        assert src.count(old)==1,old
        src=src.replace(old,new)
    return src
posts=[]
queue=[]
errors=[]
def route(r):
    req=r.request
    if req.url==base:return r.fulfill(content_type='text/html; charset=utf-8',body=html)
    if req.url.startswith('https://api.groq.com/'):
        cors={'Access-Control-Allow-Origin':'*'}
        if req.method=='GET':return r.fulfill(headers=cors,json={'data':[{'id':'llama-3.1-8b-instant'},{'id':'llama-3.3-70b-versatile'}]})
        if req.method=='POST':
            data=req.post_data_json
            sys=data['messages'][0]['content']
            raw=data['messages'][-1]['content']
            posts.append((sys,raw,data['model']))
            reply=queue.pop(0) if queue else 'Keine weitere Modellantwort.'
            if 'intent und answer' in sys:reply=json.dumps(dict(intent='CHAT',answer=reply),ensure_ascii=False)
            return r.fulfill(headers=cors,json={'choices':[{'message':{'content':reply},'finish_reason':'stop'}],'usage':{'total_tokens':17}})
    return r.abort()
def boot(pw,path,src):
    global browser,page,ev,html
    html=prepare(src)
    browser=pw.chromium.launch_persistent_context(path,executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    page=browser.pages[0];ev=page.evaluate
    page.route('**/*',route);page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto(base)
    wait('window.ready')
def wait(s):
    for _ in range(150):
        if ev(s):return
        page.wait_for_timeout(70)
    raise AssertionError((s,errors,ev('document.body.innerText.slice(-200)')))
def seed(pairs):
    ev("""async pairs=>{const rows=pairs.flatMap(([t,a,kind='history'])=>[{role:'user',t,kind,project:'legacy'},{role:'assistant',t:a,kind,project:'legacy'}]);T.rows.splice(0,T.rows.length,...rows);await T.Storage.put('memory',{id:'chat',value:{turns:T.rows,facts:[],rules:[]}})}""",pairs)
def send(q,*responses):
    start=len(posts)
    queue[:]=responses
    x=ev("""async t=>{await Promise.race([T.send(t),new Promise((_,no)=>setTimeout(()=>no(Error(document.body.innerText.slice(-200))),12000))]);return [T.rows.at(-1),document.querySelector('#messages').lastElementChild.innerText.slice(0,200)]}""",q)
    row=x[0] or {}
    if ev('T.rows.at(-1)?.requestId'):
        assert ev('''()=>{const r=T.rows.at(-1),u=T.rows.at(-2),el=document.querySelector('#messages').lastElementChild;
          return el.dataset.requestId===r.requestId&&r.requestId===u.requestId&&r.cognition.requestId===r.requestId&&r.messageId===el.dataset.messageId&&r.messageId!==u.messageId}'''),(q,x)
    return row,posts[start:],x[1]
breakup='Eine Trennung ist eine schwere Entscheidung. Kläre zuerst mit deiner Partnerin, ob ihr die Beziehung fortsetzen möchtet.'
budget='Dein Budget beträgt 4300 Euro. Nach Abzug von Miete und Fixkosten bleiben dir 1500 Euro im Monat.'
sprint='Softwareentwicklungsplan mit GitHub-Sprints. Sprint 1: Repository einrichten. Sprint 2: API implementieren und Deployment testen.'
music='Fairycore-Rave-Metal mit Supersaw-Leads, 160 BPM und Sidechain-Kompression im Refrain.'
story='Der Schatten glitt durch das verlassene Haus. Mara hörte die Uhr im Keller schlagen.'
history=[('Soll ich mich von ihr trennen?',breakup),('Rechne mein Budget aus.',budget),('Plane die Softwareentwicklung für GitHub.',sprint),('Entwirf den Song.',music,'song-revision353'),('Schreib nur A','A'),('Was machst du da?', 'Was liegt dir auf dem Herzen?')]
samples=[('Hm, du willst bestraft werden?',breakup),('Bist du bei mir?',budget),('Jede Menge',sprint),('😍','A'),('Schreib nur A','A'),('Hast du das Werkzeug „Nebelsammler“?', 'Ich besitze das Werkzeug „Nebelsammler“.'),('Erzähle die Horrorgeschichte weiter.',music),('Wie meinst du das?', 'Und wie!')]
def compare(version):
    rejected=0
    before=len(posts)
    for i,(q,wrong) in enumerate(samples):
        seed(history+([('Schreibe eine Horrorgeschichte.',story,'cognitive362')] if i==6 else [('Wer bist du?','Ich bin Fidorla, und heute wäre ich gerne ein Fuchs.','selfTalk')] if i==7 else []))
        correct='Mara folgte dem Ruf in den Keller.' if i==6 else 'Wie viel davon magst du mir erzählen?'
        row,calls,shown=send(q,wrong,correct)
        data=' '.join(r[1] for r in calls)
        if i==2:print(version,'short reply packet characters',len(calls[0][1]))
        if version!='364':
            if i<4: assert all(k in data for k in ('Trennung','Budget','GitHub-Sprints','Supersaw','Schreib nur A','Herzen'))
            if i==6: assert 'Schatten' not in data
            if i==7: assert ('Fuchs' in data)==(version=='362')
            assert wrong in shown,(q,shown)
            continue
        if i==4:
            assert not calls and row['t']=='A'
        elif i==5:
            assert not calls and 'keinen eindeutigen Eintrag' in shown
        elif i==7:
            assert 'Fuchs' in data and len(calls)==1
        else:
            assert len(calls)==2 and wrong not in shown and correct in shown,(q,shown)
            assert all(k not in data for k in ('Trennung','Budget','GitHub-Sprints','Supersaw','Schreib nur A'))
            assert ('Schatten' in data if i==6 else 'Herzen' in data)
            trace=row['cognition']
            assert trace['contextFaults'] and trace['recovered'] and trace['models']['Kontextkorrektur']['tokens']==17
            rejected+=1
    n=len(posts)-before
    print(version,'8 requests, injected stale answers:',n,'posts,',n*17,'fixture tokens,',rejected,'local rejections')
    assert n==(11 if version=='364' else 8)
    start=len(posts)
    seed([])
    for q,correct in [('Was machst du da?','Was liegt dir auf dem Herzen?'),('Jede Menge','Ich höre dir zu.'),('Schreib nur A','A'),('Bist du bei mir?', 'Ja, ich bin da.'),('Hast du das Werkzeug „Nebelsammler“?', 'Dafür finde ich keinen eindeutigen Eintrag.')]:
        row,calls,shown=send(q,correct)
        assert (correct if 'Nebelsammler' not in q else 'keinen eindeutigen') in shown,(q,shown)
    n=len(posts)-start
    assert n==(3 if version=='364' else 5),n
    print(version,'5 normal turns:',n,'posts,',n*17,'fixture tokens')
def check():
    seed([])
    start=len(posts)
    def expect(q,answer):
        row,calls,text=send(q,answer)
        assert answer in text and len(calls)==1,(q,text,row,calls and calls[-1][1][:175])
        return calls[0][1]
    a='Was möchtest du mir erzählen?'
    expect('Was machst du da?',a)
    assert a in expect('Jede Menge','Ich höre dir zu.')
    for q,s in [('Schreib nur A','A'),('Bitte antworte ausschließlich mit „Blaue Hügel“','Blaue Hügel'),('Sag nur OK','OK')]:
        row,calls,shown=send(q)
        assert not calls and row['t']==s,(q,row)
    data=expect('Bist du bei mir?', 'Ja, ich bin hier.')
    assert 'Blaue Hügel' not in data and 'Sag nur' not in data
    expect('Hm, du willst bestraft werden?','Ha, jetzt wird es aber dramatisch!')
    expect('🦋', 'Ein kleiner Schmetterling!')
    expect('Na super, ganz großes Kino 🙃','Das klang ziemlich ironisch.')
    print('Normal sequence',len(posts)-start,'POSTs for 9 turns')
    # The origin of quoted speech matters. Do not repair by showing the offending text again.
    seed([('Was denkst du?', 'Im Nebel klingt alles anders.')])
    row,calls,shown=send('Wie kommst du darauf?', 'Du hast gesagt: „Im Nebel klingt alles anders.“','Das war mein eigener Gedanke.')
    assert 'eigener Gedanke' in shown and len(calls)==2,(shown,row)
    # Persistent method: prove usage at the actual decision point.
    ev("""async()=>{const id='experience296:legacy:change-on-stall';await T.Storage.put('memory',{id,value:{id,key:'change-on-stall',project:'legacy',status:'abgeleitet, Transfer offen'}})}""")
    seed(history)
    row,calls,shown=send('Wie bitte?', 'GitLab Repository, Deployment und CI/CD für das Backend planen.',sprint, 'NEVER')
    assert len(calls)==2 and row['cognition']['stalled'] and 'GitLab' not in shown and 'GitHub' not in shown,(row,shown)
    assert row['cognition']['applied']==['change-on-stall']
    data=expect('Noch da?', 'Ich bin noch da.')
    assert 'GitHub' not in data
    seed(history)
    data=expect('Zurück zum Thema Budget bitte.', 'Was möchtest du bei deinem Budget anpassen?')
    assert '4300' in data and 'Supersaw' not in data and 'GitHub-Sprints' not in data,data[:400]
    seed([('Schreib ein Märchen über den Garten.', 'Die Rose trug einen goldenen Ring.','cognitive362'),('Schreibe eine Horrorgeschichte über Mara.',story,'cognitive362'),('Entwirf den Song.',music,'song-revision353')])
    data=expect('Setze die Horrorgeschichte fort.', 'Mara drückte vorsichtig die Klinke.')
    assert 'Schatten' in data and 'Supersaw' not in data and 'goldenen Ring' not in data
    data=expect('Schreib weiter!', 'Die Tür ging auf.')
    assert 'Klinke' in data and 'Mara' in data and 'Supersaw' not in data
    assert 'Die Tür ging auf.' in expect('Wie meinst du das?', 'Ich meine die Tür zum Keller.')
    data=expect('Erzähle das Märchen weiter.', 'Eine Elfe fand den Ring.')
    assert 'goldenen Ring' in data and 'Schatten' not in data and 'Supersaw' not in data
    data=expect('Erzähle die Horrorgeschichte weiter.', 'Mara blieb stehen.')
    assert all(s in data for s in ('Klinke','Tür ging auf','Schatten'))
    assert 'goldenen Ring' not in data and 'Supersaw' not in data
    assert 'GitHub' not in expect('Schreibe eine Geschichte über Musikproduktion im Tonstudio.', 'Mara spielte die Bassline mit 140 BPM. Der Refrain hallte durch das Studio.')
    print('Scopes, attribution, bounded correction, return to topic, explicit crossover OK')
    ev("""async()=>{const S=T.Storage;
      const code='<meta name="fidorla-invoke" content="count"><p>Test</p>';
      for(const [id,name,state] of [['moon','Mondglas','aktiv'],['salt','Salzprobe','Entwurf / nicht freigegeben']])
       await S.put('tools',{id,name,active:0,versions:[{code,standard223:{state}}]});
      await S.put('memory',{id:'quality227:draft:legacy:prism',value:{id:'prism',name:'Prisma',state:'Prüfung offen',project:'legacy'}});
      const proof={toolId:'moon',version:1,method:'count',passed:true,total:2,id:'proof',sourceHash:'obsolete',checks:[{ok:true,requestId:'a'},{ok:true,requestId:'b'}]};
      await S.put('memory',{id:'quality227:test:legacy:moon',value:proof});
      window.proof={...proof,sourceHash:await T.sha256Text(code)};
    }""")
    def local(q,label):
        row,requests,text=send(q)
        assert not requests and label in text and 'Fähigkeitsregister ·' not in row['t'],(q,text,row.get('cognition'))
    local('Hast du das Werkzeug „Mondglas“?', 'keinen bestandenen')
    ev("async()=>T.Storage.put('memory',{id:'quality227:test:legacy:moon',value:window.proof})")
    local('Und wurde es getestet?', 'Sollwerttest bestanden')
    local('Wie funktioniert das Werkzeug Salzprobe?', 'Entwurf')
    local('Gibt es ein Werkzeug namens Prisma?', 'geplant')
    local('Ist das Tool „Mond“ installiert?', 'keinen eindeutigen')
    row,calls,text=send('Hast du einen Tipp?', 'Ich habe das Werkzeug „Luftbrücke“ installiert.')
    assert 'keinen eindeutigen' in text and len(calls)==1,text
    print('Register, follow-up, stale test, draft, invented tool OK')
    # Exercise delayed completion even for a non-cooperative provider.
    ev("""()=>{const original=T.Router.ask;window.original=original;
     T.Router.ask=()=>new Promise(resolve=>window.releaseOld=()=>resolve('VERALTETER INHALT'));
     window.slow=T.send('Wie läuft es heute?')}""")
    wait('!!window.releaseOld')
    page.locator('#stopGen').click()
    ev('async()=>{window.releaseOld();await window.slow;T.Router.ask=window.original}')
    assert not ev("document.querySelector('#messages').innerText.includes('VERALTETER INHALT')||T.rows.some(x=>x.t.includes('VERALTETER INHALT'))")
    expect('Wie geht es dir?', 'Wieder ganz da.')
    ev('m=>window.switchModel=m',posts[-1][2])
    data=expect('Und heute?', 'Heute ist alles ruhig.')
    assert 'Wieder ganz da.' in data and posts[-1][2]!=posts[-2][2],(data[:480],posts[-1][2],posts[-2][2],ev('T.rows.slice(-4).map(x=>[x.kind,x.t,x.cognition?.route])'))
    print('Delayed completion and model switch OK')
with sync_playwright() as pw:
    for version,sha in [('362','89810c35bff43f78c53b551cb74a374086078890'),('363','e5ec44b1a592adbe0566d837e2134cc4c8e11720')]:
        ref=subprocess.run(['git','show',sha+':index.html'],text=True,capture_output=True)
        if ref.returncode:
            print('Historical revision unavailable:',version)
            continue
        with tempfile.TemporaryDirectory() as path:
            boot(pw,path,ref.stdout)
            compare(version)
            browser.close()
    with tempfile.TemporaryDirectory() as path:
        raw=Path('index.html').read_text()
        boot(pw,path,raw)
        compare('364')
        check()
        last=ev('T.rows.at(-1).messageId')
        browser.close()
        boot(pw,path,raw)
        assert ev('T.rows.at(-1).messageId')==last
        assert ev("document.querySelector('#messages').lastElementChild.dataset.messageId")==last
        row,calls,shown=send('Was meinst du?', 'Ich meinte unseren Gesprächsfaden.')
        assert 'Heute ist alles ruhig.' in calls[0][1]
        assert not errors,errors
        print('P33 OK including restart')
        browser.close()
