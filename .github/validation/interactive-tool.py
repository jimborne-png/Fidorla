"""Chat -> Forge -> iframe -> IndexedDB. Intercepted provider, real host execution."""
import importlib.util
import json
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

spec=importlib.util.spec_from_file_location('browser',Path(__file__).with_name('p34-browser.py'))
h=importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
src=Path('index.html').read_text().replace('MainMenu80.mount();','window.core=Core210;window.dev=Development74;window.standard=Standard223;MainMenu80.mount();')
case='Entwickle ein eigenständiges Werkzeug namens Musikalische Sanduhr. Mit Start, Pause und Musik.'
calc='Erstelle einen interaktiven Taschenrechner namens Präzisionsrechner.'
holdout='Entwickle eine interaktive App namens Farbklang mit Musik wie im Musikstudio. Verdopple per Knopf den Eingabewert. Das Werkzeug dauerhaft speichern und öffnen.'
review=json.dumps(dict(allowed=True,issues=[],warnings=[]))
contract=dict(version='1',methods=dict(double=dict(description='Ganze Zahl verdoppeln',input=dict(type='object',properties=dict(n=dict(type='integer')),required=['n'],additionalProperties=False),output=dict(type='integer'),tests=[dict(input=dict(n=7),expected=14),dict(input=dict(n=-2),expected=-4)])))
fixture="""<!doctype html><html><head><title>Farbklang</title><meta name="fidorla-invoke" content="double"></head>
<body><input type="number" id="num"><button id="go">Verdoppeln</button><output id="out"></output>
<script>
const double=n=>n*2;
document.getElementById('go').onclick=()=>document.getElementById('out').textContent=double(Number(document.getElementById('num').value));
window.addEventListener('message',e=>{
 const m=e.data;
 if(e.source!==parent||m?.channel!=='fidorla-invoke'||m.method!=='double')return;
 parent.postMessage({channel:'fidorla-invoke-result',request:m.request,ok:true,result:double(m.input.n)},'*')
})
</script><script type="application/json" id="fidorla-contract">"""+json.dumps(contract)+'</script></body></html>'

def exercise():
    # Chromium can scroll the parent chat after the iframe input gains focus.
    # Bring the frame into view before interacting so the pointer stays on the button.
    h.loc('.toolWindowBody iframe').last.evaluate("f=>f.scrollIntoView({block:'center',behavior:'instant'})")
    frame=h.page.frame_locator('.toolWindowBody iframe').last
    frame.locator('#num').fill('31')
    frame.locator('#go').focus()
    frame.locator('#go').press('Enter')
    expect(frame.locator('#out')).to_have_text('62')

def dispatch(path):
    # Stop at Forge entry. The example requests must not create real tools.
    marker="async function build(t,signal,target=null,history=[],roadmap=null,mode='legacy',gate293=null,revision294=null,showResult=true,revisionNote=''){"
    assert src.count(marker)==1
    h.boot(path,src.replace(marker,marker+"return 'FORGE '+mode;"))
    try:
        cases=[calc,case,holdout,
          'Bau mir eine interaktive Anwendung zur Bildbearbeitung.',
          'Ich möchte, dass du eine interaktive Anwendung mit Reglern entwickelst.',
          'Nutze deine Werkzeugentwicklung und baue mir ein interaktives Werkzeug mit Tasten.',
          'Auftrag: Erstelle einen interaktiven Rechner für Bildgrößen.',
          'Erstelle eine eigenständige App mit Song und Startknopf.',
          'Könntest du mir eine interaktive Anwendung mit Reglern entwickeln?',
          'Erstelle eine musikalische Sanduhr. Sie soll als eigenständiges Werkzeug mit Tasten laufen.',
          'Erstelle ein interaktives Werkzeug für die Rhythmusanalyse. Kein GitHub-Patch.',
          'Programmiere eine Web-App mit einer Animation und drei Schaltflächen.']
        for t in cases:
            row,posts=h.submit(t)
            assert 'FORGE interactive' in row['t'] and not posts,(t,row['t'])
        excluded=['Erstelle einen Song über eine interaktive App.',
          'Erstelle ein HTML-Codebeispiel einer App im Chat.',
          'Erstelle nur den HTML-Code für ein interaktives Werkzeug.',
          'Öffne das vorhandene Werkzeug.',
          'Repariere den bestehenden interaktiven Rechner.',
          'Optimiere meine interaktive Anwendung.',
          'Prüfe die letzte Systemdiagnose und die bisherige Reparatur.',
          'Entwickle das Musikstudio weiter.','GitHub-Patch: Ergänze ein HTML-Werkzeug.',
          'Erstelle nur einen Plan für eine interaktive App.',
          'Analysiere die vorhandenen Werkzeuge.',
          'Erstelle eine HTML-App noch nicht. Bitte nur beschreiben.',
          'Baue keine interaktive Anwendung.',
          'Erstelle eine HTML-App. Nicht ausführen.',
          'Erstelle eine Geschichte über einen Taschenrechner.',
          'Erstelle eine wiederverwendbare Fähigkeit zum Zählen.',
          'Entwickle den Quellcode deiner Hauptanwendung weiter.',
          'Erstelle eine Java-App mit Tasten.']
        for t in excluded:
            assert h.ev("t=>core.interactiveBuild(t,[],'legacy')",t) is None,t
        assert h.ev("""()=>{
          const pair=[{role:'user',t:'Entwurf des Farbmischers'}, {role:'assistant',t:'```html\\n<html>Entwurf</html>\\n```'}];
          const go=rows=>core.interactiveBuild('Setze diesen HTML-Entwurf als interaktives Werkzeug um.',rows,'legacy');
          return go(pair)?.history.length===2&&!go([...pair,{role:'user',t:'Themenwechsel'}])&&
            !go([pair[0],{...pair[1],project:'elsewhere'}])&&!go([pair[0],{...pair[1],localDisplay:'lokal'}])&&
            !go([pair[0],{...pair[1],withdrawn:true}])&&dev.needsStorage('Messwerte dauerhaft speichern')&&dev.needsStorage('Messwerte im Werkzeug dauerhaft speichern')&&
            !dev.needsStorage('Das Werkzeug dauerhaft speichern');
        }""")
        print('Forge entry',len(cases),'exclusions',len(excluded),'and draft scope OK')
    finally:
        h.browser.close()

def build(path):
    h.boot(path,src)
    try:
        row,requests=h.submit(holdout,fixture,review,approve=[True])
        assert len(requests)==2 and requests[0][0]['request']==holdout and requests[1][0]['code']==fixture
        assert not requests[0][0]['conversation'] and not requests[0][0]['previous']
        assert '2/2' in row['t'] and 'Erneutes Rücklesen: OK' in row['t'],row['t']
        tool,=h.ev("()=>T.Storage.all('tools')")
        v=tool['versions'][0]
        assert v['code']==fixture and tool['category']=='Werkzeuge & Apps'
        assert v['standard223']['state']=='Vertrag und Sollwerttests bestanden'
        assert [x['ok'] for x in v['standard223']['tests']]==[True,True]
        exercise()
        print('2 simulated POSTs, isolated contract and UI holdout OK')
    finally:
        h.browser.close()
    h.boot(path,src)
    try:
        assert h.ev("async id=>(await T.Storage.get('memory','forge:active')).value===id",tool['id'])
        h.loc('#menu').click()
        h.loc('#nav80').get_by_role('button',name='Farbklang',exact=True).first.click()
        h.page.get_by_role('button',name='Vollbild oder zurück').last.click()
        exercise()
        print('IndexedDB restart, reopen and interaction OK')
    finally:
        h.browser.close()

def wrong_result(path):
    h.boot(path,src)
    try:
        # Keep declared results fixed, corrupt the implementation only.
        broken=fixture.replace('n*2','n*3')
        row,_=h.submit(holdout,broken,review,approve=[True,False])
        assert 'nicht freigegeben' in row['t'] and not h.ev("()=>T.Storage.all('tools')")
        assert h.ev("""async()=> (await T.Storage.all('memory')).some(r=>r.id.startsWith('quality227:draft:')&&r.value.state==='Vertragsprüfung offen')""")
        print('Wrong implementation rejected despite positive review')
        # One explicit repair consent covers one proposal. A no-op remains
        # rejected and another authorized resume can try a different model.
        row,failed=h.submit('Bauauftrag fortsetzen',broken,approve=[True,True])
        assert len(failed)==1 and 'Unveränderter' in str(row) and not h.ev("()=>T.Storage.all('tools')"),row['t'][:400]
        h.browser.close()
        h.boot(path,src)
        row,requests=h.submit('Bauauftrag fortsetzen',fixture,review,approve=[True,True,True])
        assert len(requests)==2 and requests[0][0]['code']==broken and requests[0][2]!=failed[0][2]
        assert 'value-mismatch' in requests[0][0]['diagnostic']
        assert '2/2' in row['t'],row
        exercise()
        record=h.ev("async()=>(await T.Storage.get('memory','evidence75:legacy')).value")
        assert record['failure']['passed']==0 and record['retest']['passed']==2
        assert record['retest']['sourceHash']==record['hash'] and record['repairBase']==record['failure']['sourceHash']
        print('Mismatch -> approved repair of exact failed code -> retest with frozen expectations OK')
    finally:
        h.browser.close()

def decline(path):
    h.boot(path,src)
    try:
        row,_=h.submit(holdout,fixture,review,approve=[False,False])
        assert 'nicht freigegeben' in row['t'] and not h.ev("()=>T.Storage.all('tools')")
        assert not h.loc('.toolWindowBody iframe').count()
        print('Refused qualification and draft save, no published tool OK')
    finally:
        h.browser.close()

def limits(path):
    h.boot(path,src)
    try:
        # Two provider length stops, never expose either as a runnable draft.
        prefix=fixture[:290]
        cut={'choices':[{'message':{'content':prefix},'finish_reason':'length'}]}
        row,requests=h.submit(holdout,cut,cut)
        assert len(requests)==2 and requests[0][2]!=requests[1][2] and requests[1][0]['unverifiedPartial']==prefix,row
        assert h.ev("""async prefix=>{
          const x=(await T.Storage.get('memory','evidence75:legacy')).value;
          return x.partial===prefix&&x.phase==='incomplete'&&!x.draftId&&!(await T.Storage.all('tools')).length;
        }""",prefix)
        row,requests=h.submit('Bauauftrag fortsetzen',approve=[False])
        assert not requests and 'nicht freigegeben' in str(row)
        row,requests=h.submit('Bauauftrag fortsetzen',fixture,review,approve=[True,True])
        assert requests[0][0]['unverifiedPartial']==prefix and len(requests)==2 and '2/2' in row['t']
        exercise()
        print('Two length limits, saved partial, transfer refusal, explicit continuation OK')
    finally:
        h.browser.close()

def intent(path):
    page=src.replace('return {editTarget,creativeSelectTool',
      'window.X={Router,Goal78,Evidence75};return {editTarget,creativeSelectTool')
    h.boot(path,page)
    try:
        h.queue[:]=[json.dumps(dict(answer='gebaut')),json.dumps(dict(intent='CHAT',answer='Rückfrage'))]
        prev=len(h.posts)
        reply=h.ev("""async()=>X.Router.ask('Funktionsplan',JSON.stringify({task:'öffne das Werkzeug'}),500,
          {signal:new AbortController().signal,json:true,maxPosts:2,contractRecovery208:true,retryValidationAcrossModels:true,
           validate:v=>X.Goal78.issue208(v)===null,validationReason:()=> 'PLAN_UNKNOWN_INTENT'})""")
        assert json.loads(reply)['answer']=='Rückfrage' and len(h.posts)==prev+2
        assert not h.ev("()=>T.Storage.all('tools')")
        assert 'ausgeblendet' in h.ev("X.Evidence75.guard('Das Werkzeug wurde erfolgreich geöffnet.','Werkzeug')")
        print('Missing intent rejected and corrected on next POST, no execution')
    finally:
        h.browser.close()

def sections(path):
    # Corrupt only the first returned offset, leaving the actual host invocation intact.
    page=src.replace('return {editTarget,creativeSelectTool',
      'window.X={Source234,Chain222,Evidence75,EvidenceCycle300,EvidenceJournal327,AnswerReview301,FidorlaProjects,Router,Goal78};return {editTarget,creativeSelectTool')
    page=page.replace("const r=await Host220.invoke('host:source','read',{...input},signal,null);",
      """const r=await Host220.invoke('host:source','read',{...input},signal,null);
      (window.calls??=[]).push({...input});if(window.wrong>0){window.wrong--;r.result.offset=0;}""")
    h.boot(path,page)
    try:
        h.seed()
        ref=h.ev("async()=>X.Source234.locate(await X.Source234.active(),'Forge.build').id")
        assert h.ev("""()=>!X.Chain222.continuation236('Prüfe die letzte Systemdiagnose und die bisherige Reparatur.')&&
            X.Chain222.continuation236('Prüfe die letzte Reparatur am Werkzeug erneut.')==='repair'""")
        for i in [0,3000,6000,9000]:
            if i==6000:
                h.browser.close()
                h.boot(path,page)
                h.ev("window.wrong=1")
            q={0:'source_read '+ref+' offset 0 limit 3000',3000:'Lies den Quellcode weiter.',6000:'Lies ab Offset 6000 weiter.',9000:'Weiter'}[i]
            row,calls=h.submit(q)
            msg=row.get('localDisplay',row['t'])
            assert not calls and 'Offset '+str(i) in msg,(i,msg[:280],row.get('cognition'))
            assert h.ev("""async ([id,i,msg])=>{
              const ix=await X.Source234.active(),x=ix.byId.get(id);
              const {data:d}=await X.EvidenceJournal327.lastRead('legacy',id);
              return d.offset===i&&d.sha256===ix.hash&&msg.endsWith(ix.js.slice(x.start+i,x.start+Math.min(i+3000,x.chars)));
            }""",[ref,i,msg])
            assert any(x.get('evidenceId') in msg for x in row['cognition']['executions'] if x.get('evidenceId'))
            if i==6000:
                assert h.ev("calls.map(x=>x.offset)")==[6000,6000]
                assert set(row['cognition']['applied'])>={'change-on-stall','verify-expectations','evidence-first'}
        print('0, 3000, restart, 6000 (one fault and one retry), 9000: original bytes, journal, zero POSTs')
        stale,posts=h.submit('source_read Forge.build@1 offset 6000')
        assert not posts and 'nicht bestätigt' in str(stale)
        h.ev('window.wrong=2')
        row,_=h.submit('source_read '+ref+' offset 3000')
        assert 'nicht bestätigt' in str(row) and h.ev("calls.length")==5
        assert h.ev("async()=>(await X.EvidenceJournal327.lastRead('legacy')).data.offset")==9000
        # Simulated planner sends the wrong offset. No source transfer on refusal.
        plan=dict(actions=[dict(kind='source_search',term='Forge.build'),dict(kind='source_read',term=ref,offset=0,limit=3000)],reason='Test')
        h.queue[:]=[json.dumps(plan)]
        h.ev("""id=>{window.job=X.EvidenceCycle300.run('Untersuche '+id+' ab Offset 6000','legacy',new AbortController().signal,{selectedConversation:[{text:'Fremdes Gespräch statt JavaScript'}]});}""",ref)
        h.page.get_by_role('button',name='Abbrechen',exact=True).last.click(timeout=10000)
        evidence=h.ev('async()=>(await job).evidence')
        last=evidence['observations'][-1]
        assert last['status']=='declined' and 'data' not in last and h.ev('calls.at(-1).offset')==6000,last
        assert evidence['journalRecovery']['entries'][0]['offset']==9000
        for draft in ['Offset 6000 erfolgreich gelesen','```js\nFremdes Gespräch statt JavaScript\n```']:
            error=h.ev("""async draft=>X.AnswerReview301.review(draft,{currentUserMessage:'source_read'},await job,'legacy',new AbortController().signal,'sim',async()=>'{"edits":[]}').then(()=>null,e=>e.message)""",draft)
            assert error and ('Lesebeleg' in error or 'Codeblock' in error),error
        print('Persistent fault stops, model offset corrected, transfer denied, both unsupported claims stopped')
        h.ev("""async()=>{
          const r=await T.Storage.get('memory','projects:v1');
          r.value.projects.push({...structuredClone(r.value.projects[0]),id:'island',tasks:[]});
          r.value.active='island';await T.Storage.put('memory',r);
        }""")
        h.page.reload();h.wait('window.ready')
        row,requests=h.submit('Lies den Quellcode weiter.')
        assert not requests and 'Keine aktuelle Quellreferenz' in str(row)
        print('Independent project cannot continue private source cursor')
    finally:
        h.browser.close()

def resume(path):
    # Simulate the deadline at the first review, after the generator returned a complete candidate.
    marker="const raw=await Router.ask('Beachte den verbindlichen technischen Katalog"
    assert marker in src
    broken=src.replace(marker,"throw Error('Gesamtzeitlimit erreicht');"+marker)
    h.boot(path,broken)
    try:
        h.seed()
        h.ev("""()=>T.rows.push({role:'user',t:'Idee für ein interaktives Werkzeug mit Klang und zwei Tasten?'},{role:'assistant',t:'Ein eigenes Instrument mit Startknopf und Regler wäre möglich.'})""")
        row,req=h.submit('Dann setze das jetzt um',fixture)
        assert len(req)==1 and len(req[0][0]['conversation'])==2 and 'Gesamtzeitlimit' in str(row),row
        before=h.ev("async()=>(await T.Storage.get('memory','evidence75:legacy')).value")
        assert before['phase']=='incomplete' and before['draftId']
        command=h.ev("async()=>(await T.Storage.get('memory','release:checkpoint')).value.text")
        assert command.startswith('Auftrag wiederaufnehmen: ')
        assert not h.ev("()=>T.Storage.all('tools')")
        print('Deadline: original request, linked candidate and hash persisted')
    finally:
        h.browser.close()
    h.boot(path,src)
    try:
        h.submit('Hallo!', 'Hallo zurück!')
        row,_=h.submit('Offene Aufträge')
        inv=row['t']
        key=next(line.split(' · ')[0] for line in inv.splitlines() if ' · Bau · ' in line)
        assert command=='Auftrag wiederaufnehmen: '+key
        row,req=h.submit('Auftrag wiederaufnehmen: '+key,review,approve=[True,True])
        assert len(req)==1 and req[0][0]['code']==fixture and '2/2' in row['t'],row
        tool,=h.ev("()=>T.Storage.all('tools')")
        assert tool['versions'][0]['draft227']==before['draftId']
        assert before['id'] in row['t']
        # The synthetic rule without a supporting episode is invalidated on refresh.
        assert 'preserve-and-measure' not in row['cognition']['applied']
        assert any(before['draftId'] in line for line in row['cognition']['local'])
        assert h.ev("async()=>(await T.Storage.get('memory','evidence75:legacy')).value.phase")== 'done'
        exercise()
        print('After restart and topic switch: 1 review, no regeneration, 2/2, same draft ID, UI OK')
    finally:
        h.browser.close()

def revise(path):
    page=src.replace('return {editTarget,creativeSelectTool','window.planner=Chain222;return {editTarget,creativeSelectTool')
    h.boot(path,page)
    try:
        # Keep the original operation and add an independent calculation with a UI.
        rhythm=dict(version='1',methods=dict(contract['methods']))
        rhythm['methods']['duration']=dict(description='Dauer in Sekunden bei konstantem Tempo',
            input=dict(type='object',properties=dict(beats=dict(type='integer'),bpm=dict(type='integer')),
                       required=['beats','bpm'],additionalProperties=False),
            output=dict(type='number'),tests=[dict(input=dict(beats=4,bpm=120),expected=2)])
        updated=(fixture.replace(json.dumps(contract),json.dumps(rhythm))
          .replace('content="double"', 'content="double,duration"')
          .replace('<body>', '<body><button id="tempo">Dauer bei 90 BPM</button>')
          .replace('const double=',"""const duration=(beats,bpm)=>beats*60/bpm;
document.getElementById('tempo').onclick=()=>document.getElementById('out').textContent=duration(Number(document.getElementById('num').value),90);
const double=""")
          .replace("m.method!=='double'", "!['double','duration'].includes(m.method)")
          .replace('result:double(m.input.n)',"result:m.method==='duration'?duration(m.input.beats,m.input.bpm):double(m.input.n)"))
        def read():
            tool,=h.ev("()=>T.Storage.all('tools')")
            return tool
        def display(row):
            return row.get('localDisplay',row['t'])
        h.submit(holdout,fixture,review,approve=[True])
        first=read()
        key=first['id']
        button=h.page.get_by_role('button',name='✏️ Farbklang weiterbearbeiten · V1',exact=True).last
        button.click()
        change='Erstelle einen Song-Modus. Bei 90 BPM soll die Dauer der eingegebenen Anzahl Schläge in Sekunden angezeigt werden. Ergänze einen Knopf und die Methode duration.'
        probe='Kannst du dein Werkzeug „Farbklang“ weiterentwickeln? Prüfe die tatsächliche Funktion anhand eines Werkzeugnachweises. Werkzeug-ID '+key
        assert h.ev('q=>planner.plan230(q).kind',probe)=='development'
        unrelated=json.dumps(dict(allowed=True,issues=[],warnings=[],testCoverage='unrelated'))
        row,requests=h.submit(change,fixture,unrelated,updated,review,approve=[True,True])
        assert 'Fachfremde Vertragstests' in str(requests[2][0]['errors'])
        assert requests[3][0]['code']==updated
        assert len(requests)==4 and requests[0][0]['previous']==fixture and requests[0][0]['editTarget']['id']==key
        second=read()
        assert second['id']==key and second['active']==1 and second['versions'][0]==first['versions'][0]
        assert '3/3' in display(row) and 'inspect_source' in str(row['cognition']),row
        exercise()
        f=h.page.frame_locator('.toolWindowBody iframe').last
        f.locator('#num').fill('9')
        # As in exercise(), parent scrolling can move the iframe during a click.
        expect(f.locator('#num')).to_have_value('9')
        expect(f.locator('#tempo')).to_be_visible()
        f.locator('#tempo').focus()
        f.locator('#tempo').press('Enter')
        expect(f.locator('#out')).to_have_text('6')
        print('Actual edit button -> musical requirement -> same ID V2, old function and new 9 beats at 90 BPM OK')
        button.click()
        stale,calls=h.submit('Ergänze einen Regler für das Bild.')
        assert 'nicht mehr aktiv' in display(stale) and not calls and read()==second,stale
        row,calls=h.submit('Kannst du bitte das Werkzeug Farbklang öffnen?',approve=[True])
        assert 'Oberfläche geöffnet' in display(row) and not calls,row
        exercise()
        print('Stale button rejected, natural open via real host OK')
        row,calls=h.submit('Untersuche den Quellcode des Werkzeugs mit der ID '+key,approve=[False])
        assert not calls and 'inspect_source' in str(row['cognition']) and 'inspected' in str(row),row
        row,calls=h.submit('Entwickle es weiter. Der Bildbereich soll eine Farbwahl erhalten.',approve=[False])
        assert not calls and 'nicht freigegeben' in display(row) and read()==second,row
        row,calls=h.submit('Entwickle es weiter. Der Bildbereich soll eine Farbwahl erhalten.',updated.replace('<body>','<body><input type="color" id="ink">'),review,approve=[True,True])
        assert len(calls)==2 and calls[0][0]['previous']==updated and 'Nur bisherige Prüffälle' in display(row),row
        third=read()
        assert third['id']==key and third['active']==2 and third['versions'][:2]==second['versions']
        print('Inspection -> refusal -> explicit follow-up V3, unchanged tests classified as regression only')
        prior=third['versions'][2]['code']
        request='Kannst du das Werkzeug mit der ID '+key+' weiterentwickeln? Ergänze für das Spiel eine Anzeige der Punkte.'
        bad=prior.replace('n*2','n*3').replace('expected": 14','expected": 21').replace('expected": -4','expected": -6')
        row,calls=h.submit(request,bad,review,approve=[True,True])
        assert len(calls)==2 and 'Vorversion bleibt aktiv' in display(row) and read()==third,row
        print('Old expectations independently replayed despite modified declarations, regression blocked')
        h.browser.close()
        h.boot(path,src)
        row,calls=h.submit('Öffne bitte das Werkzeug mit der ID '+key,approve=[True])
        assert not calls and key in display(row)
        h.page.get_by_role('button',name='Vollbild oder zurück').last.click()
        exercise()
        assert read()==third
        h.page.get_by_role('button',name='Vollbild oder zurück').last.click()
        print('Restart -> reopen exact ID without any external request OK')
        good=prior.replace('<body>','<body><output id="points">0</output>')
        row,calls=h.submit('Könntest du dein Werkzeug „Farbklang“ weiterentwickeln? Füge eine Punkteanzeige für das Spiel hinzu.',good,review,approve=[True,True])
        assert len(calls)==2 and calls[0][0]['previous']==prior and read()['active']==3
        expect(h.page.frame_locator('.toolWindowBody iframe').last.locator('#points')).to_have_text('0')
        print('Named spoken-style request -> V4 with game display, no inventory answer')
    finally:
        h.browser.close()

def mismatch(path):
    h.boot(path,src)
    try:
        h.submit(holdout,fixture,review,approve=[True])
        tool,=h.ev("()=>T.Storage.all('tools')")
        draft=json.dumps(dict(answer='Entwurf erfolgreich repariert!',expected=33))
        plan=json.dumps(dict(intent='INVOKE_TOOL',method='double',toolId=tool['id'],input=dict(n=11)))
        row,calls=h.submit('Prüfe durch tatsächliche Werkzeugausführung mit einem Werkzeug das Doppelte von 11.',draft,plan,approve=[True])
        result=row.get('localDisplay',row['t'])
        assert len(calls)==2 and 'erfolgreich repariert' not in result and 'Abweichung' in result and '22' in result and 'EvidenceID' in result,result
        print('Actual isolated result 22 vs expected 33, original receipt visible and false success suppressed')
    finally:
        h.browser.close()

def stream_resume(path):
    # Simulate the transport only. Close the browser while read() is pending,
    # before any finish marker, network error or catch block can save state.
    h.boot(path,src)
    try:
        large=fixture.replace('<body>','<body><!--'+'Inhalt '*2300+'-->')
        h.submit(holdout,large,review,approve=[True])
        first,=h.ev("()=>T.Storage.all('tools')")
        status=dict(before='<body>',after='<body><span title="}">Status</span>')
        legend=dict(before='<input type="number"',after='<label>Wert</label><input type="number"')
        message=json.dumps(status)
        h.ev("""parts=>{
          const real=window.fetch;
          window.fetch=async (url,opts)=>{
            if(!String(url).includes('api.groq.com')||opts?.method!=='POST')return real(url,opts);
            const stream=new ReadableStream({start(controller){
              for(const content of parts)controller.enqueue(new TextEncoder().encode('data: '+JSON.stringify({choices:[{delta:{content}}]})+'\\n\\n'));
            }});
            return new Response(stream,{headers:{'Content-Type':'text/event-stream'}});
          }
        }""",[message[:message.index('\\')+1],message[message.index('\\')+1:],'\n{"before":"partial'])
        h.loc('#prompt').fill('Erweitere Werkzeug-ID '+first['id']+' um Status und Legende.')
        h.loc('#send').click()
        h.page.get_by_role('button',name='Ja',exact=True).last.click()
        h.wait("(async()=>!!(await T.Storage.get('memory','evidence75:legacy'))?.value.patch?.edits?.length)()")
        assert h.ev('()=>T.busy')
        h.browser.close()
        h.boot(path,src)
        def job():
            return h.ev("async()=>(await T.Storage.get('memory','evidence75:legacy')).value")
        pending=job()
        assert pending['patch']['edits']==[status]
        def store(value):
            h.ev("value=>T.Storage.put('memory',{id:'evidence75:legacy',value})",value)
        resume='Bauauftrag fortsetzen'
        store(dict(pending,patch=dict(pending['patch'],hash='0'*64)))
        row,calls=h.submit(resume,approve=[True])
        assert not calls and 'Teiländerungen nicht' in str(row),row['t'][:450]
        store(pending)
        # Simulated network interruption after one additional complete object.
        # Router must rebuild the next eligible model's actual request.
        extra=dict(before='</body>',after='<footer>Info</footer></body>')
        h.ev("""content=>{
          const real=window.fetch;
          window.fetch=async (url,opts)=>{
            if(!String(url).includes('api.groq.com')||opts?.method!=='POST')return real(url,opts);
            window.fetch=real;
            window.failedModel=JSON.parse(opts.body).model;
            let sent=false;
            return new Response(new ReadableStream({pull(controller){
              if(sent){controller.error(new TypeError('simulated disconnect'));return}
              sent=true;
              controller.enqueue(new TextEncoder().encode('data: '+JSON.stringify({choices:[{delta:{content}}]})+'\\n\\n'));
            }}),{headers:{'Content-Type':'text/event-stream'}});
          }
        }""",json.dumps(extra)+'\n{"before":"cut')
        row,calls=h.submit(resume,'{"before":"partial',approve=[True])
        pending=job()
        assert len(calls)==1 and calls[0][2]!=h.ev('()=>window.failedModel'),row['t'][:500]
        assert pending['patch']['edits']==calls[0][0]['edits']==[status,extra],row['t'][:500]
        assert [x['kind'] for x in pending['revision378']['attempts']][-2:]==['transport','incomplete']
        print('Simulated SSE disconnect, alternate eligible model and another interruption retained both edits')
        for edit,reason in [(dict(status,after='conflict'),'Widersprüchliche'),(dict(before='body>',after='x'),'mehrdeutig'),
                            (dict(before='<body><!--',after='y'),'Gleiche Patchposition')]:
            store(pending)
            row,calls=h.submit(resume,json.dumps(edit)+'\n{"done":true}','{"done":true}',approve=[True])
            saved=job()['patch']
            assert len(calls)==2 and reason in str(row) and saved['edits']==pending['patch']['edits'],row['t'][:450]
            assert saved['hash']==pending['patch']['hash'] and saved['conflicts379']['pending'][0]['block']['origin']=='generated'
            assert calls[1][0]['repair'][0]['ref']=='C1'
        store(pending)
        # An exact replay must not insert the same element twice.
        page=json.dumps(status)+'\n'+json.dumps(legend)+'\n{"more":true}'
        end=json.dumps(dict(before='</title>',after=' V2</title>'))+'\n{"done":true}'
        row,calls=h.submit(resume,page,end,review,approve=[True,True])
        assert len(calls)==3 and calls[1][0]['edits']==[status,extra,legend] and job()['patchProof']['count']==4,row['t'][:500]
        saved,=h.ev("()=>T.Storage.all('tools')")
        assert saved['active']==1 and saved['versions'][1]['code'].count(status['after'])==1
        exercise()
        print('Live SSE browser shutdown, restart, tampered hash, conflict, overlap, duplicate and two-page revision OK')
    finally:
        h.browser.close()

def anchor_conflicts(path):
    # Simulated providers. Real Router, IndexedDB, SHA-256, UI and candidate tests.
    source=src.replace('const Source234=','const Source234=window.compact379=')
    h.boot(path,source)
    try:
        cases=h.ev("""()=>{
          const a={before:'bc',after:'X',offset:1};
          const probe=(x,prior=[])=>{
            try{compact379.applyCompact('abcde',[...prior,{...a,...x}]);return 'accepted'}
            catch(e){return e.patchFault.code}
          };
          return [probe({offset:-1}),probe({offset:1.2}),probe({offset:9}),probe({offset:0}),
           probe({offset:4}),probe({after:'bc'}),probe({},[a]),probe({offset:0},[a]),
           probe({offset:2},[a]),probe({before:'x'.repeat(16001)}),probe({after:'x'.repeat(20001)})];
        }""")
        assert cases==['negative_offset','offset_type','offset_range','mismatch','range','noop','same_offset',
                       'wrong_order','overlap','anchor_limit','replacement_limit'],cases
        def job():
            return h.ev("async()=>(await T.Storage.get('memory','evidence75:legacy')).value")
        def store(value):
            h.ev("value=>T.Storage.put('memory',{id:'evidence75:legacy',value})",value)
        def lines(*edits):
            return '\n'.join(map(json.dumps,edits))+'\n{"done":true}'
        def tools():
            return h.ev("()=>T.Storage.all('tools')")
        large=fixture.replace('</head>','<!--'+'Basis '*2800+'--></head>')
        h.submit(holdout,large,review,approve=[True])
        first,=tools()
        status=dict(before='<body>',after='<body><span>Status</span>')
        legend=dict(before='<input type="number"',after='<label>Wert</label><input type="number"')
        foot=dict(before='</body>',after='<footer>Info</footer></body>')
        overlap=dict(before='ody><input',after='ody><label>Wert</label><input')
        task='Erweitere Werkzeug-ID '+first['id']+' um Status, Legende und Fußzeile.'
        resume='Bauauftrag fortsetzen'
        row,calls=h.submit(task,lines(status,overlap,foot),lines(dict(repair='C1',edits=[status])),approve=[True])
        pending=job()
        assert len(calls)==2 and tools()==[first] and pending['patch']['edits']==[status,foot],row['t'][:600]
        assert calls[0][2]!=calls[1][2] and calls[1][0]['edits']==[status,foot]
        assert calls[1][0]['section']['previousFailures']==1 and calls[1][0]['repair'][0]['code']=='overlap'
        issue,=pending['patch']['conflicts379']['pending']
        assert issue['code']=='overlap' and issue['last']=='scope'
        logs=h.ev("async()=>(await T.Storage.all('memory')).filter(x=>x.id.startsWith('anchor379:'))")
        assert len(logs)==2
        event,=[r['value'] for r in logs if r['value']['code']=='overlap']
        assert event['binding']['baseHash']==pending['patch']['baseHash']==event['binding']['sourceHash']
        assert event['block']['origin']==event['other']['origin']=='generated' and len(event['other']['blockHash'])==64
        h.browser.close()
        h.boot(path,source)
        assert job()==pending
        corrupt=json.loads(json.dumps(pending))
        corrupt['patch']['conflicts379']['pending']=[]
        store(corrupt)
        row,calls=h.submit(resume,approve=[True])
        assert not calls and 'geändert' in str(row) and tools()==[first],row['t'][:500]
        # An intact, SHA-bound prior record containing a conflicting block.
        # Seed the old format only in this temporary profile.
        h.ev("""async ([j,bad])=>{
          const p=j.patch,{edits,hash,rollbackCount,contextHash,conflicts379,...binding}=p;
          const sha=async data=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(data))))).map(v=>v.toString(16).padStart(2,'0')).join('');
          delete p.conflicts379;
          p.edits.splice(1,0,bad);
          p.hash=await sha([binding,p.edits]);
          p.contextHash=await sha([j.project,j.request,p.hash,p.rollbackCount]);
          await T.Storage.put('memory',{id:'evidence75:legacy',value:j});
        }""",[pending,overlap])
        row,calls=h.submit(resume,lines(dict(repair='other',edits=[legend])),lines(),approve=[True])
        issue,=job()['patch']['conflicts379']['pending']
        assert issue['block']['origin']==issue['other']['origin']=='stored' and issue['code']=='overlap'
        assert len(calls)==2 and calls[0][0]['edits']==[status,foot] and tools()==[first]
        h.browser.close()
        h.boot(path,source)
        row,calls=h.submit(resume,lines(dict(repair='C1',edits=[legend])),review,approve=[True,True])
        assert len(calls)==2 and calls[0][0]['repair'][0]['ref']=='C1' and calls[0][0]['edits']==[status,foot],row['t'][:500]
        second,=tools()
        assert second['active']==1 and second['versions'][0]==first['versions'][0]
        expected=large
        for edit in [status,legend,foot]:
            expected=expected.replace(edit['before'],edit['after'])
        assert second['versions'][1]['code']==expected
        exercise()
        print('Compact diagnoses',cases,'stored/generated overlap, locked edits, SHA guard, two restarts, selective repair and original method OK')
        # A repair-only response must not consume the next planned page.
        huge=dict(before='<!--'+'Basis '*2800+'-->',after='<!--Neu-->')
        missing=dict(before='</title >',after=' V3</title>')
        button=dict(before='Verdoppeln</button>',after='Doppelt</button>')
        intermediate=dict(before='Doppelt</button>',after='<small>Hinweis</small>')
        shorter=dict(before='<!--Basis ',after='<!--Neu Basis ')
        exact=dict(before='</title>',after=' V3</title>')
        hint=dict(before='<output id="out">',after='<small>Hinweis</small><output id="out">')
        fix=lines(dict(repair='C1',edits=[shorter]),dict(repair='C2',edits=[exact]),
                  dict(repair='C3',edits=[hint]))
        row,calls=h.submit('Erweitere Werkzeug-ID '+first['id']+' um einen Titelzusatz und Hinweis am Knopf Doppelt.',
                           lines(huge,missing,button,intermediate).replace('"done"', '"more"'),fix,approve=[True])
        assert len(calls)==2 and calls[1][0]['edits']==[button] and tools()==[second],row['t'][:600]
        assert [x['code'] for x in calls[1][0]['repair']]==['anchor_limit','missing','intermediate']
        assert job()['patch']['conflicts379']['resumePage'] and not job()['patch']['conflicts379']['pending']
        tail=dict(before='</footer>',after='!</footer>')
        row,calls=h.submit(resume,lines(tail),review,approve=[True,True])
        assert len(calls)==2 and 'repair' not in calls[0][0] and calls[0][0]['edits']==[button,shorter,exact,hint]
        for edit in [button,shorter,exact,hint,tail]:
            expected=expected.replace(edit['before'],edit['after'])
        third,=tools()
        assert third['active']==2 and third['versions'][2]['code']==expected
        exercise()
        print('Three targeted repairs in one attempt, shortened anchor, stale text and intermediate-only anchor OK')
    finally:
        h.browser.close()

def source391(path):
    app=src.replace('return {editTarget,creativeSelectTool',
      'window.R={Chain222,Source234,EvidenceCycle300,EvidenceJournal327};return {editTarget,creativeSelectTool')
    h.boot(path,app)
    try:
        # Simulated answer. The required input is checked separately against the running script.
        for name in ['GitHub196.gate','Source234.locate']:
            question='Welche Aufgabe erfüllt '+name+'? Untersuche dazu den lokalen Funktionsquelltext. Keine Änderungen oder Funktionstests.'
            row,calls=h.submit(question,'Statische Einschätzung aus einem Ausschnitt.',json.dumps(dict(edits=[])),approve=[True])
            assert len(calls)==2 and 'Statische Einschätzung' in row.get('localDisplay',row['t']),row['t'][:360]
            obs=calls[0][0]['evidenceCycle']['observations']
            assert len(obs)==1 and obs[0]['kind']=='source_read' and obs[0]['status']=='returned'
            d=obs[0]['data']
            assert d['qualified']==name and d['code'] in src and d['code'].startswith('function '+name.split('.')[1]+'(')
            assert h.ev("""async d=>(await R.EvidenceJournal327.lastRead('legacy',d.id)).data.code===d.code""",d)
        row,calls=h.submit(question,approve=[False])
        assert not calls and 'SOURCE_TRANSFER_DECLINED' in row.get('localDisplay',row['t'])
        row,calls=h.submit(question.replace(name,'Other.notRegistered'))
        assert not calls and 'offen' in row.get('localDisplay',row['t']),row['t'][:180]
        row,calls=h.submit(question+' Nur lokal.')
        assert not calls and 'function locate(' in row.get('localDisplay',row['t'])
        for extra in [' Keine Werkzeugaufrufe.', ' auf GitHub.']:
            assert not h.ev('q=>R.EvidenceCycle300.sectionRequest(q)?.analysis',question+extra)
        # The planner stops after metadata. One retry must get the cursor and real source IDs.
        before=len(h.posts)
        ref=h.ev("async()=>R.Source234.locate(await R.Source234.active(),'GitHub196.decode').id")
        def plan(*actions):return json.dumps(dict(actions=list(actions),reason='Simulierte Methodenwahl'))
        h.queue[:]=[plan(dict(kind='source_search',term='GitHub')),plan(),
                    plan(dict(kind='source_search',term='GitHub',offset=8)),
                    plan(dict(kind='source_read',term=ref))]
        h.ev('''()=>{window.cycle=R.EvidenceCycle300.run('Finde die Deklarationen für GitHub. Lies anschließend die benötigten Funktionsquelltexte.','legacy',new AbortController().signal,{});}''')
        h.page.get_by_role('button',name='Abbrechen',exact=True).last.click(timeout=10000)
        evidence=h.ev('async()=>(await cycle).evidence')
        packets=[x[0] for x in h.posts[before:]]
        assert len(packets)==4 and packets[2]['observations'][0]['nextOffset']==8
        assert any(d['id']==ref for d in packets[3]['confirmedSourceRefs'])
        assert [x['status'] for x in evidence['observations']]==['returned','returned','declined']
        assert sum(d['status']=='incomplete' for d in evidence['decisions'])==1
        assert 'abgelehnt' in h.ev('async()=>R.EvidenceCycle300.missingSource(await cycle)')
        # Repository excerpts cannot satisfy local, wrong-file or wrong-commit requests.
        checks=h.ev("""()=>{
          const c=R.Chain222,q='Untersuche den Quellcode von index.html auf GitHub', sha='b'.repeat(40);
          const data={repository:'jimborne-png/Fidorla',branch:'main',commit:sha,tree:sha,blob:sha,sha256:'c'.repeat(64),path:'index.html',verified:true,code:'var a=3;',characters:100,offset:10};
          const ok=(text,extra={})=>c.progress230(c.plan230(text),[{id:'test',toolId:'host:github',method:'read',readOnly:true,result:{...data,...extra}}])[0].done;
          return [ok(q),ok(q+' Commit '+sha),ok(q+' Commit '+'a'.repeat(40)),ok(q,{verified:false}),ok(q,{code:''}),ok(q,{path:'sw.js'}),ok(q,{offset:99}),ok('Untersuche den lokalen Quellcode der Hauptanwendung.'),ok(q,{repository:'other/app'}),ok(q+' Offset 6'),ok(q+' und sw.js'),ok(q.replace('index.html','manifest.json')),
            ok(q.replace('index.html','„sw.js“')),ok(q+' Commit „'+'a'.repeat(40)+'“'),
            c.progress230(c.plan230(q+' und sw.js'),[])[0].label.includes('undefined')];
        }""")
        assert checks==[True,True]+13*[False],checks
        print('391: named functions, real local reads, scoped consent, offline-only, stale ID and GitHub receipt constraints OK',flush=True)
    finally:
        h.browser.close()

def intent391(path):
    app=src.replace('return {editTarget,creativeSelectTool',
      'window.R={Chain222,Forge,ActionFirst238};return {editTarget,creativeSelectTool')
    h.boot(path,app)
    try:
        # Run real send(), dialog selection, IndexedDB and receipts. Only provider answers are fixtures.
        for question in [
          'Dein Vergleich mit dem Rennpferd gefällt mir. Was würdest du vereinfachen? Der Werkzeugkasten bleibt geschlossen.',
          'Stell dir vor, du wärst die Leiterin. Was würdest du zuerst ändern? Die Werkzeuge ruhen.',
          'Es handelt sich zunächst ausschließlich um einen konzeptionellen Entwicklungsauftrag. Wie würdest du positive und negative Erfahrungen nutzen? Welche möglichen Ursachen gibt es? Keine Werkzeugentwicklung.',
          'Rein theoretisch gefragt, warum sind negative Ergebnisse bei Werkzeugen hilfreich? Keine technischen Aktionen.',
          'Dein Vergleich mit dem Atelier war schön. Wie klingt eine Geschichte über zwei Werkzeuge?']:
            row,calls=h.submit(question,'Eine ruhige Erzählung.')
            assert len(calls)==1 and 'ruhige Erzählung' in row['t'] and not row['cognition'].get('executions'),row['t'][:200]
        row,calls=h.submit('Nur konzeptionell, welche Möglichkeiten hast du für GitHub und Quellcode? Ohne Werkzeugaufrufe.','Ein Überblick.')
        tools=calls[0][0]['context']['callableTools']
        assert len(calls)==1 and {t['id'] for t in tools}=={'host:github','host:source'}
        assert all('read' in t['methods'] and 'code' not in t for t in tools) and not row['cognition'].get('executions')
        _,calls=h.submit('Wie geht es dir?','Hallo!')
        assert len(calls)==1 and 'callableTools' not in calls[0][0]['context']
        assert h.ev("""async()=>!(await T.Storage.all('memory')).some(r=>/^(diagnosis291|order230):/.test(r.id))""")
        for q,want in [('Ermittle durch eine rein lesende Bestandsabfrage die Werkzeug-ID. Keine Fortsetzung des Bauauftrags.',False),
                       ('„Diagnostiziere den Patchkonflikt“ ist ein Beispiel.',False),
                       ('Diagnostiziere den Patchkonflikt nicht.',False),
                       ('Warum scheitert der Patchanker?',True),('Bauauftragsdiagnose C2',True)]:
            assert h.ev('q=>R.Forge.diagnosisIntent382(q)',q)==want,q
        assert h.ev("()=>R.Chain222.matches('Bitte vergleiche die Werkzeuge aus diesem Projekt.')")
        assert h.ev("()=>R.Chain222.diagnosisIntent291('Untersuche die negativen Erfahrungen mit meinen Werkzeugen.')")
        for q,marker in [('Bauauftragsdiagnose','Kein offener Patch'),('Erfahrungsdiagnose','Lesende Erfahrungsdiagnose')]:
            row,calls=h.submit(q)
            assert not calls and marker in row.get('localDisplay',row['t']),row['t'][:240]
        print('391: conversation, denied and affirmative diagnostics, local commands OK',flush=True)
    finally:
        h.browser.close()

def binding390(path):
    app=src.replace('const Learning306=','window.ow=OpenWork305;const Learning306=').replace('return {editTarget,creativeSelectTool','window.boundTool=toolAction;return {editTarget,creativeSelectTool')
    h.boot(path,app)
    try:
        row,calls=h.submit('Gedankenexperiment zu einer heutigen Version. Wie würdest du ein altes Werkzeug untersuchen? Ohne Werkzeugaufrufe.', 'Ich würde zuerst den Auftrag klären.')
        assert len(calls)==1 and 'Auftrag klären' in row['t'] and not row['cognition'].get('executions'),row['t'][:260]
        row,calls=h.submit('Nur konzeptionell und rein lokal. Wie würdest du eine Anwendung beurteilen?')
        assert not calls and 'Nichts übertragen' in row['t']
        h.submit(holdout,fixture,review,approve=[True])
        first,=h.ev("()=>T.Storage.all('tools')")
        name='Erweitere Werkzeug-ID '+first['id']
        for suffix,blocked in [(' für Version 7 um eine Legende.',False),(' von Version 2 auf Version 3.',True)]:
            v=h.ev("q=>boundTool(q,'legacy',null,null,null)",name+suffix)
            assert v and ('error' in v)==blocked,v
        inspect="""async ([key,meta,stop])=>{
          const tool=await T.Storage.get('tools',key);
          const sourceHash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(tool.versions[0].code))),b=>b.toString(16).padStart(2,'0')).join('');
          const q='Untersuche rein lesend Werkzeug-ID '+key+'\\nAktive Version: 1\\n'+(meta?'Metadaten und Funktionssignaturen':'Lies den tatsächlichen Funktionsquellcode von double')+'\\nKeine Änderungen\\nKeine Tests\\nKeine Ausführung\\nKeine Aktivierung\\nBerichte die Grenzen.';
          let prompts=0,consent=0,leak=false;
          const ask=async (_,raw,n,opts)=>{
            const d=JSON.parse(raw);prompts++;
            if(!stop&&prompts===1&&raw.includes('n=>n*2'))leak=true;
            const prev=d.observations?.filter(x=>x.status==='returned')||[],last=prev.at(-1);
            let r;
            if(d.originalSections)r={strategy:'Lesen',criteria:d.originalSections.map(()=>'Werkzeug prüfen')};
            else if(!prev.length||!meta&&!last.sourceApproved)
             r={action:'call',toolId:'host:tools',method:'inspect_source',input:{toolId:key,...(prev.length?{functionName:'double'}:{})},reason:'Quellumfang prüfen'};
            else if(stop)throw Error('HTTP 429');
            else r={action:'finish',answer:'Geprüfter Ausschnitt',lesson:null,requirements:d.plan.requirements.map(x=>({id:x.id,status:'supported',evidence:[last.evidenceId],note:'Inspektion'}))};
            if(!opts.validate(r))throw Error('rejected '+JSON.stringify(r));
            return JSON.stringify(r);
          };
          const answer=await ow.run(q,'legacy',new AbortController().signal,{inspection:{id:key,project:'legacy',version:0,sourceHash},ask,ready:()=>true,confirmSource:()=>++consent>0,model:()=> 'simulation'});
          const rec=(await T.Storage.all('memory')).filter(r=>r.id.startsWith('open-work305:legacy:')).map(r=>r.value).sort((a,b)=>b.time-a.time)[0];
          return {prompts,leak,consent,answer:answer.slice(0,200),state:rec?.state,reason:rec?.stopReason,gates:rec?.result?.gates,resumed:rec?.resumedFrom,id:rec?.id,requirements:rec?.plan?.requirements?.length,read:rec?.observations.map(o=>[o.method,o.reason?.slice(0,100)])};
        }"""
        r=h.ev(inspect,[first['id'],True,False])
        assert r['gates'].get('boundMetadataRead') and not r['consent'] and r['requirements']==1 and r['state']=='model-supported-with-host-evidence',r
        a=h.ev(inspect,[first['id'],False,True])
        assert a['consent']==1 and a['state']=='incomplete',a
        b=h.ev(inspect,[first['id'],False,False])
        assert not b['leak'] and b['consent']==1 and b.get('resumed')==a['id'] and b['gates'].get('boundFunctionRead') and b['state']=='model-supported-with-host-evidence',b
        print('Discussion without calls, version roles, proportional metadata and exact source after renewed consent OK',flush=True)
    finally:
        h.browser.close()

def refinement390(path):
    h.boot(path,src)
    try:
        draft=dict(allowed=True,prompt='Erstelle einen lokalen Kalender mit einer Wochenübersicht.',intro='Die Wochenübersicht kann lokal entstehen.',roadmap=dict(goal='Kalender',v1='Woche',v2='Monat',v3='Jahr'))
        row,calls=h.submit('Nur planen. Entwickle ein Werkzeug für die Einteilung meiner Woche.',json.dumps(draft))
        assert len(calls)==1 and 'capabilities' in calls[0][0] and not h.ev("()=>T.Storage.all('tools')"),row['t'][:320]
        assert h.loc('[aria-label="Veredelten Auftrag bearbeiten"]').input_value()==draft['prompt']
        assert not h.page.get_by_role('button',name='Optimierten Entwurf bauen').count()
        h.page.get_by_role('button',name='Entwurf ins Eingabefeld übernehmen').click()
        assert h.loc('#prompt').input_value()==draft['prompt'] and not h.ev("()=>T.Storage.all('tools')")
        print('Planning request reached prompt refiner, no production or activation OK',flush=True)
    finally:
        h.browser.close()

def choices390(path):
    h.boot(path,src)
    try:
        h.page.set_viewport_size(dict(width=390,height=844))
        prompt='Erstelle ein Spiel mit einer ganzen begehbaren Galaxie und Millionen gleichzeitig handelnden Piloten.'
        options=[dict(title='Flug',text='Erkunde zunächst zwei belebte Sternsysteme mit dem Schiff.'),
                 dict(title='Handel',text='Beginne mit einer Sternkarte für einen galaktischen Handelsplatz.')]
        reply=json.dumps(dict(reason='Die Piloten können hier nur in kleiner Zahl einzeln handeln.',options=options))
        row,calls=h.submit(prompt,reply,approve=[True])
        assert len(calls)==1 and calls[0][0]['history']==[] and calls[0][0]['limits']['generationTokens']==6500,calls
        assert 'Welche Richtung' in row['t'] and not h.ev("()=>T.Storage.get('assets','gameLab')"),row['t']
        assert h.loc('.creativeOption').count()==2
        row,calls=h.submit('Vorschlag 2')
        assert not calls and 'ausgewählt' in row['t'],row['t']
        game="""<!doctype html><html lang="de"><head><title>Sternenmarkt</title></head>
        <body><canvas width="250" height="250"></canvas>
        <script>const canvas=document.querySelector('canvas'),ctx=canvas.getContext('2d');
        let trade=0;canvas.onclick=()=>ctx.fillText('Handel '+(++trade),20,20*trade);</script></body></html>"""
        row,calls=h.submit('Mach mal',json.dumps(dict(prompt='Lokaler Sternenmarkt')),game,approve=[True])
        assert len(calls)==2 and options[1]['text'] in calls[0][0]['request'] and options[0]['text'] not in calls[0][0]['request'],str(row)[:380]
        assert h.ev("async()=>(await T.Storage.get('assets','gameLab'))?.data.source")==game,row['t'][:320]
        print('Mobile viewport, feasibility choice, selected direction and real studio readback OK',flush=True)
    finally:
        h.browser.close()

def receipts390(path):
    app=src.replace('const Learning306=','window.ow=OpenWork305;const Learning306=')
    h.boot(path,app)
    try:
        # Interrupt after a real read, reopen the same isolated profile.
        run="""async interrupt=>{
          const text='Prüfe rein lesend die vorhandenen Testfälle der Werkzeuge im Bestand.';
          const seen=[];
          const ask=async (_,raw,budget,opts)=>{
            const d=JSON.parse(raw);seen.push(d);
            if(interrupt&&seen.length===3)throw Error('HTTP 503');
            const r=d.originalSections?{strategy:'Bestandsprüfung',criteria:d.originalSections.map(()=>'Bestand lesen')}:
              interrupt?{action:'call',toolId:'host:tools',method:'list',input:{},reason:'Register lesen'}:
              {action:'finish',answer:'Bestand gelesen',lesson:null,requirements:d.plan.requirements.map(x=>({id:x.id,status:'supported',evidence:d.observations.filter(o=>o.method==='list'&&o.toolId==='host:tools').map(o=>o.evidenceId),note:'Bestand'}))};
            if(!opts.validate(r))throw Error('rejected '+JSON.stringify(r));
            return JSON.stringify(r);
          };
          await ow.run(text,'legacy',new AbortController().signal,{ask,ready:()=>true,model:()=> 'simulation'});
          const rec=(await T.Storage.all('memory')).filter(r=>r.id.startsWith('open-work305:legacy:')).map(r=>r.value).sort((a,b)=>b.time-a.time)[0];
          return {id:rec.id,reason:rec.stopReason,state:rec.state,resumed:rec.resumedFrom,n:seen.length,calls:rec.hostCalls,prior:seen[0]?.observations?.some(o=>o.reusedFrom)};
        }"""
        r=h.ev(run,True)
        assert r['n']==3 and r['state']=='incomplete' and r['calls']==1,r
        # Synthetic historical envelope, same authenticated plan/return as above.
        checks=h.ev("""async id=>{
          const row=await T.Storage.get('memory',id),r=row.value;
          const text='Prüfe rein lesend die vorhandenen Testfälle der Werkzeuge im Bestand.';
          const hash=async s=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(s))),b=>b.toString(16).padStart(2,'0')).join('');
          const accept=async (v,later=[])=>!!(await ow.resumeCandidate([{id,value:v},...later],'legacy',r.requestHash,text,r.policy,r.experience,hash)).candidate;
          const old={...r,htmlVersion:'2.3.389'};
          const altered=structuredClone(old);
          altered.observations.at(-1).resultHash='0'.repeat(64);
          const blocker={...old,id:id+'-blocked',time:r.time+1,hostCalls:0,testBatches:0,testRequests:0,decisions:[],observations:old.observations.slice(0,1),plan:null,
           stopReason:'Fortsetzung nicht bestätigt: Vorheriger Nachweis hat kein kompatibles oder sicheres Format. Kein automatischer Neustart.'};
          return [await accept({...r,htmlVersion:'2.3.394'}),await accept({...r,htmlVersion:'2.3.395'}),await accept({...r,htmlVersion:'2.3.396'}),await accept({...r,htmlVersion:'2.3.390'}),await accept(old),await accept(old,[{id:blocker.id,value:blocker}]),await accept(altered),await accept({...old,version:'other'}),
            await accept({...old,htmlVersion:'99.0.0'}),await accept({...old,project:'other'})];
        }""",r['id'])
        assert checks==[True,True,True,True,True,True,False,False,False,False],checks
        h.browser.close()
        h.boot(path,app)
        after=h.ev(run,False)
        assert after.get('resumed')==r['id'] and after['n']==1 and after['prior'] and after['calls']==1 and after['state']=='model-supported-with-host-evidence',after
        print('OpenWork real read, interrupted simulated provider, restart, verified receipt reuse OK',flush=True)
    finally:
        h.browser.close()

def open_work(path):
    h.boot(path,src.replace('const Learning306=','window.ow=OpenWork305;const Learning306='))
    try:
        for q in ['Prüfe rein lesend die vorhandenen Testfälle und Sollwerte.',
                  'Nur lesen. Vergleiche die Werkzeuge mittels A/A/B.',
                  'Analysiere ausschließlich lesend die Funktionstests. Führe keine Tests aus.',
                  'Prüfe die Sollwerte ohne Funktionstests.']:
            flags=h.ev('q=>ow.policy(q)',q)
            assert flags['noExec'] and not flags['wantsTest'],flags
        assert h.ev("()=>ow.policy('Führe isolierte Funktionstests durch.').wantsTest")
        result=h.ev("""async()=>{
          const q='Prüfe rein lesend die Testfälle der registrierten Werkzeuge anhand des Bestands.';
          let step=0;
          const ask=async (_,raw,optsBudget,opts)=>{
            const data=JSON.parse(raw);
            const v=step++===0?{strategy:'Bestandsprüfung',...(data.originalSections?{criteria:data.originalSections.map(()=>'Bestand lesen')}:{requirements:[{quote:q,criterion:'Bestand prüfen'}]})}
             :step===2?{action:'call',toolId:'host:tools',method:'list',input:{},reason:'Werkzeugregister sichten'}
             :step===5?{action:'call',toolId:'host:quality',method:'list',input:{},reason:'Prüfberichte lesen'}
             :{action:'finish',answer:'Stand der Nachweise',lesson:null,requirements:data.plan.requirements.map(x=>({id:x.id,status:'supported',evidence:step<6?['invented']:data.observations.filter(o=>o.evidenceId).map(o=>o.evidenceId),note:'Bestand'}))};
            if(!opts.validate(v))throw Error('Rejected step '+step+' '+JSON.stringify(v));
            return JSON.stringify(v);
          };
          const answer=await ow.run(q,'legacy',new AbortController().signal,{ask,ready:()=>true,model:()=> 'simulation'});
          const rec=(await T.Storage.all('memory')).find(r=>r.id.startsWith('open-work305:legacy:'))?.value;
          return {step,answer:answer.slice(0,350),calls:rec?.hostCalls,tests:rec?.testRequests,state:rec?.state,
            reason:rec?.stopReason,actions:rec?.decisions.map(x=>x.action),gates:rec?.result?.gates,domain:rec?.result?.domainCompletionVerified};
        }""")
        assert result['tests']==0 and result['actions']==['call','finish','finish','call','finish'],result
        assert result['state']=='model-supported-with-host-evidence' and result['domain']==False and result['gates']['requiredTestReadBack'] is None,result
        print('Read-only OpenWork: two unsupported finishes, additional source, zero executions, no domain claim OK')
    finally:
        h.browser.close()

def dependent_repair(path):
    # Provider replies are simulated. The router, Chromium profile, transactions,
    # clocks, SHA-256 checks and the isolated tool host run normally.
    h.boot(path,src)
    try:
        def lines(*items):
            return '\n'.join([*map(json.dumps,items),'{"done":true}'])
        def job():
            return h.ev("async()=>(await T.Storage.get('memory','evidence75:legacy')).value")
        def tools():
            return h.ev("()=>T.Storage.all('tools')")
        def read(key):
            return h.ev("async key=>(await T.Storage.get('memory',key)).value",key)
        def put(key,value):
            h.ev("([id,value])=>T.Storage.put('memory',{id,value})",[key,value])
        large=fixture.replace('</head>','<!--'+'Basis '*2300+'--></head>')
        h.submit(holdout,large,review,approve=[True])
        first,=tools()
        status=dict(before='<body>',after='<body><span>Status</span>')
        label=dict(before='<input type="number"',after='<label>Wert</label><input type="number"')
        footer=dict(before='</body>',after='<footer>Info</footer></body>')
        dependent=dict(before='<footer>Info</footer></body></html>',after='<footer>Hinweis</footer></body></html>')
        saved=[footer,status,label] # submitted order differs from source order
        task='Erweitere Werkzeug-ID '+first['id']+' um Status, Legende und Fußzeile Hinweis.'
        resume='Bauauftrag fortsetzen'
        row,calls=h.submit(task,lines(*saved,dependent),lines(dependent),approve=[True])
        state=job()
        assert len(calls)==2 and tools()==[first] and state['patch']['edits']==saved,row['t'][:450]
        target,=state['patch']['conflicts379']['pending']
        assert target['code']=='intermediate' and target['ref']=='C1'
        assert state['patch']['conflicts379']['delivery380']['detail']=='reference'
        proposed,=calls[1][0]['repair']
        confirm=proposed['confirmation']
        assert proposed['proposal']==dependent and confirm['repair']=='C1' and len(confirm['confirm'])==64
        h.browser.close()
        h.boot(path,src)
        assert job()==state
        event=read(target['firstEvent'])
        put(target['firstEvent'],dict(event,after='changed'))
        row,calls=h.submit(resume,approve=[True])
        assert not calls and 'Konfliktbeleg' in str(row) and tools()==[first],row['t'][:450]
        put(target['firstEvent'],event)
        row,calls=h.submit(resume,lines(dict(confirm,repair='C2')),lines(dict(confirm,confirm='0'*64)),approve=[True])
        assert len(calls)==2 and job()['patch']['edits']==saved and tools()==[first]
        assert job()['patch']['conflicts379']['delivery380']['detail']=='confirmation'
        row,calls=h.submit(resume,lines(),lines(confirm),review,approve=[True,True])
        assert len(calls)==3 and calls[1][0]['repair'][0]['confirmation']==confirm and calls[1][0]['edits']==saved
        result,=tools()
        expected=large
        for edit in [*saved,dependent]:
            expected=expected.replace(edit['before'],edit['after'])
        assert job()['id']==state['id'] and result['active']==1 and result['versions'][0]==first['versions'][0]
        assert result['versions'][1]['code']==expected
        proof,=job()['patchProof']['strategy']['attempts'][-1]['repairs']
        joined=read(proof['composition']['id'])
        assert joined['parent']==footer and joined['priorHash']==state['patch']['hash']
        assert joined['proposed']['after']=='<footer>Hinweis</footer></body>'
        exercise()
        print('Three preserved edits, intermediate C1, invalid envelope, restart, tampered journal, wrong ref/token, exact composition and original UI OK')
        # Ambiguous matches and edits spanning the output of two blocks cannot be composed.
        a=dict(before='<body>',after='<body><b>Text</b><b>Text</b>')
        b=dict(before='<span>Status</span>',after='<em>Bereit</em>')
        repeated=dict(before='<b>Text</b>',after='<b>Mehr</b>')
        boundary=dict(before='</b><em>',after='</b> <em>')
        row,calls=h.submit('Erweitere Werkzeug-ID '+first['id']+' um Text und Status Bereit.',
                           lines(a,b,repeated,boundary),lines(confirm),approve=[True])
        assert len(calls)==2 and tools()==[result] and job()['patch']['edits']==[a,b],row['t'][:450]
        assert len(calls[1][0]['repair'])==2 and all('proposal' not in x and x['hint'].startswith('Kein sicherer Einzelblock') for x in calls[1][0]['repair'])
        assert len(job()['patch']['conflicts379']['pending'])==2
        print('Ambiguous and cross-block intermediate anchors refused, foreign confirmation ignored OK')
    finally:
        h.browser.close()

def review_recovery(path):
    h.boot(path,src)
    try:
        # Positive simulated model reviews cannot bypass the real local parser.
        broken=fixture.replace('const double=n=>n*2;', 'const double=n=>;')
        row,calls=h.submit(holdout,broken,review,broken,fixture,review,approve=[True])
        assert len(calls)==5 and calls[2][2]!=calls[3][2] and 'Syntaxprüfung' in str(calls[2][0]['errors']),row['t'][:500]
        saved,=h.ev("()=>T.Storage.all('tools')")
        assert saved['versions'][0]['code']==fixture
        exercise()
        print('Local syntax failure, rejected unchanged repair, alternate model, fresh review and real tests OK')
    finally:
        h.browser.close()

def protocol_recovery(path):
    # Simulated provider responses, real host routing, persistent Chromium and IndexedDB.
    h.boot(path,src)
    try:
        def job():
            return h.ev("async()=>(await T.Storage.get('memory','evidence75:legacy')).value")
        def tools():
            return h.ev("()=>T.Storage.all('tools')")
        def lines(*items):
            return '\n'.join([*map(json.dumps,items),'{"done":true}'])
        resume='Bauauftrag fortsetzen'
        large=fixture.replace('</head>','<!--'+'Basis '*2300+'--></head>')
        row,calls=h.submit(holdout,'<html><body>',large,'{"issues":[]}',review,approve=[True])
        first,=tools()
        assert len(calls)==4 and calls[0][2]!=calls[1][2],row['t'][:600]
        assert [x['phase'] for x in job()['recovery380']]==['generation','review']
        status=dict(before='<body>',after='<body><span>Status</span>')
        legend=dict(before='<input type="number"',after='<label>Wert</label><input type="number"')
        foot=dict(before='</body>',after='<footer>Info</footer></body>')
        task='Erweitere Werkzeug-ID '+first['id']+' um Status, Legende und Fußzeile.'
        mixed=dict(legend,done=True,comment='IGNORED_PAYLOAD')
        row,calls=h.submit(task,lines(status,mixed,foot),lines(),approve=[True])
        pending=job()
        p=pending['patch']
        assert len(calls)==2 and calls[0][2]!=calls[1][2] and tools()==[first],row['t'][:500]
        packet=calls[1][0]
        assert packet['correction']['code']=='fields' and packet['correction']['missing']==1 and packet['correction']['detail']=='mixed_marker'
        assert packet['edits']==p['edits']==[status,foot] and 'IGNORED_PAYLOAD' not in str(packet)+str(p)
        assert p['conflicts379']['delivery380']['need']==1
        assert pending['revision378']['attempts'][-2]['code']=='fields'
        h.browser.close()
        h.boot(path,src)
        assert job()==pending
        tampered=json.loads(json.dumps(pending))
        tampered['patch']['conflicts379']['delivery380']['need']=0
        def put(value):
            h.ev("value=>T.Storage.put('memory',{id:'evidence75:legacy',value})",value)
        put(tampered)
        row,calls=h.submit(resume,approve=[True])
        assert not calls and tools()==[first] and 'geändert' in str(row),row['t'][:500]
        put(pending)
        duplicate='{"before":"x","before":"<input","after":"y"}\n{"done":true}'
        row,calls=h.submit(resume,duplicate,lines(legend),review,approve=[True,True])
        assert len(calls)==3 and calls[1][0]['correction']['code']=='duplicate',row['t'][:500]
        assert calls[1][0]['edits']==[status,foot]
        second,=tools()
        expected=large
        for edit in [status,legend,foot]:
            expected=expected.replace(edit['before'],edit['after'])
        assert second['versions'][1]['code']==expected and second['versions'][0]==first['versions'][0]
        exercise()
        print('HTML and review fallback, invalid fields between valid edits, no false done, tamper, restart and duplicate key recovery OK')
        # A failure during repair of a reviewed draft must not let save() clear the patch.
        title=dict(before='</title>',after=' Neu</title>')
        tip=dict(before='</footer>',after='!</footer>')
        extra=dict(before='</label>',after=':</label>')
        issues=json.dumps(dict(allowed=True,issues=['Satzzeichen ergänzen'],warnings=[]))
        row,calls=h.submit('Erweitere Werkzeug-ID '+first['id']+' um Titelzusatz und Satzzeichen.',
                           lines(title),issues,lines(tip,dict(extra,wrong=True)),lines(),approve=[True])
        draft=job()
        assert len(calls)==4 and draft['draftId'] and draft['patch']['edits']==[tip] and tools()==[second],row['t'][:500]
        assert draft['patch']['baseHash']==draft['draftHash']
        h.browser.close()
        h.boot(path,src)
        altered=dict(before='"expected": 14',after='"expected": 15')
        row,rejected=h.submit(resume,lines(altered),approve=[True])
        assert len(rejected)==1 and 'Sollwert des Entwurfs geändert' in str(row) and tools()==[second],row['t'][:500]
        assert job()['patch']['edits']==[tip] and job()['migrationRejection']['baseHash']==draft['draftHash']
        row,calls=h.submit(resume,lines(extra),review,approve=[True,True])
        assert calls[0][0]['rejectedMigration']['report']['failures'] and calls[0][2]!=rejected[0][2]
        assert len(calls)==2 and calls[0][0]['edits']==[tip] and calls[0][0]['binding']['draft']==draft['draftId'],row['t'][:500]
        for edit in [title,tip,extra]:
            expected=expected.replace(edit['before'],edit['after'])
        third,=tools()
        assert third['versions'][2]['code']==expected and third['active']==2
        exercise()
        row,calls=h.submit('Erweitere Werkzeug-ID '+first['id']+' um ein weiteres Detail.',
                           '{"allowed":false,"issues":[]}',approve=[True])
        assert len(calls)==1 and tools()==[third] and 'abgelehnt' in str(row),row['t'][:500]
        print('Review repair preserved draft patch across restart, exact result and no retry on refusal OK')
    finally:
        h.browser.close()

def patch_blocks(path):
    h.boot(path,src)
    try:
        def read():
            tool,=h.ev("()=>T.Storage.all('tools')")
            return tool
        def job():
            return h.ev("async()=>(await T.Storage.get('memory','evidence75:legacy')).value")
        large=fixture.replace('<body>','<body><!--'+'unberührt '*1500+'-->')
        h.submit(holdout,large,review,approve=[True])
        first=read()
        request='Erweitere Werkzeug-ID '+first['id']+' um einen Status und eine Legende.'
        resume='Bauauftrag fortsetzen'
        status=dict(before='<body>',after='<body>\n<output id="badge">Aktiv</output>')
        legend=dict(before='<input type="number"',after='<span id="legend" title="} {">Wert</span>\n<input type="number"')
        # Ordinary provider STOP, even though the last JSON string was cut.
        broken=json.dumps(status)+'\n{"before":"unfinished'
        row,calls=h.submit(request,broken,broken,approve=[True])
        pending=job()
        assert len(calls)==2 and calls[1][0]['edits']==[status] and read()==first and pending['phase']=='incomplete',row['t'][:500]
        assert pending['patch']['edits']==[status] and 'unfinished' not in str(pending)
        assert resume in str(row) and 'Gesicherte Änderungen: 1' in str(row),row['t'][:500]
        h.browser.close()
        h.boot(path,src.replace('MainMenu80.mount();','window.ev378=Evidence75;MainMenu80.mount();'))
        # A stale response must not overwrite edits saved during transmission.
        assert h.ev("""async pending=>{
          const stale={...pending,patch:null};
          try{await ev378.updateBuild(stale,{patch:null},stale);return false}
          catch(e){return e.message.includes('zwischenzeitlich geändert')}
        }""",pending)
        assert job()==pending
        # Invalid JSON may not be skipped to reach a later completion marker.
        for reply,reason in [('{"before":oops}\n{"done":true}','Ungültiges JSON'),
                             ('{"done":true}\n'+json.dumps(legend),'Daten nach Patchabschluss'),
                             ('{"before":"<body>","after":"x","done":true}','Ungültige Felder')]:
            row,calls=h.submit(resume,reply,reply,approve=[True])
            assert len(calls)==2 and calls[0][0]['edits']==[status] and reason in str(row),row['t'][:500]
            assert job()['patch']['edits']==pending['patch']['edits'] and job()['patch']['hash']==pending['patch']['hash'] and read()==first
            assert calls[1][0]['correction']['missing'] and calls[0][2]!=calls[1][2]
        # Ambiguous generated anchor. Only a wider, unique anchor qualifies.
        bad=json.dumps(dict(before='input',after='<span>Wert</span>input'))+'\n{"done":true}'
        formatted='```jsonl\r\n'+json.dumps(dict(repair='C1',edits=[legend]),indent=2)+'\r\n{\n "done": true\n}\r\n```'
        row,calls=h.submit(resume,bad,formatted,review,approve=[True,True])
        assert len(calls)==3 and calls[0][0]['edits']==[status] and job()['id']==pending['id'],row['t'][:500]
        assert calls[1][0]['repair'][0]['code']=='ambiguous'
        second=read()
        assert second['active']==1 and second['versions'][0]==first['versions'][0] and job()['patchProof']['count']==2
        expected=large.replace(status['before'],status['after']).replace(legend['before'],legend['after'])
        assert second['versions'][1]['code']==expected
        exercise()
        print('Truncated JSON at STOP, verified prefix after restart, invalid replies blocked, multiline JSONL and original UI OK')
        # Independent receiver: different source, method, contract, and oracle.
        # The provider is simulated. The host actually runs the receiver iframe.
        donor=job()['patchProof']
        attempts=donor['strategy']['attempts']
        assert attempts[0]['size']>attempts[-1]['size'] and attempts[0]['model']!=attempts[1]['model'],attempts
        receiver_spec=dict(version='1',methods=dict(square=dict(contract['methods']['double'],
            description='Quadrat einer ganzen Zahl',tests=[dict(input=dict(n=3),expected=9)])))
        receiver=(large.replace(json.dumps(contract),json.dumps(receiver_spec)).replace('Farbklang','Quadratbrett')
                  .replace('double','square').replace('n=>n*2','n=>n*n').replace('Verdoppeln','Quadrieren'))
        h.submit('Erstelle ein interaktives Werkzeug namens Quadratbrett. Quadriere per Knopf den Eingabewert.',receiver,review,approve=[True])
        tools=h.ev("()=>T.Storage.all('tools')")
        other,=[t for t in tools if t['id']!=first['id']]
        h.browser.close()
        h.boot(path,src.replace('MainMenu80.mount();','window.transfer=ExperienceTransfer296;MainMenu80.mount();'))
        # Same roster and output budget in both arms. Predetermine a synthetic
        # transport ceiling, not a claim about a real provider's performance.
        comparison=h.ev("""async id=>{
          const plan=await transfer.revisionPlan378('legacy',id,17000);
          const probe=data=>{
            const s=transfer.revisionStrategy378(data,[]);
            const row=s.order([{p:'groq',m:'llama-3.3-70b-versatile'},{p:'groq',m:'llama-3.1-8b-instant'}])[0];
            const size=s.block(row.p,row.m,6500).maxBlockChars;
            return {size,within:size<=1500};
          };
          const without={...plan,evidence:[]};
          const control=probe(without),trial=probe(plan);
          if(transfer.revisionAdvice378(without).anchorLessons.length!==0)throw Error('Control contaminated');
          const [repair]=plan.evidence[0].at(-1).repairs;
          const original=await T.Storage.get('memory',repair.event);
          await T.Storage.put('memory',{id:original.id,value:{...original.value,before:'tampered'}});
          const tampered=await transfer.revisionPlan378('legacy',id,17000);
          await T.Storage.put('memory',original);
          if(tampered.evidence.length)throw Error('Unverified conflict transferred');
          const unrelated=await transfer.revisionPlan378('legacy',id,100);
          const foreign=await transfer.revisionPlan378('other',id,17000);
          return {control,trial,matched:plan.evidence.length,unrelated:unrelated.evidence.length,foreign:foreign.evidence.length};
        }""",other['id'])
        assert comparison['matched']==1 and comparison['foreign']==comparison['unrelated']==0,comparison
        assert comparison['trial']['within'] and not comparison['control']['within'],comparison
        change=json.dumps(dict(before='<body>',after='<body><p>Quadrat</p>'))+'\n{"done":true}'
        row,calls=h.submit('Erweitere Werkzeug-ID '+other['id']+' um die Überschrift Quadrat.',change,review,approve=[True,True])
        advice=calls[0][0]['development']['revisionAdvice']
        assert advice['confirmedRevisions']==1 and advice['anchorLessons']==['Anker um eindeutigen unveränderten Kontext erweitern.'],advice
        assert len(calls)==2 and calls[0][0]['section']['relatedRecoveries']==1 and calls[0][0]['section']['maxBlockChars']<=1500,calls[0][0]['section']
        updated=h.ev("id=>T.Storage.get('tools',id)",other['id'])
        assert updated['active']==1 and updated['versions'][0]==other['versions'][0],row['t'][:450]
        holdouts=h.ev("""async t=>{
          const rows=[];
          await core.revisionBatch(t,'square',[{input:{n:-8}},{input:{n:17}}],null,r=>{rows.push(r.result);return true;});
          return rows;
        }""",updated)
        assert holdouts==[64,289],holdouts
        print('Cross-tool recovery: simulated size ceiling',comparison,'independent square holdouts',holdouts)
    finally:
        h.browser.close()

def patches(path):
    h.boot(path,src)
    try:
        def read():
            tool,=h.ev("()=>T.Storage.all('tools')")
            return tool
        def job():
            return h.ev("async()=>(await T.Storage.get('memory','evidence75:legacy')).value")
        def patch(*pairs):
            return '\n'.join([json.dumps(dict(before=a,after=b)) for a,b in pairs]+['{"done":true}'])
        def display(row):
            return row.get('localDisplay',row['t'])
        large=fixture.replace('<body>','<body><!--'+'unberührt '*1500+'-->')
        h.submit(holdout,large,review,approve=[True])
        first=read()
        key=first['id']
        firstEdit=('<body>','<body><output id="badge">Aktiv</output>')
        line=patch(firstEdit).splitlines()[0]
        cut={'choices':[{'message':{'content':line+'\n{"before":"abc'},'finish_reason':'length'}]}
        row,calls=h.submit('Erweitere das Werkzeug. Werkzeug-ID '+key+'. Zeige Aktiv und eine Farbwahl an.',cut,cut,approve=[True])
        pending=job()
        assert len(calls)==2 and calls[1][0]['edits']==pending['patch']['edits']==[json.loads(line)] and pending['phase']=='incomplete' and read()==first,display(row)
        h.browser.close()
        h.boot(path,src)
        row,calls=h.submit('Nimm eine ressourcenschonende Teiländerung vor. Auftrags-ID: '+pending['id']+' Werkzeug-ID: '+key+' EvidenceID: 9ba04138-e1eb-4277-9be7-f9b4377fd12c',
          patch(('<input type="number"','<input type="color" id="ink"><input type="number"')),review,approve=[True,True])
        second=read()
        assert len(calls)==2 and calls[0][0]['edits']==pending['patch']['edits'] and job()['id']==pending['id'],display(row)
        assert second['active']==1 and second['versions'][0]==first['versions'][0] and job()['patchProof']['count']==2,display(row)
        frame=h.page.frame_locator('.toolWindowBody iframe').last
        expect(frame.locator('#badge')).to_have_text('Aktiv')
        expect(frame.locator('#ink')).to_have_attribute('type','color')
        exercise()
        print('Two typed targets and historical evidence, partial stream, Chromium restart, exact edits and original UI OK')
        invalid=patch(('content="double"', 'content="double,phantom"'))
        row,calls=h.submit('Erweitere Werkzeug-ID '+key+' um einen Statushinweis.',invalid,review,approve=[True,False])
        bad=job()
        assert bad['failure']['declared']==['double','phantom'] and bad['failure']['contract']==['double'] and read()==second,display(row)
        repair='Repariere den gespeicherten Entwurf. Entwurfs-ID: '+bad['draftId']+' Auftragsnachweis: '+bad['id']+' Werkzeug-ID: '+key+' Ausgangsversion: V2. Prüfe mit tatsächlicher Werkzeugausführung.'
        row,calls=h.submit(repair.replace(key,'4a0130f7-14fb-4c65-a84d-fb94464aacb6'))
        assert not calls and 'stimmen nicht' in display(row) and read()==second,display(row)
        row,calls=h.submit(repair,patch(('content="double,phantom"','content="double"'),('<body>','<body><p>Status</p>')),review,approve=[True,True,True])
        assert len(calls)==2 and calls[0][0]['binding']['draft']==bad['draftId'] and calls[0][0]['errors'][0]==bad['failure'],display(row)
        assert read()['active']==2 and job()['draftId']==bad['draftId'] and 'analyze_task' not in str(row),display(row)
        proof=h.ev("async id=>(await T.Storage.get('memory','standard223:proof:'+id)).value",bad['id'])
        assert proof['draftId']==bad['draftId'] and proof['version']==3 and proof['tests']['state']=='Vertrag und Sollwerttests bestanden'
        print('Mismatch preserved, conflicting reference rejected, draft-specific correction + verified activation OK')
        row,calls=h.submit('Erweitere das Werkzeug '+key+' um eine Legende.',invalid,review,patch(('content="double,phantom"','content="double"'),('<body>','<body><p>Legende</p>')),review,approve=[True,True,True])
        assert read()['active']==3 and len(calls)==4 and job()['repairBase'],display(row)
        print('Automatic directed correction after method mismatch OK')
        row,calls=h.submit('Erweitere Werkzeug-ID '+key+' um einen Tipp.',patch(('double','triple')),'{"done":true}',approve=[True])
        assert len(calls)==2 and 'mehrdeutig' in display(row) and read()['active']==3,display(row)
        # Retire an obsolete name, maintaining the actual UI calculation.
        rename=patch(('content="double"', 'content="twice"'),("m.method!=='double'", "m.method!=='twice'"),('"double": {','"twice": {'))
        relevant=json.dumps(dict(allowed=True,issues=[],warnings=[],testCoverage='relevant'))
        row,calls=h.submit('Ändere das Werkzeug '+key+'. Ersetze die Methode double im Vertrag durch twice. Erhalte die Oberfläche.',rename,relevant,approve=[True,True,True,True])
        last=read()
        assert last['active']==4 and last['versions'][4]['standard223']['retired']['methods']==['double'],display(row)
        exercise()
        print('Nonunique anchor refused, explicit contract change with retired checks and intact UI OK')
        # A saved consumer still requires the new interface. Removing it must fail closed.
        h.ev("""id=>T.Storage.put('memory',{id:'consumer:legacy',value:{steps:[{toolId:id,method:'twice'}]}})""",key)
        reverse=patch(('content="twice"', 'content="double"'),("m.method!=='twice'", "m.method!=='double'"),('"twice": {','"double": {'))
        row,calls=h.submit('Ändere das Werkzeug '+key+'. Ersetze die Methode twice im Vertrag durch double. Erhalte die Oberfläche.',reverse,relevant,approve=[True,True])
        assert 'Gespeicherte Abhängigkeit' in display(row) and read()==last,display(row)
        print('Saved method dependency blocked retirement, last version unchanged')
    finally:
        h.browser.close()

def migration(path):
    import hashlib
    page=src.replace('MainMenu80.mount();','window.mig={Chain222,Quality227,Evidence75,Host220,sha256Text};MainMenu80.mount();')
    h.boot(path,page)
    request='Erweitere das Rechenbrett um Verdreifachung. Die Analyse verdoppelt unverändert.'
    original=fixture.replace('double','analyze')
    spec=contract['methods']['double']
    triple=dict(spec,description='Ganze Zahl verdreifachen',tests=[dict(input=dict(n=5),expected=15)])
    both=dict(version='1',methods=dict(analyze=spec,tripleValue=triple))
    base=(original.replace('content="analyze"', 'content="analyze,tripleValue"')
            .replace(json.dumps(contract).replace('double','analyze'),json.dumps(both))
            .replace("m.method!=='analyze'", "m.method!=='analyze'&&m.method!=='tripleValue'")
            .replace('result:analyze(m.input.n)',"result:m.method==='analyze'?analyze(m.input.n):3*m.input.n"))
    def seed(code):
        return h.ev("""async ([original,code,request])=>{
          const {Evidence75:E,Quality227:Q,sha256Text:hash}=mig;
          const t={name:'Rechenbrett',language:'html',active:0,versions:[{code:original,time:Date.now()}],id:crypto.randomUUID()};
          await T.Storage.put('tools',t);
          const target={project:'legacy',id:t.id,name:t.name,time:t.versions[0].time,version:0,sourceHash:await hash(original)};
          const job=await E.start(request,target,[]);
          const draftId=await Q.draft({request,name:t.name,code,category:'Werkzeuge & Apps',target:{id:t.id,version:1},state:'Vertragsprüfung offen',errors:['Vertrag und deklarierte Methoden stimmen nicht überein']});
          return E.updateBuild(job,{draftId,draftHash:await hash(code),phase:'awaiting_verification'});
        }""",[original,code,request])
    def tool(job):
        return h.ev("id=>T.Storage.get('tools',id)",job['target']['id'])
    def verify(job,via):
        saved=tool(job)
        assert saved['active']==1 and saved['versions'][0]['code']==original
        v=saved['versions'][1]
        assert v['draft227']==job['draftId'] and v['request']==request
        proof=h.ev("async id=>(await T.Storage.get('memory','standard223:proof:'+id)).value",job['id'])
        repair=proof['methodNameRepair']
        assert repair['via']==via and repair['baseHash']==job['draftHash'] and repair['resultHash']==hashlib.sha256(v['code'].encode()).hexdigest()
        assert repair['renames']==[{'from':'tripleValue','to':'triple_value'}]
        assert len(proof['tests']['tests'])==3 and all(x['ok'] and x['id'] for x in proof['tests']['tests'])
        assert h.ev("t=>standard.contract(t).methods",saved)==dict(analyze=spec,triple_value=triple)
        results=h.ev("""async t=>{
          const rows=[];
          for(const method of ['analyze','triple_value'])
            await core.revisionBatch(t,method,[{input:{n:19}}],null,r=>{rows.push(r.result);return true;});
          return rows;
        }""",saved)
        assert results==[38,57],results
    try:
        job=seed(base)
        command='Host-Aufruf: host:tools repair_draft '+json.dumps(dict(draftId=job['draftId']))
        before,n=len(h.posts),h.ev("T.rows.length")
        h.queue[:]=[review]
        h.loc('#prompt').fill(command)
        h.loc('#send').click()
        for _ in range(3):
            h.page.get_by_role('button',name='Bestätigen',exact=True).last.click(timeout=14000)
        h.wait(f'T.rows.length>{n}&&!T.busy')
        row,calls=h.ev('T.rows.at(-1)'),h.posts[before:]
        assert len(calls)==1 and calls[0][0]['request']==request,row['t'][:600]
        verify(job,'local')
        print('Direct registered repair_draft -> original job, local name migration, one review, real tests + two holdouts OK')
        # Ambiguous input literal prevents a blind rewrite. A real length stop
        # leaves the first verified patch anchor for the next browser process.
        source=base.replace('const analyze=',"const label='tripleValue';const analyze=")
        job=seed(source)
        q='Repariere den gespeicherten Werkzeugentwurf. Entwurf-ID: '+job['draftId']+'. Keine Änderung fachlicher Sollwerte.'
        assert h.ev('q=>mig.Chain222.plan230(q).kind',q)=='repair'
        assert h.ev('q=>mig.Chain222.plan230(q+" Nur lesend, nicht reparieren.").readOnly',q)
        first=dict(before='content="analyze,tripleValue"',after='content="analyze,triple_value"')
        cut={'choices':[{'message':{'content':json.dumps(first)+'\n{"before":"incomplete'},'finish_reason':'length'}]}
        row,calls=h.submit(q,cut,cut,approve=[True,True])
        assert len(calls)==2 and calls[1][0]['edits']==[first] and tool(job)['active']==0 and calls[0][0]['migration']['contract']['methods']['triple_value']==triple
        h.browser.close()
        h.boot(path,page)
        def finish(*pairs):
            return '\n'.join([json.dumps(dict(before=a,after=b)) for a,b in pairs]+['{"done":true}'])
        renames=[('"tripleValue":','"triple_value":'),("m.method!=='tripleValue'","m.method!=='triple_value'")]
        wrong=finish(*renames,('"expected": 15','"expected": 16'))
        row,calls=h.submit(q,wrong,approve=[True,True])
        assert len(calls)==1 and 'abgewiesen' in str(row) and tool(job)['active']==0,row['t'][:520]
        kept=h.ev("()=>mig.Evidence75.read()")
        assert kept['patch']['edits']==[first] and kept['draftHash']==job['draftHash']
        rejection=kept['migrationRejection']
        rejected=h.ev("async id=>(await T.Storage.get('memory',id)).value",rejection['id'])
        assert rejected['binding']['baseHash']==job['draftHash']
        assert hashlib.sha256(rejected['code'].encode()).hexdigest()==rejection['resultHash']
        assert {'method':'triple_value','field':'tests'} in rejected['report']['contract']['fields']
        inspected=h.ev("async id=>mig.Quality227.inspectDraft({draftId:id})",job['draftId'])
        assert inspected['sourceHash']==job['draftHash'] and inspected['rejectedMigration']['id']==rejection['id']
        row,calls=h.submit(q,finish(*renames),review,approve=[True,True,True])
        assert calls[0][0]['rejectedMigration']['resultHash']==rejection['resultHash']
        assert calls[0][0]['edits']==[first] and calls[0][0]['request']==request and len(calls)==2
        verify(job,'patch')
        print('Length stop -> restart -> changed expected value blocked, partial preserved -> model patch and both real holdouts OK')
        job=seed(base.replace('<title>Farbklang</title>','<title>Prüfstand</title>').replace('Verdoppeln','Verdopplung starten'))
        q='Repariere den gespeicherten Werkzeugentwurf. Entwurf-ID: '+job['draftId']+'. Keine Änderung fachlicher Sollwerte.'
        assert h.ev("""async job=>{
          const wrong={...job,draftHash:'0'.repeat(64)}, t=await T.Storage.get('tools',job.target.id);
          return mig.Quality227.resume(job.draftId,new AbortController().signal,wrong,t)
            .then(()=>false,e=>e.message.includes('Entwurfsintegrität'));
        }""",job)
        row,calls=h.submit(q,review,approve=[True,True,False])
        kept=h.ev("()=>mig.Evidence75.read()")
        assert tool(job)['active']==0 and kept['methodNameRepair']['resultHash']==kept['draftHash'],row['t'][:600]
        row,calls=h.submit(q,review,approve=[True,True,True])
        assert len(calls)==1,row['t'][:600]
        verify(job,'local')
        print('Stale draft hash rejected, approval refused, migrated checkpoint resumed and verified OK')
        valid=base.replace('tripleValue','triple_value')
        for bad in [valid.replace('triple_value','other'),valid.replace("m.method!=='triple_value'","m.method!=='other'"),
                    valid.replace('content="analyze,triple_value"','content="analyze"'),
                    valid.replace('15','17'),valid.replace('"integer"','"number"')]:
            assert h.ev("""([code,orig,active])=>{try{
             const plan=standard.migration376(orig,{active:0,versions:[{code:active}]});
             standard.verifyWires376(code,plan.contract);return false;
            }catch{return true}}""",[bad,base,original])
        print('Arbitrary rename, wrong listener, missing declaration, altered oracle and schemas rejected')
        # A dispatch map contains no statically recognized method comparisons.
        # It is never accepted in strict mode; only real isolated calls can
        # complete this migration with the exact original contract.
        dynamic=base.replace("||m.method!=='analyze'&&m.method!=='tripleValue'","").replace(
            "result:m.method==='analyze'?analyze(m.input.n):3*m.input.n",
            "result:({analyze,tripleValue:n=>3*n})[m.method](m.input.n)")
        normalized=dynamic.replace('tripleValue','triple_value')
        stat=h.ev("""([code,orig,active])=>{
          const plan=standard.migration376(orig,{active:0,versions:[{code:active}]});
          let strict=false;try{standard.verifyWires376(code,plan.contract)}catch(e){strict=!!e.migrationDiagnostics}
          const r=standard.verifyWires376(code,plan.contract,true);
          return {strict,pending:r.runtimeRequired,failures:r.failures};
        }""",[normalized,dynamic,original])
        assert stat==dict(strict=True,pending=True,failures=['listener_unconfirmed']),stat
        job=seed(dynamic)
        q='Repariere den gespeicherten Werkzeugentwurf. Entwurf-ID: '+job['draftId']+'. Keine Änderung fachlicher Sollwerte.'
        renames_dynamic=[('content="analyze,tripleValue"','content="analyze,triple_value"'),
                         ('"tripleValue":','"triple_value":'),
                         ('tripleValue:n=>3*n','triple_value:n=>3*n')]
        wrong_dynamic=renames_dynamic[:-1]+[('tripleValue:n=>3*n','triple_value:n=>4*n')]
        row,calls=h.submit(q,finish(*wrong_dynamic),approve=[True,True,True])
        assert tool(job)['active']==0 and 'Isolierte Prüfung' in str(row),row['t'][:600]
        kept=h.ev("()=>mig.Evidence75.read()")
        rejected=h.ev("async id=>(await T.Storage.get('memory',id)).value",kept['migrationRejection']['id'])
        assert 'runtime' in rejected['report']['failures']
        assert any(not x['ok'] and x['id'] for x in rejected['report']['runtime']['tests'])
        assert kept['draftHash']==job['draftHash']
        row,calls=h.submit(q,finish(*renames_dynamic),review,approve=[True,True,True,True])
        verify(job,'patch')
        proof=h.ev("async id=>(await T.Storage.get('memory','standard223:proof:'+id)).value",job['id'])
        assert proof['methodNameRepair']['listenerVerification']['kind']=='isolated'
        assert proof['methodNameRepair']['listenerVerification']['preflight']['state']=='Vertrag und Sollwerttests bestanden'
        print('Dynamic dispatch: strict static refusal, actual negative isolated test, persisted rejection, corrected migration + holdouts')
    finally:
        h.browser.close()

def inspect_draft(path):
    import hashlib
    page=src.replace('MainMenu80.mount();','window.inspectTest={Quality227,Host220,Chain222,EvidenceJournal327};MainMenu80.mount();')
    h.boot(path,page)
    try:
        # No model replies and no simulated receipts. Create actual records in this browser profile.
        code=fixture.replace('content="double"', 'content="twice"').replace('<body>','<body><!--'+'Daten '*900+'-->')
        data=h.ev("""async ([original,code])=>{
          const {Quality227:q,Host220:host}=inspectTest;
          const tool={id:crypto.randomUUID(),name:'Rechenbrett',language:'html',active:0,versions:[{code:original}]};
          await T.Storage.put('tools',tool);
          const id=await q.draft({name:'Rechenbrett',code,category:'App',request:'Ergänze einen Schalter',target:{id:tool.id,version:1},state:'Vertragsprüfung offen',errors:['Vertrag und deklarierte Methoden stimmen nicht überein']});
          const row=await T.Storage.get('memory','quality227:draft:legacy:'+id);
          const cat=host.catalog([]).find(x=>x.id==='host:tools');
          return {id,row,tool,access:cat.contracts.inspect_draft.effect};
        }""",[fixture,code])
        draft=data['id']
        assert data['access']=='read'
        query='Untersuche ausschließlich lesend den Werkzeugentwurf. Entwurf-ID: '+draft+'. Warum scheitert repairDraftMethodNames375? Keine Sollwertprüfung ausführen.'
        row,requests=h.submit(query)
        answer=row.get('localDisplay',row['t'])
        assert not requests and 'Lesende Diagnose abgeschlossen' in answer and 'EvidenceID' in answer,answer[:1100]
        trace=h.ev("async()=>(await T.Storage.get('memory','chain222:last:legacy')).value")
        assert trace['state']=='Technische Auftragsziele nachgewiesen' and trace['decisions']==0 and len(trace['receipts'])==1,trace['state']
        receipt,=trace['receipts']
        event,=row['cognition']['executions']
        assert event['inspectedDraft']['draftId']==draft and event['evidenceId']==receipt['evidenceId'] and 'inspected' not in event
        assert receipt['method']=='inspect_draft' and receipt['readOnly'] and trace['progress'][0]['done']
        assert trace['progress'][0]['requestId']==receipt['id'] and 'source' not in trace['observations'][0]['result']
        evidence=h.ev("id=>inspectTest.EvidenceJournal327.read('legacy',id)",receipt['evidenceId'])
        result=evidence['data']['result']
        assert result['draftId']==draft and result['sourceHash']==hashlib.sha256(code.encode()).hexdigest()
        assert result['draft']['declaredMethods']==['twice'] and result['draft']['contractMethods']==result['draft']['listenerMethods']==['double']
        assert result['comparison']['missingActive']==['double'] and result['active']['version']==1
        assert 'nicht geraten' in result['repairDraftMethodNames375']['reason'] and not result['repairDraftMethodNames375']['candidate']
        invoke="""async input=>inspectTest.Host220.invoke('host:tools','inspect_draft',input).then(r=>r.result,e=>({error:e.message}))"""
        command='Host-Aufruf: host:tools inspect_draft '+json.dumps(dict(draftId=draft,offset=result['nextOffset'],limit=4000,sourceHash=result['sourceHash']))
        row,calls=h.submit(command)
        assert not calls and 'Lesende Diagnose abgeschlossen' in row.get('localDisplay',row['t']),row['t'][:600]
        second=h.ev(invoke,dict(draftId=draft,offset=result['nextOffset'],limit=4000,sourceHash=result['sourceHash']))
        assert second['nextOffset'] is None and result['source']+second['source']==code
        assert 'geändert' in h.ev(invoke,dict(draftId=draft,sourceHash='f'*64))['error']
        print('Real draft, SHA-256, full paged source, static discrepancy, negative diagnosis, local journal readback OK')
        plan="q=>inspectTest.Chain222.plan230(q)"
        for task,kind in [('Repariere den Werkzeugentwurf mit Entwurf-ID '+draft,'repair'),('Erweitere das Werkzeug '+data['tool']['id'],'development'),('Führe eine tatsächliche Sollwertprüfung für das Werkzeug durch.','validation')]:
            assert h.ev(plan,task)['kind']==kind,(task,h.ev(plan,task))
        assert not h.ev("""trace=>inspectTest.Chain222.progress230({...trace.plan,target:crypto.randomUUID()},trace.observations)[0].done""",trace)
        missing=h.ev(invoke,dict(draftId='d1b8699f-0043-4f2e-8e74-3318a5560aaa'))
        assert 'error' in missing and 'source' not in missing
        assert h.ev("""async data=>JSON.stringify(data.row)===JSON.stringify(await T.Storage.get('memory',data.row.id))&&
          JSON.stringify(data.tool)===JSON.stringify(await T.Storage.get('tools',data.tool.id))""",data)
        # Generate the negative report through two real isolated runs of a faulty fixture.
        h.ev("""async tool=>{
          tool.id=crypto.randomUUID();
          tool.name='Gegenprobe';
          tool.versions[0].code=tool.versions[0].code.replace('n*2','n*3');
          await T.Storage.put('tools',tool);
          window.badRun=inspectTest.Host220.invoke('host:quality','check_tool',{toolId:tool.id,method:'double',
            tests:[{input:{n:11},expect:22},{input:{n:13},expect:26}]},new AbortController().signal);
        }""",data['tool'])
        h.page.get_by_role('button',name='Bestätigen',exact=True).last.click(timeout=12000)
        failed=h.ev('async()=>(await window.badRun).result')
        assert not failed['passed'] and len(failed['checks'])==2 and all(not x['ok'] and x['requestId'] for x in failed['checks']),failed
        row,calls=h.submit('Analysiere ausschließlich lesend den Prüfbericht '+failed['id']+'. Keine erneute Ausführung.')
        answer=row.get('localDisplay',row['t'])
        assert not calls and 'Gespeicherte Prüfung negativ' in answer and 'Lesende Diagnose abgeschlossen' in answer,answer[:500]
        negative=h.ev("async()=>(await T.Storage.get('memory','chain222:last:legacy')).value")
        assert [x['method'] for x in negative['receipts']]==['read'] and negative['progress'][0]['done']
        assert not h.ev("""reports=>inspectTest.Chain222.progress230(inspectTest.Chain222.plan230('Teste das Werkzeug.'),reports)[0].done""",negative['observations'])
        print('Two failed real checks -> separate read-only diagnosis done without replay; functional goal still open')
        corrupt=h.ev("""async row=>{
          row.id='quality227:draft:legacy:'+(row.value.id=crypto.randomUUID());
          row.value.sourceHash='0'.repeat(64);await T.Storage.put('memory',row);return row.value.id;
        }""",data['row'])
        assert 'SHA-256' in h.ev(invoke,dict(draftId=corrupt))['error']
        h.ev("""async()=>{
          const r=await T.Storage.get('memory','projects:v1');
          r.value.projects.push({...structuredClone(r.value.projects[0]),id:'island',tasks:[]});
          r.value.active='island';await T.Storage.put('memory',r);
        }""")
        h.page.reload();h.wait('window.ready')
        assert h.ev(invoke,dict(draftId=draft))==missing and not h.posts
        print('Four intents, target binding, unknown/foreign draft, stale/corrupt hash, active version and draft intact, zero model calls OK')
    finally:
        h.browser.close()

def method_names(path):
    h.boot(path,src)
    try:
        # Keep the active method and every original test. Only a new, invalid
        # wire name must change; the original JS calculation stays untouched.
        both=dict(version='1',methods=dict(double=contract['methods']['double'],
                                          doubleValue=contract['methods']['double']))
        candidate=(fixture.replace('content="double"', 'content="double,doubleValue"')
                   .replace("m.method!=='double'", "m.method!=='double'&&m.method!=='doubleValue'")
                   .replace(json.dumps(contract),json.dumps(both)))
        recover="([code,active,next=null])=>window.standard.repairDraftMethodNames375(code,active,next)"
        before=len(h.posts)
        fixed=h.ev(recover,[candidate,['double']])
        assert fixed and fixed['renames']==[{'from':'doubleValue','to':'double_value'}],fixed
        assert fixed['contract']['methods']=={'double':both['methods']['double'],'double_value':both['methods']['doubleValue']}
        assert 'const double=n=>n*2;' in fixed['code']
        assert h.ev("code=>core.methods({active:0,versions:[{code}]})",fixed['code'])==['double','double_value']
        assert h.ev(recover,[candidate.replace('content="double,doubleValue"','content="double"'),['double']])
        assert h.ev(recover,[candidate,['double','double_value']]) is None
        collision=dict(version='1',methods=dict(both['methods'],double_value=both['methods']['doubleValue']))
        assert h.ev(recover,[candidate.replace(json.dumps(both),json.dumps(collision)),['double']]) is None
        assert h.ev(recover,[candidate.replace('const double=n=>n*2;', "const label='doubleValue';const double=n=>n*2;"),['double']]) is None
        assert h.ev(recover,[candidate.replace("m.method!=='double'&&m.method!=='doubleValue'", "!['double','doubleValue'].includes(m.method)"),['double']]) is None
        assert h.ev(recover,[fixed['code'],['double']]) is None
        # Numeric protocol version and a mistaken next tool revision are
        # distinct from unknown future protocol versions.
        for wrong in (1, 2, '2'):
            invalid=candidate.replace(json.dumps(both),json.dumps(dict(both,version=wrong)))
            combined=h.ev(recover,[invalid,['double'],2])
            assert combined and combined['versionRepair']=={'from':wrong,'to':'1'},combined
            assert combined['contract']==fixed['contract']
            assert combined['renames']==fixed['renames']
        numeric_only=fixed['code'].replace('"version":"1"','"version":1',1)
        version_only=h.ev(recover,[numeric_only,['double']])
        assert version_only and version_only['contract']==fixed['contract'] and version_only['renames']==[]
        unknown=candidate.replace(json.dumps(both),json.dumps(dict(both,version='99')))
        assert h.ev(recover,[unknown,['double'],2]) is None
        ambiguous=candidate.replace(json.dumps(both),json.dumps(dict(both,version='2')))
        assert h.ev(recover,[ambiguous,['double']]) is None
        pascal=candidate.replace('doubleValue','DoubleValue')
        initial=h.ev(recover,[pascal,['double']])
        assert initial and initial['renames']==[{'from':'DoubleValue','to':'double_value'}]

        # Actual isolated host calls on the corrected candidate, including
        # an independent holdout input, not a model's assertion of success.
        results_for_methods="""async fixed=>{
          const t={id:crypto.randomUUID(),name:'Methodennamen-Prüfung',active:0,versions:[{code:fixed.code}]};
          const rows=[];
          for(const method of ['double','double_value']){
            const tests=[...fixed.contract.methods[method].tests,{input:{n:31},expected:62}];
            await core.revisionBatch(t,method,tests,null,(r,test)=>{rows.push({method,actual:r.result,expected:test.expected,id:r.id});return true;});
          }
          return rows;
        }"""
        results=h.ev(results_for_methods,fixed)
        assert len(results)==6 and all(x['id'] and x['actual']==x['expected'] for x in results),results
        # Verify the same contract with an inline global handler, optional
        # chaining, bracket notation and switch cases. Ignore other objects.
        assigned=(candidate.replace("window.addEventListener('message',e=>{","window.onmessage=function(e){")
                  .replace("||m.method!=='double'&&m.method!=='doubleValue')return;",
                           ")return; switch(m?.['method']){case 'double':case 'doubleValue':break;default:return;}")
                  .replace("})\n</script>", "};\n</script>"))
        for owner in ('window','self','globalThis'):
            updated=h.ev(recover,[assigned.replace('window.onmessage',owner+'.onmessage'),['double']])
            assert updated and updated['contract']==fixed['contract'] and updated['renames']==fixed['renames']
            rows=h.ev(results_for_methods,updated)
            assert len(rows)==6 and all(x['id'] and x['actual']==x['expected'] for x in rows),rows
        for unrelated in (assigned.replace('window.onmessage','port.onmessage'),
                          candidate.replace('window.addEventListener','port.addEventListener'),
                          assigned.replace("'fidorla-invoke'", "'other-channel'")):
            assert h.ev(recover,[unrelated,['double']]) is None
        print('Global onmessage switch dispatch and isolated holdouts OK; unrelated receivers and channels refused')
        assert len(h.posts)==before
        print('Local camelCase wire-name recovery, exact test preservation, collision/ambiguity refusals, six isolated calls; zero model calls')
    finally:
        h.browser.close()

def local_repair(path):
    def lines(*items):
        return '\n'.join([*map(json.dumps,items),'{"done":true}'])
    def job():
        return h.ev("async()=>(await T.Storage.get('memory','evidence75:legacy')).value")
    def tools():
        return h.ev("()=>T.Storage.all('tools')")
    h.boot(path,src)
    large=fixture.replace('</head>','<!--'+'Basis '*2300+'--></head>')
    h.submit(holdout,large,review,approve=[True])
    first,=tools()
    a=dict(before='<body>',after='<body><span>Status</span>')
    b=dict(before='<input type="number"',after='<label>Wert</label><input type="number"')
    c=dict(before='</body>',after='<footer>Info</footer></body>')
    d=dict(before='<span>Status</span>',after='<span>Status bereit</span>')
    task='Erweitere Werkzeug-ID '+first['id']+' um Status bereit, Legende und Fußzeile.'
    row,calls=h.submit(task,lines(a,b,c,d),lines(),approve=[True])
    saved=job()
    print('stalled',saved['stage'],len(calls))
    assert saved['patch']['edits']==[a,b,c] and 'C1 Patchanker nur im Zwischenstand vorhanden.' in saved['stage']
    h.browser.close()
    h.boot(path,src)

    assert job()==saved

    row,calls=h.submit('Bauauftragsdiagnose')
    assert 'Abschluss ohne angeforderte Reparatur' in row['t'] and '<span>' not in row['t']
    assert 'Eindeutig in Änderung 1' in row['t'] and not calls and job()==saved
    bad=json.loads(json.dumps(saved))
    bad['patch']['edits'][0]['after']='changed'
    put="j=>T.Storage.put('memory',{id:'evidence75:legacy',value:j})"
    h.ev(put,bad)
    row,calls=h.submit('Fidorla, rein lesende Selbstdiagnose zum Bauauftrag mit C1. Warum scheitert der Patchanker?')
    assert not calls and 'nicht bestätigt' in row['t'] and job()==bad
    h.ev(put,saved)
    row,calls=h.submit('Bauauftrag fortsetzen',approve=[True,False])

    assert not calls and job()['patch']==saved['patch'] and tools()==[first]
    row,calls=h.submit('Bauauftrag fortsetzen',review,approve=[True,True,True])

    assert len(calls)==1
    second,=tools()
    expected=large
    for x in [a,b,c,d]:
        expected=expected.replace(x['before'],x['after'])
    assert second['versions'][0]==first['versions'][0] and second['versions'][1]['code']==expected
    assert job()['id']==saved['id']
    exercise()
    print('Local repair same job and three saved edits, explicit C1 repair, exact candidate and real UI OK. Models simulated.')
    h.browser.close()

def chat_reference(path):
    h.boot(path,src.replace('const EvidenceCycle300=','const EvidenceCycle300=window.cycle='))
    h.ev("""async()=>{
     window.selected=[{id:'C4639',role:'user',text:'Bauauftrag fortsetzen'},{id:'C4640',role:'assistant',text:'C1 Patchanker nur im Zwischenstand vorhanden.  Gesicherte Änderungen: 3. Nichts ausgeführt.'}];
     const turns=Array(4638).fill(null).concat(selected.map(x=>({role:x.role,t:x.text,project:'legacy'})));
     await T.Storage.put('memory',{id:'chat',value:{turns}});
    }""")
    for state in ['selected','stale','foreign','missing']:
        term=''
        if state=='stale':h.ev("()=>window.selected[0].text='stale'")
        if state=='foreign':
         h.ev("""async()=>{window.selected[0].text='Bauauftrag fortsetzen';let row=await T.Storage.get('memory','chat');row.value.turns[4638].project='other';await T.Storage.put('memory',row)}""")
        if state=='missing':h.ev("()=>window.selected=[]")
        h.queue[:]=[json.dumps(dict(actions=[dict(kind='chat',term='C4639')],reason='Lese die lokale Referenz für die Diagnose.')),json.dumps(dict(actions=[],reason='Keine weiteren Abfragen geplant.'))]
        result=h.ev("""async term=>{const q='Warum scheitert der Bauauftrag mit C1? Nur lesen.'+term;return (await cycle.run(q,'legacy',new AbortController().signal,{currentUserMessage:q,selectedConversation:window.selected})).evidence}""",term)
        print('Chat reference',state,result['observations'][0]['status'])
        x=result['observations'][0]
        if state!='selected':assert x['code']=='LOCAL_REFERENCE_INVALID'
        else:assert x['status']=='returned' and x['data']['records'][0]['text']=='Bauauftrag fortsetzen'
    h.browser.close()

def adaptive_read(path):
    page=src.replace('MainMenu80.mount();','window.M={SongRecall279,TextMeasure309,Host220,Chain222,ExperienceTransfer296,Router,AdaptiveMethod311,Context211,songRevision267};MainMenu80.mount();')
    h.boot(path,page)
    try:
        parts=['Blue Lantern','Pop, 120 BPM, wind and strings','[Verse]\nAaAa aba ABABA aa aa 🎼\n[Chorus]\nBring the light to me\n[Chorus]\nI go home tonight']
        work=dict(workId='w1',selected='v1',versions=[dict(id='v1',parts=parts,time=1)])
        h.ev("value=>T.Storage.put('memory',{id:'core210:work:legacy',value})",work)
        h.ev("""()=>T.Storage.put('memory',{id:'core210:work-archive:other:xx',value:{versions:[{id:'xx',parts:['Foreign','Rock 100 BPM','[Verse]\\nOther project\\nNever share it']}]}})""")
        before=len(h.posts)
        request='Gib mir bitte den gespeicherten Song „Blue Lantern“ im Original und zähle exakt, wie oft „[Chorus]“ vorkommt. Nicht neu generieren.'
        assert not h.ev("q=>M.songRevision267(q)",request)
        row,calls=h.submit(request)
        assert not calls and '2 Treffer' in row['t'] and 'Gegenprobe: 2' in row['t'] and all(x in row['t'] for x in parts),row['t']
        h.browser.close()
        h.boot(path,page)
        row,calls=h.submit('Und wie oft kommt „ABA“ darin vor, auch überlappend?')
        assert '2 Treffer' in row['t'] and 'überlappend' in row['t'] and not calls,row['t']
        assert not h.ev("()=>M.SongRecall279.local383('Jetzt erkläre mir das Wort „Regen“.',T.rows.at(-1))")
        assert not h.ev("()=>M.SongRecall279.local383('Gib mir eine neue Fassung vom Song „Blue Lantern“.')")
        for q,n in [('Und „ABA“?',1),('Zähle „:“ im Text: a:b:c',2),('Zähle „.*“ im Text: a.*b.*c',2),('Zähle „🚀“ im Protokoll: 🚀abc🚀🚀',3),
                    ('Wie oft kommt „[Chorus]“ im Song „Blue Lantern“ vor?',2)]:
            row,calls=h.submit(q)
            assert not calls and str(n)+' Treffer' in row['t'],row['t']
        row,calls=h.submit('Gib mir den gespeicherten Song „Blue Lantern“. Ändere nichts und erstelle keinen neuen Song.')
        assert parts[2] in row['t'] and not calls
        row,calls=h.submit('Zeige mir den gespeicherten Song „Foreign“ und zähle „abc“.')
        assert not calls and 'Keine eindeutig' in row['t'] and 'Never share' not in row['t'],row['t']
        assert not h.ev("()=>T.Storage.all('tools')") and len(h.posts)==before
        assert h.ev("async()=>(await T.Storage.get('memory','core210:work:legacy')).value")==work
        for q,prod in [('Erstelle keinen neuen Song, lies nur den gespeicherten Song.',False),
                       ('Bitte den Song nicht neu generieren.',False),('Erstelle einen Song.',True),
                       ('Kein neues Bild generieren, sondern ein Video produzieren.',True)]:
            assert ('produce' in h.ev("t=>M.Chain222.plan230(t).goals",q))==prod
        assert h.ev("()=>M.SongRecall279.local383('Ändere den Refrain im Song „Blue Lantern“ und gib ihn wieder aus.')")==None
        print('Natural original retrieval, exact literal search, overlap, restart, negations, project boundary and no production or provider OK')
        plan=dict(intent='NEED_TOOL',method='occurrences',source='Zählt exakte Zeichenfolgen',reason='Lokale Suche',input=dict(text='LALALA',needle='LA'))
        choose="async ([q,plan])=>(await M.AdaptiveMethod311.review(q,plan,new AbortController().signal,true)).plan"
        models=[]
        for task in ['Zähle die Vorkommen einer Zeichenfolge in Wartungsprotokollen.','Wie oft kommt ein Kürzel in einem Artikel vor?']:
            h.queue[:]=[json.dumps(plan)]
            answer=h.ev(choose,[task,plan])
            packet,_,model=h.posts[-1]
            models.append(model)
            h.ev("m=>window.switchModel=m",model)
            assert answer['intent']=='INVOKE_TOOL' and answer['toolId']=='host:text'
            assert packet['methodEvidence383']['literal']['domains']==['song','text'] and 'Blue Lantern' not in str(packet)
            assert h.ev("async a=>(await M.Host220.invoke(a.toolId,a.method,a.input)).result.count",answer)==3
        assert models[0]!=models[1],models
        print('Re-read measured strategy across intercepted model routes, no live model learning claimed',models)
        h.ev("""async()=>{const r=await T.Storage.get('memory','experience-index383:legacy');r.value.rows[0].method='changed';await T.Storage.put('memory',r)}""")
        assert h.ev("async()=>M.ExperienceTransfer296.advice383('legacy','zähle','occurrences').then(()=>false,()=>true)")
    finally:
        h.browser.close()

def independent_checks(path):
    h.boot(path,src)
    try:
        before=len(h.posts)
        for code,ok in [(fixture,True),(fixture.replace('n=>n*2','n=>n===7?14:n===-2?-4:0'),False)]:
            h.ev("""code=>{window.q=null;standard.qualify({id:'trial',active:0,versions:[{code}]}).then(v=>window.q=v)}""",code)
            h.page.locator('dialog[open]').get_by_role('button',name='Bestätigen',exact=True).click()
            h.wait('window.q')
            q=h.ev('window.q')
            assert len(q['tests'])==2 and all(x['ok'] for x in q['tests'])
            assert len(q['independent383'])==2 and all(x['id'] and x['ok']==ok for x in q['independent383']),q
            assert (q['state']=='Vertrag und Sollwerttests bestanden')==ok
        dummy=fixture.replace('n=>n*2',"""n=>n==='inspect alpha'?'ok alpha':n==='inspect beta'?'ok beta':'ok'""")
        declaration=json.loads(json.dumps(contract))
        m=declaration['methods']['double']
        m['input']['properties']['n']['type']='string'
        m['output']['type']='string'
        m['description']='Aufgaben auf Fehler untersuchen'
        m['tests']=[dict(input={'n':'inspect '+s},expected='ok '+s) for s in ['alpha','beta']]
        dummy=dummy.replace(json.dumps(contract),json.dumps(declaration))
        assert h.ev('code=>standard.fixtureRisk383({active:0,versions:[{code}]})',dummy)==['double']
        assert len(h.posts)==before
        print('Independent unseen numeric probes rejected canned answers with passing declared tests. Literal task lookup detected.')
    finally:
        h.browser.close()

def retained_anchor390(path,paused=False):
    def lines(*items):
        return '\n'.join([*map(json.dumps,items),'{"done":true}'])
    def job():
        return h.ev("async()=>(await T.Storage.get('memory','evidence75:legacy')).value")
    h.boot(path,src)
    try:
        base=fixture.replace('</head>','<!--'+'Basis '*2300+'--></head>')
        h.submit(holdout,base,review,approve=[True])
        first,=h.ev("()=>T.Storage.all('tools')")
        blocks=[dict(before=k,after=v) for k,v in [
            ('</head>\n<body>','</head>\n<body><header>Probe</header>'),('</body>','<footer>Stand</footer></body>'),
            ('<input type="number"','<label>Zahl</label><input type="number"'),('<output ','<br><output ')]]
        noop=dict(before='<body>',after='<body>')
        change=dict(before='<body>',after='<body class="probe">')
        proposal=lines(dict(repair='C1',edits=[change]))
        row,calls=h.submit('Erweitere Werkzeug-ID '+first['id']+' um Beschriftungen, Kopf, Fuß und Klasse probe.',lines(*blocks,noop),proposal,approve=[True])
        saved=job()['patch']
        assert saved['edits']==blocks and saved['conflicts379']['pending'][0]['last']=='overlap',str(row)[:570]+str(saved['conflicts379']['pending'][0])[:320]
        row,calls=h.submit('Bauauftragsdiagnose')
        assert not calls and 'Änderung 4 · Basis' in row['t'] and '<header>' not in row['t'] and job()['patch']==saved
        if paused:
            for tries in [2,1]:
                row,calls=h.submit('Bauauftrag fortsetzen',*[lines()]*tries,approve=[True,False,True])
                assert len(calls)==tries and job()['patch']['edits']==blocks
            assert job()['patch']['conflicts379']['pending'][0]['failures384']==4
            assert calls[0][0]['repair'][0]['mode']=='disjoint' and calls[0][0]['repair'][0]['freeAnchors']==[]
            h.browser.close()
            h.boot(path,src)
            row,calls=h.submit('Weiter!',proposal,review,approve=[True,False,True,True,True])
            assert calls[0][0]['repair'][0]['mode']=='replacement'
            print('393: four failures, restart, explicit recovery with changed strategy and preserved edits OK',flush=True)
        else:
            row,calls=h.submit('Bauauftrag fortsetzen',proposal,review,approve=[True,False,True,True,True])
        assert calls[0][0]['repair'][0]['ownerIndex']==0 and len(calls[0][0]['repair'][0]['occupied'])==4
        expected=base
        for b in [*blocks,change]:
            expected=expected.replace(b['before'],b['after'])
        tool,=h.ev("()=>T.Storage.all('tools')")
        assert tool['active']==1 and tool['versions'][0]==first['versions'][0] and tool['versions'][1]['code']==expected,str(row)[:480]
        print('Four isolated edits, retained base anchor, overlap, consent and verified single-owner alternative OK',flush=True)
    finally:
        h.browser.close()

def paused393(path):
    retained_anchor390(path,True)

def persistent_conflict(path):
    # Simulated provider. Real Router, IndexedDB, SHA-256, approvals and iframe.
    app=src.replace('MainMenu80.mount();','window.transfer=ExperienceTransfer296;MainMenu80.mount();')
    def lines(*items):
        return '\n'.join([*map(json.dumps,items),'{"done":true}'])
    def job():
        return h.ev("async()=>(await T.Storage.get('memory','evidence75:legacy')).value")
    def tools():
        return h.ev("()=>T.Storage.all('tools')")
    def read(key):
        return h.ev("async key=>(await T.Storage.get('memory',key)).value",key)
    def put(key,value):
        h.ev("([id,value])=>T.Storage.put('memory',{id,value})",[key,value])
    large=fixture.replace('</head>','<!--'+'Basis '*2300+'--></head>')
    a=dict(before='<body>',after='<body><span>Status</span>')
    b=dict(before='<input type="number"',after='<label>Wert</label><input type="number"')
    c=dict(before='</body>',after='<footer>Info</footer></body>')
    d=dict(before='<span>Status</span>',after='<span>Status</span>')
    e=dict(before=d['before'],after='<span>Neu</span>')
    resume='Bauauftrag fortsetzen'
    h.boot(path,app)
    try:
        h.submit(holdout,large,review,approve=[True])
        first,=tools()
        task='Erweitere Werkzeug-ID '+first['id']+' um Status, Legende und Fußzeile.'
        h.submit(task,lines(a,b,c,d),lines(dict(repair='C1',edits=[e])),approve=[True])
        # Emulate only the legacy serialization. The actual first event and
        # rejected repair must come from the normal patch stream.
        h.ev("""async()=>{
          const row=await T.Storage.get('memory','evidence75:legacy'),j=row.value,p=j.patch,s=p.conflicts379;
          delete s.pending[0].lastHash382;
          delete s.pending[0].failures384;
          const data=new TextEncoder().encode(JSON.stringify([j.project,j.request,p.hash,p.rollbackCount,s]));
          p.contextHash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),x=>x.toString(16).padStart(2,'0')).join('');
          await T.Storage.put('memory',row);
        }""")
        row,calls=h.submit(resume,lines(e),lines(e),approve=[True,False,True])
        saved=job()
        assert 'Reparaturreferenz fehlt' in row['t'] and 'C1 Patchanker nur im Zwischenstand' in row['t']
        assert len(calls)==2 and saved['patch']['edits']==[a,b,c]
        t,=saved['patch']['conflicts379']['pending']
        assert t['last']=='intermediate' and t['code']=='noop'
        h.browser.close()
        h.boot(path,app)
        row,calls=h.submit('Bauauftragsdiagnose')
        assert 'Altprotokoll ohne Einzelhash' in row['t'] and 'bytegleich' in row['t'] and not calls and job()==saved
        event=read(t['firstEvent'])
        put(t['firstEvent'],dict(event,after='changed'))
        row,calls=h.submit(resume,approve=[True])
        assert 'Konfliktbeleg' in row['t'] and not calls and job()['patch']==saved['patch']
        put(t['firstEvent'],event)
        row,calls=h.submit(resume,approve=[True,False,False])
        assert not calls and job()['patch']==saved['patch'] and tools()==[first]
        row,calls=h.submit(resume,review,approve=[True,True,True])
        assert len(calls)==1 and job()['id']==saved['id']
        second,=tools()
        expected=large
        for edit in [a,b,c]:
            expected=expected.replace(edit['before'],edit['after'])
        assert second['versions'][0]==first['versions'][0] and second['versions'][1]['code']==expected
        proof=job()['patchProof']['strategy']['attempts'][-1]
        assert proof['tokens']==0 and proof['model']=='local:confirmed'
        receipt=proof['repairs'][0]['identity']['id']
        same=read(receipt)
        assert same['priorHash']==same['resultHash']==saved['patch']['hash'] and same['eventHash']==t['eventHash']
        exercise()
        print('Persistent noop C1, legacy intermediate repair, missing reference, restart, tamper, decline, exact three-edit identity and UI OK')
        spec=dict(version='1',methods=dict(square=dict(contract['methods']['double'],
            description='Quadrat einer ganzen Zahl',tests=[dict(input=dict(n=3),expected=9)])))
        receiver=(large.replace(json.dumps(contract),json.dumps(spec)).replace('Farbklang','Quadratbrett')
                  .replace('double','square').replace('n=>n*2','n=>n*n').replace('Verdoppeln','Quadrieren'))
        h.submit('Erstelle ein interaktives Werkzeug namens Quadratbrett. Quadriere per Knopf den Eingabewert.',receiver,review,approve=[True])
        other,=[x for x in tools() if x['id']!=first['id']]
        lookup="async id=>transfer.revisionAdvice378(await transfer.revisionPlan378('legacy',id,17000))"
        put(receipt,dict(same,offset=0))
        assert not h.ev(lookup,other['id'])['anchorLessons']
        put(receipt,same)
        assert not h.ev(lookup,first['id'])['anchorLessons']
        inverse=dict(before=a['after'],after=a['before'])
        change=dict(before=a['after'],after='<body><span>Status bereit</span>')
        task='Erweitere Werkzeug-ID '+other['id']+' um Status bereit, Legende und Fußzeile.'
        row,calls=h.submit(task,lines(a,b,c,inverse),lines(change),approve=[True])
        advice=calls[0][0]['development']['revisionAdvice']
        assert advice['confirmedRevisions']==1 and 'Unveränderte Paare' in advice['anchorLessons'][0],advice
        assert 'rückgängig' in calls[1][0]['repair'][0]['reason'] and job()['patch']['edits']==[a,b,c]
        repair=lines(dict(repair='C1',edits=[change]))
        row,calls=h.submit(resume,repair,approve=[True,False])
        assert len(calls)==1 and calls[0][0]['repair'][0]['mode']=='replacement'
        assert job()['patch']['edits']==[a,b,c] and other in tools()
        row,calls=h.submit(resume,repair,review,approve=[True,True,True])
        updated=h.ev("id=>T.Storage.get('tools',id)",other['id'])
        expected=receiver
        for edit in [a,b,c,change]:
            expected=expected.replace(edit['before'],edit['after'])
        assert updated['versions'][0]==other['versions'][0] and updated['versions'][1]['code']==expected
        proof=job()['patchProof']['strategy']['attempts'][-1]['repairs'][0]
        assert read(proof['composition']['id'])['alternative384']
        values=h.ev("""async t=>{
          const rows=[];
          await core.revisionBatch(t,'square',[{input:{n:-8}},{input:{n:17}}],null,r=>{rows.push(r.result);return true;});
          return rows;
        }""",updated)
        assert values==[64,289],values
        print('Independent square tool: verified transfer vs corrupted receipt, reversal blocked, alternative declined then approved, holdouts OK')
        repeated=dict(before='<body>',after='<body><b>Text</b><b>Text</b>')
        noop=dict(before='<b>Text</b>',after='<b>Text</b>')
        row,calls=h.submit('Erweitere Werkzeug-ID '+first['id']+' um zwei Beschriftungen.',lines(repeated,noop),lines(noop),approve=[True])
        row,calls=h.submit(resume,lines(noop),lines(noop),approve=[True])
        row,calls=h.submit(resume,lines(noop),approve=[True])
        assert len(calls)==1 and calls[0][0]['repair'][0]['mode']=='disjoint' and 'pausiert' in row['t']
        blocked=job()['patch']
        assert blocked['edits']==[repeated] and blocked['conflicts379']['pending'][0]['failures384']==4
        h.browser.close()
        h.boot(path,app)
        row,calls=h.submit(resume,approve=[True,False])
        assert not calls and 'pausiert' in row['t'] and job()['patch']==blocked and second in tools()
        print('Ambiguous identity refused, four unsuccessful repairs bounded across restart, no automatic retry OK')
    finally:
        h.browser.close()

def planning_recovery(path):
    h.boot(path,src.replace('const Learning306=','window.ow=OpenWork305;window.router385=Router;const Learning306='))
    try:
        # Intercepted provider responses, real transport policy and validators.
        start=len(h.posts)
        h.queue[:]=['{"intent":"UNSUPPORTED_ACTION"}','{"intent":"CHAT","answer":"Welches Ziel?"}']
        reply=h.ev("""async()=>router385.ask('Nur CHAT zulässig.',JSON.stringify({task:'Ziel klären'}),600,
          {json:true,maxPosts:2,contractRecovery208:true,retryValidationAcrossModels:true,
           validate:v=>v.intent==='CHAT',validationReason:()=> 'PLAN_UNKNOWN_INTENT'})""")
        assert 'Welches Ziel' in reply and len(h.posts)-start==2 and h.posts[-2][2]!=h.posts[-1][2]
        q='Analysiere rein lesend die vorhandenen Werkzeuge.\nPrüfe die Liste ohne Ausführung.'
        start=len(h.posts)
        h.queue[:]=[413,503,json.dumps(dict(criteria=['nur eine'],strategy='unvollständig')),
                    json.dumps(dict(criteria=dict(S2='Liste prüfen',S1='Werkzeuge lesen'),strategy='Bestand lesen'))]
        res=h.ev("""async q=>{
         const ask=async (prompt,packet,budget,opts)=>{
           if(opts.planTransport142)return router385.ask(prompt,packet,budget,opts);
           const data=JSON.parse(packet);
           if(!data.observations.length)return JSON.stringify({action:'call',toolId:'host:tools',method:'list',input:{},reason:'Register lesen'});
           return JSON.stringify({action:'finish',answer:'Register gelesen',lesson:null,requirements:data.plan.requirements.map(x=>({id:x.id,status:'supported',evidence:[data.observations[0].evidenceId],note:'Bestand'}))});
         };
         const answer=await ow.run(q,'legacy',new AbortController().signal,{ask,ready:()=>true});
         const r=(await T.Storage.all('memory')).find(r=>r.id.startsWith('open-work305:legacy:')).value;
         return {plan:r.plan,state:r.state,answer:answer.slice(0,320)};
        }""",q)
        calls=h.posts[start:]
        assert len(calls)==4 and res['plan'],(res,len(calls))
        assert len(json.dumps(calls[1][0]))<len(json.dumps(calls[0][0])) and calls[1][2]!=calls[2][2]
        assert all(c[0]['currentUserMessage']==q and c[0]['originalSections']==calls[0][0]['originalSections'] for c in calls)
        assert [x['criterion'] for x in res['plan']['requirements']]==['Werkzeuge lesen','Liste prüfen']
        assert [x['quote'] for x in res['plan']['requirements']]==q.splitlines()
        print('Router unknown intent, HTTP 413 reduction, 503 model switch, positional recovery by exact section ID OK (intercepted models)')
    finally:
        h.browser.close()

def method_continuation(path):
    import hashlib, secrets
    n=11+secrets.randbelow(27)
    # Simulate decisions only. Real approval buttons, tools, contracts,
    # receipts, hashes, local storage and result binding in Chromium.
    app=src.replace('const Learning306=','window.ow=OpenWork305;window.transfer385=ExperienceTransfer296;const Learning306=')
    app=app.replace('OpenWork305.run(t,p,ctl.signal)','OpenWork305.run(t,p,ctl.signal,{ask:window.decide385,ready:()=>true,model:()=>"simulated"})')
    h.boot(path,app)
    try:
        h.submit(holdout,fixture,review,approve=[True])
        first,=h.ev("()=>T.Storage.all('tools')")
        def new_tool(name,key,desc,implementation,output,a,b):
            spec=dict(version='1',methods={key:dict(contract['methods']['double'],description=desc,output=dict(type=output),
                tests=[dict(input=dict(n=3),expected=a),dict(input=dict(n=7),expected=b)])})
            page=(fixture.replace(json.dumps(contract),json.dumps(spec)).replace('Farbklang',name)
                  .replace('double',key).replace('n=>n*2',implementation).replace('Verdoppeln',desc))
            h.submit('Erstelle ein interaktives Werkzeug namens '+name+'. '+desc+' per Knopf.',page,review,approve=[True])
            return h.ev("name=>T.Storage.all('tools').then(rows=>rows.find(x=>x.name===name)||rows.find(x=>x.versions[0].code.includes('<title>'+name+'</title>')))",name)
        other=new_tool('Quadratbrett','square','Quadrat bilden','n=>n*n','integer',9,49)
        negative=new_tool('Grenzwert','bounded','Verdoppeln bis zehn','n=>n>10?"unsupported":String(2*n)','string','6','14')
        q=f'Kombiniere vorhandene lokale Methoden. Verdopple den Eingabewert {n}.\nBerechne danach das Quadrat des Ergebnisses.'
        assert h.ev('q=>ow.intent(q)',q)
        assert h.ev("()=>ow.policy('Verwende keine lokalen Werkzeuge. Nur beschreiben.').noExec")
        row,calls=h.submit(q+' Nur lokal, ohne Modellübertragung.')
        assert not calls and 'Direktaufruf' in h.loc('#messages').inner_text(),h.loc('#messages').inner_text()[-620:]
        row,calls=h.submit(q,approve=[False])
        assert not calls and 'Keine Übertragung' in h.loc('#messages').inner_text(),h.loc('#messages').inner_text()[-620:]
        h.ev("""ids=>{
          window.packets=[];
          window.decide385=async (prompt,raw,budget,opts)=>{
           const d=JSON.parse(raw),i=packets.length;packets.push(d);
           const call=(toolId,method,input)=>({action:'call',toolId,method,input,reason:'Konkrete Methode nutzen'});
           const read=toolId=>call('host:tools','inspect_source',{toolId});
           const [bad,a,b,inputValue]=ids;
           const hits=(d.observations||[]).filter(o=>o.toolUse293&&o.status==='returned');
           let action;
           if(!i)action={criteria:d.originalSections.map(s=>'Ergebnis belegen'),strategy:'Ermitteln und weiterverarbeiten'};
           else if(i===1)action=read(bad);
           else if(i===2)action=call(bad,'bounded',{n:inputValue});
           else if(i===3)action=read(a);
           else if(i===4)action=call(a,'double',{n:inputValue});
           else if(i===5)action=read(b);
           else if(i===6)action=call(b,'square',{n:{fromEvidence:'invented'}});
           else if(i===7)action=call(b,'square',{n:{fromEvidence:hits[0].evidenceId}});
           else action={action:'finish',answer:JSON.stringify(hits.map(x=>x.data)),lesson:null,
            requirements:d.plan.requirements.map(x=>({id:x.id,status:'supported',evidence:hits.map(o=>o.evidenceId),note:'Lokal gemessen'}))};
           if(!opts.validate(action))throw Error(opts.validationReason()+' step '+i);
           return JSON.stringify(action);
          };
        }""",[negative['id'],first['id'],other['id'],n])
        row,calls=h.submit(q,approve=[True]*6)
        rec=h.ev("async()=>(await T.Storage.all('memory')).filter(r=>r.id.startsWith('open-work305:legacy:')).map(r=>r.value).sort((a,b)=>b.time-a.time)[0]")
        uses=[o for o in rec['observations'] if o.get('toolUse293')]
        assert not calls and len(uses)==3 and uses[0]['negative385'] and 'data' not in uses[0],str(uses)[:420]
        assert [o['data'] for o in uses[1:]]==[2*n,(2*n)**2] and uses[-1]['input']==dict(n=2*n)
        assert uses[-1]['inputs385'][0]['evidenceId']==uses[1]['evidenceId']
        assert any('Quellwert fehlt' in (o.get('reason') or '') for o in rec['observations'])
        assert uses[-1]['inputs385'][0]['hash']==uses[1]['resultHash']==hashlib.sha256(str(2*n).encode()).hexdigest()
        assert uses[-1]['toolInputHash']==hashlib.sha256(json.dumps({'n':2*n},separators=(',',':')).encode()).hexdigest()
        assert rec['result']['gates']['confirmedLocalUse'] and rec['state']=='model-supported-with-host-evidence',str(rec['result'])[:440]
        assert not rec['result']['domainCompletionVerified']
        assert h.ev("()=>packets[0].methodHints.some(h=>h.method==='double'&&h.fields.includes('n'))")
        print(f'Negative method kept local, real registered alternative {n} -> {2*n} -> {(2*n)**2}, forged reference blocked, six approvals and local refusal OK')
        h.browser.close()
        h.boot(path,app)
        advice=h.ev("()=>transfer385.advice383('legacy','Neuer Rechenauftrag','square')")
        assert advice['demand']['activeTool']==other['id'] and advice['demand']['verifiedExecutions']==1,advice
        assert not h.ev("async()=>!!(await transfer385.advice383('legacy','anderer Auftrag','bounded'))?.demand")
        print('Reread positive receipt for new request after restart. No technical recommendation for negative result, no rule activated.')
    finally:
        h.browser.close()

def bound_data(path):
    import hashlib
    page=src.replace('const Learning306=','window.B={Capability212,CognitiveEngine,Verification312,AdaptiveMethod311,Chain222,Source234,ActionFirst238};const Learning306=')
    h.boot(path,page)
    try:
        for text in ['Wo siehst du dein größtes Entwicklungspotenzial und wie würdest du deine Fähigkeiten verbessern?',
                     'Wie würdest du dich ohne Bestandsbericht weiterentwickeln?']:
            assert not h.ev('q=>B.Capability212.optimizationQuestion(q)',text)
        assert h.ev("()=>B.Capability212.optimizationQuestion('Welche Verbesserungen empfiehlst du aus dem lokalen Bestand?')")
        assert h.ev("()=>B.CognitiveEngine.purpose('Was hast du aus unseren Ideen gelernt und wie willst du dich entwickeln?')")!='Reflexion'
        assert not h.ev("()=>B.Verification312.intent('Wie würdest du eine tatsächliche Werkzeugausführung prüfen?')")
        for restriction in ['Kein Neubau.', 'Ohne ein neues Werkzeug zu bauen.', 'Keine Änderungen.', 'Nur vorhandene Werkzeuge einsetzen.']:
            q='Entwickle ein interaktives Werkzeug für Messungen. '+restriction
            assert h.ev("""q=>!core.interactiveBuild(q,[],'legacy')&&!B.AdaptiveMethod311.canBuild(q)&&
               !B.Source234.command(q)&&B.Chain222.plan230(q).noNew""",q),q
        parts=['Feldprobe','Soft rock, 91 bpm, piano and strings','[Verse 1]\nKa Ke KA KE\n[Chorus]\neEaAa\n[Verse 2]\nKlee am Kai\nWind im Wald und der See spiegelt den Mondschein\nAm Ufer steigen Nebel auf']
        work=dict(workId='w-385',selected='v1',versions=[dict(id='v1',parts=parts,time=1)])
        h.ev("value=>T.Storage.put('memory',{id:'core210:work:legacy',value})",work)
        request='Lies den gespeicherten Song „Feldprobe“ und zähle nur im gesungenen Text die Kleinbuchstaben a und e sowie die Großbuchstaben A und E, Wörter und Strophen.'
        row,calls=h.submit(request)
        text='\n'.join(l for l in parts[2].splitlines() if not l.startswith('['))
        assert not calls and parts[2] in row['t'] and hashlib.sha256(text.encode()).hexdigest() in row['t'],row['t'][:600]
        for c in 'aeAE':
            assert f'"{c}" · **{text.count(c)} Treffer' in row['t'],row['t'][:520]
        assert f'**Wörter:** {len(text.split())}' in row['t'] and 'Verse/Strophe): 2' in row['t']
        row,calls=h.submit('Und wie oft „e“ und „[Verse“ darin?')
        assert not calls and f'"e" · **{text.count("e")} Treffer' in row['t'] and '"[Verse" · **0 Treffer' in row['t'],row['t'][:340]
        row,calls=h.submit('Zähle ‚|‘ und „ß“ im Protokoll: groß|Straße||')
        assert not calls and '3 Treffer' in row['t'] and '2 Treffer' in row['t']
        more=' Analysiere anschließend die Wortwahl.'
        row,calls=h.submit(request+more+' Nur lokal.')
        assert not calls and 'offen' in row['t']
        row,calls=h.submit(request+more,approve=[False])
        assert not calls and 'offen' in row['t']
        row,calls=h.submit(request+more,'Synthetische Auswertung',approve=[True])
        assert len(calls)==1 and calls[0][0]['source']['text']==text and parts[2] not in json.dumps(calls[0][0],ensure_ascii=False)
        assert 'Synthetische Auswertung' in row['t']
        assert h.ev("async()=>(await T.Storage.get('memory','core210:work:legacy')).value")==work
        print('Vetoes, inventory and reflection scope, exact multiple counts and explicit handoff of prepared text OK (model intercepted)')
    finally:
        h.browser.close()

def catalog_selection(path):
    # Synthetic key, intercepted catalog, actual fetch/filters/cache and UI in Chromium.
    app=src.replace("const keyFor=p=>{","const keyFor=p=>{if(p==='or'&&window.orFixture)return 'sk-or-v1-fixture';")
    app=app.replace('return {ask:askWithTaskMemory,','window.catalog385={refreshOne,pause385,save,cachedCatalog277};return {ask:askWithTaskMemory,')
    h.boot(path,app)
    try:
        text=dict(input_modalities=['text','image'],output_modalities=['text'])
        def free(name,**changes):
            return dict(dict(id='sample/'+name+':free',architecture=text,pricing=dict(prompt='0',completion=0)),**changes)
        valid=[free('bridge-vl'),free('flint-next'),free('liquid'),free('particle'),free('unknown',architecture=dict(modality='text->text'))]
        refused=[free('empty',pricing=dict(prompt='',completion='0')),free('charged',pricing=dict(prompt=0,completion='1')),
          free('fee',pricing=dict(prompt='0',completion='0',request='0.1')),free('inactive',active=False),
          free('unsupported',supported_endpoints=['embeddings']),free('wrong',architecture=dict(modality='image->text')),
          free('other',architecture=dict(modality='text->audio')),free('missing',architecture=None),
          free('expired',expiration_date='2000-01-01'),free('paid',id='sample/paid'),free('automatic',id='openrouter/free')]
        rows=valid+refused+[valid[0]]
        requests=[]
        def intercept(route):
            requests.append(route.request.method)
            route.fulfill(json={'data':rows},headers={'Access-Control-Allow-Origin':'*'})
        h.page.route('https://openrouter.ai/**',intercept)
        refresh="async()=>{window.orFixture=true;await catalog385.refreshOne('or',true);return (await T.Storage.get('memory','routerModels')).value}"
        expected={m['id'] for m in valid}
        data=h.ev(refresh)
        assert set(data['or'])==expected and len(data['or'])==len(valid),(data['or'],requests)
        assert sorted(requests)==['GET'] and 'kompatible' in h.loc('#modelList').text_content()
        old=h.ev("d=>catalog385.cachedCatalog277(d,'or',d.catalogTime277.or+8*86400000)",data)
        assert old['models']==[]
        waits=h.ev("""async()=>{const a=catalog385.pause385('or:sample/liquid:free',429,null,true),
         b=catalog385.pause385('or:sample/particle:free',429,'123',true);
         await catalog385.save();return [a,b]}""")
        assert waits==[86400000,123000]
        h.browser.close()
        h.boot(path,app)
        h.page.route('https://openrouter.ai/**',intercept)
        data=h.ev(refresh)
        assert 'Retry-After' in h.loc('#modelList').text_content() and 'vorsorglich 24 h' in h.loc('#modelList').text_content()
        rows[:]=[free('liquid',pricing=dict(prompt='1',completion='1'))]
        data=h.ev(refresh)
        assert not data['or'] and requests==['GET']*3
        print('Catalog costs, text modalities, exclusions, deduplication, TTL, revocation and pause reasons after restart OK (intercepted GETs)')
    finally:
        h.browser.close()

def single_local(path):
    app=src.replace('const Learning306=','window.ow=OpenWork305;const Learning306=')
    app=app.replace('OpenWork305.run(t,p,ctl.signal)','OpenWork305.run(t,p,ctl.signal,{ask:window.singleStep,ready:()=>true,model:()=>"simulated"})')
    h.boot(path,app)
    try:
        for q in ['Wie könntest du deine Architektur verbessern?', 'Das finde ich gut. Welche weiteren Möglichkeiten siehst du, deine Fähigkeiten kreativ weiterzuentwickeln?']:
            row,calls=h.submit(q,'Simulierter Dialog.')
            assert len(calls)==1 and calls[0][0]['currentUserMessage']==q and 'Simulierter Dialog.' in row['t']
        row,calls=h.submit('Welche Verbesserungen empfiehlst du aus dem lokalen Bestand?')
        assert not calls and 'Lokale Grundlage' in row['t']
        print('Two conversational requests and explicit inventory routed through send OK')
        q='Nutze vorhandene lokale Methoden für die Messung. Bestimme die Wortzahl von Wind am See und nenne danach auch die Buchstabenzahl.'
        assert h.ev('q=>ow.intent(q)',q)
        h.ev("""()=>{window.steps=0;window.singleStep=async(prompt,raw)=>{
          const d=JSON.parse(raw);
          if(!steps++)return JSON.stringify({criteria:d.originalSections.map(s=>'Messwerte belegen'),strategy:'Direkte Messung'});
          const o=d.observations.find(o=>o.toolId==='host:text'&&o.status==='returned');
          if(!o)return JSON.stringify({action:'call',toolId:'host:text',method:'count',input:{text:'Wind am See'},reason:'Beide Messwerte'});
          return JSON.stringify({action:'finish',answer:JSON.stringify(o.data),lesson:null,
           requirements:d.plan.requirements.map(x=>({id:x.id,status:'supported',evidence:[o.evidenceId],note:'Gemessen'}))});
        }}""")
        row,calls=h.submit(q,approve=[True]*3)
        rec=h.ev("async()=>(await T.Storage.all('memory')).find(r=>r.id.startsWith('open-work305:legacy:')).value")
        o,=[o for o in rec['observations'] if o['origin']=='model-call' and o['status']=='returned']
        assert not calls and o['data']['words']==3 and o['data']['letters']==9 and rec['result']['gates']['confirmedLocalUse'],str(rec['result'])[:450]
        assert h.ev('steps')==3 and not rec['result']['domainCompletionVerified']
        optional=q.replace('Nutze vorhandene','Nutze bei Bedarf vorhandene')
        h.ev('window.steps=0')
        row,calls=h.submit(optional,approve=[True]*3)
        assert not calls and h.ev('steps')==3
        assert h.ev("""([required,optional])=>{
          const a={id:'R1',quote:'Ermittle die aktive Version.'};
          const o={origin:'model-call',status:'returned',toolId:'host:tools',method:'inspect',requestId:'A',evidenceId:'A',dataIncluded:true,data:{version:3}};
          const v={answer:'Version 3',requirements:[{id:'R1',status:'supported',evidence:['A'],note:'Ausgelesen'}]};
          const gate=q=>ow.finalize(v,[a],[o],{...ow.policy(q),localMethods385:true},null,null,null,null,q).gates;
          return gate(required).confirmedLocalUse===false&&!('confirmedLocalUse' in gate(optional))&&
            gate(optional+' Nutze vorhandene lokale Methoden für die Endkontrolle.').confirmedLocalUse===false;
        }""",[q,optional])
        print('393: optional local method remains callable, mandatory use still needs its own receipt',flush=True)
        print('One host measurement covers both requested metrics, no compulsory chain or extra planning')
    finally:
        h.browser.close()

def reflection_receipts(path):
    """Check actual UI routes and outgoing payloads. Language replies are fixtures."""
    import subprocess
    h=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(h)
    h.pw=pw
    base='d3a397be16cb639693aa612e76e34165359ef74e'
    old=subprocess.check_output(['git','show',base+':index.html'],text=True)
    rows=[dict(role='user' if i%2 else 'assistant',project='legacy',t=f'Privatarchiv {i}') for i in range(1,63)]
    def seed():
        h.ev("""async rows=>{T.rows.splice(0,T.rows.length,...rows);
           await T.Storage.put('memory',{id:'chat',value:{turns:rows}})}""",rows)
    def receipt(question):
        row,calls=h.submit(question,'Antwort des simulierten Sprachmodells.')
        assert len(calls)==1 and 'Privatarchiv' not in str(calls)
        assert not row['cognition'].get('executions')
        return calls[0][0]['context']['selfKnowledge']['invocation']
    saved='Was genau hast du dir gerade als Erfahrung gemerkt und warum ist das für deine zukünftigen Entscheidungen hilfreich?'
    h.boot(path,old)
    try:
        seed()
        h.submit('Lies C5 bis C6')
        row,_=h.submit('Speichere diese Methode.',approve=[True])
        assert row['cognition']['effects'] and not row['cognition'].get('memoryProofs')
        snapshot="async()=>(await T.Storage.get('memory','education270:legacy')).value.practice"
        before=h.ev(snapshot)
        h.browser.close()
        h.boot(path,src)
        assert h.ev(snapshot)==before
        info=receipt(saved)['memory']
        assert info['current']=='gespeichert und zurückgelesen' and info['method']=='chat_read'
        assert h.ev(snapshot)==before
        print('2.3.388 stored practice reread on new build without rewriting, legacy effect independently verified',flush=True)
        seed()
        row,calls=h.submit('Liste die letzten drei Chatbeiträge.')
        assert not calls and 'Privatarchiv 62' in row['t']
        e,=row['cognition']['executions']
        assert e['page']['ids']==[60,61,62]
        info=receipt('Wie hast du das gemacht?')
        assert info['id']==e['id'] and info['method']=='chat_read' and 'page' not in info
        assert receipt('Was lernst du daraus?')['id']==e['id']
        row,_=h.submit('Bitte merke dir diese Erkenntnis für ähnliche Aufgaben.',approve=[True])
        assert e['id'] not in row['t'] and row['cognition']['memoryProofs'][0]['digest']
        stored=h.ev(snapshot)
        assert len(stored)==2 and stored[0]['source']['receiptId']==e['id']
        print('Chronological local read, receipt, short follow-up, and consent linked',flush=True)
        # Work on copies of the trace or the synthetic practice list. Never trust a previous answer.
        failures=h.ev("""async()=>{
          const orig=structuredClone(T.rows),c=T.CognitiveEngine,record=await T.Storage.get('memory','education270:legacy');
          const invalid=[];
          async function check(name,change,mutate){
            const r=structuredClone(orig),v=structuredClone(record);
            change?.(r);
            mutate?.(v.value.practice);
            await T.Storage.put('memory',v);
            const ref=await c.previousExecution('Was hast du dir gerade gemerkt?',r,'legacy',c.begin('legacy'));
            if(ref?.memory?.current==='gespeichert und zurückgelesen')invalid.push(name);
          }
          try{
            await check('missing',null,a=>a.shift());
            await check('tamper',null,a=>a[0].method='chat_search');
            await check('duplicate',null,a=>a.push(structuredClone(a[0])));
            await check('revoked',null,a=>a[0].revoked=true);
            await check('withdrawn source',r=>r[59].withdrawn=true);
            await check('foreign source',r=>r[61].project='island');
            await check('once',r=>r[59].kind='once');
            await check('foreign receipt',r=>r.at(-1).cognition.project='island');
            await check('wrong contract',r=>r[63].cognition.executions[0].methodEvidence='changed');
            await check('ambiguous receipt',r=>r[63].cognition.executions.push(structuredClone(r[63].cognition.executions[0])));
            await check('save withdrawn',r=>r.at(-2).withdrawn=true);
            await check('digest',r=>r.at(-1).cognition.memoryProofs[0].digest='changed');
          }finally{await T.Storage.put('memory',record)}
          return invalid;
        }""")
        assert not failures,failures
        answer='Für benachbarte Beiträge ist die Methode ein möglicher Ansatz. Ich kann die dauerhafte Aufbewahrung im Browser nicht garantieren.'
        row,calls=h.submit(saved,'Ich kann keine dauerhaften Erfahrungen speichern.',answer)
        assert len(calls)==2 and 'nicht garantieren' in row['t'] and 'keine dauerhaften' not in row['t'],row['t']
        for packet,_,_ in calls:
            assert packet['context']['selfKnowledge']['invocation']['memory']['method']=='chat_read'
            assert 'Privatarchiv' not in str(packet)
        assert row['cognition']['recovered']
        row,calls=h.submit(saved,'Ich habe nichts gespeichert.','Ich habe keine Erfahrungen gespeichert.')
        assert len(calls)==2 and 'host:memory/chat_read' in row['t'] and 'nichts gespeichert' not in row['t'],row['t']
        row,calls=h.submit(saved,'Ich habe dein Profil gespeichert. Für ähnliche Aufgaben ist ein direkter Abruf sinnvoll.')
        assert len(calls)==1 and 'Profil gespeichert' not in row['t'] and 'host:memory/chat_read' in row['t'] and 'ähnliche Aufgaben' in row['t'],row['t']
        print('Contradictory denial corrected once, repeated denial reduced to verified receipt, unrelated storage claim rejected OK',flush=True)
        assert h.ev(snapshot)==stored
        print('12 negative receipt controls, positive recheck, no duplicate save OK',flush=True)
        seed()
        row,_=h.submit('Warum hast du meine Korrektur zum Leuchtturm als neue Aufgabe verstanden?',
                       'Ich habe bei der Überarbeitung den Bezug zur Küste verloren.')
        row,calls=h.submit('Was lernst du daraus?',json.dumps(dict(answer='Prüfen.',lesson=None)))
        assert len(calls)==1 and 'Privatarchiv' not in str(calls)
        pair=calls[0][0]['recent']
        assert len(pair)==2 and 'Leuchtturm' in pair[0]['text'] and 'Küste' in pair[1]['text']
        assert not calls[0][0].get('invocation') and h.ev(snapshot)==stored
        assert not h.errors,h.errors
        print('Thematic reflection packet limited to immediate exchange, no fabricated action OK',flush=True)
    finally:
        h.browser.close()

def recall_transfer(path):
    """Real IndexedDB and UI. Only a simulated provider sees the bounded prompt."""
    import re
    # Keep intercepted provider traffic separate from unrelated zero-POST checks.
    h=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(h)
    h.pw=pw
    app=src.replace('return {editTarget,creativeSelectTool',
        'window.education=Education270;window.recall=Recall268;return {editTarget,creativeSelectTool')
    rows=[dict(role='user' if i%2 else 'assistant',project='legacy',
               t=f'Archivprobe {i} 🌱' + ('\nA\u0308 ' if i%3 else ' | …')) for i in range(1,5701)]
    def display(row):
        return row.get('localDisplay',row['t'])
    def table(row,start,n):
        content=display(row)
        assert content.startswith('Position | Rolle | Zeichen') and 'Archivprobe' not in content,content[:190]
        for i in range(start,start+n):
            entry=rows[i-1]
            assert f"C{i} | {entry['role']} | {len(entry['t'])}" in content.splitlines(),content[:230]
        event,=row['cognition']['executions']
        assert event['page']['ids']==list(range(start,start+n))
        assert event['page']['columns']==['role','characters'] and event['pageHash']
        return event['id']
    h.boot(path,app)
    try:
        h.ev("""async rows=>{T.rows.splice(0,T.rows.length,...rows);
           await T.Storage.put('memory',{id:'chat',value:{turns:rows}})}""",rows)
        row,calls=h.submit('Lies C5 bis C8')
        e,=row['cognition']['executions']
        assert not calls and 'Archivprobe 5' in display(row) and e['method']=='chat_read'
        for question in ('Wie hast du das gemacht?',
                         'Welche Erkenntnis gewinnst du daraus für deine zukünftigen Entscheidungen? Und wie könntest du diese Erkenntnis dauerhaft für vergleichbare Aufgaben nutzen?'):
            row,calls=h.submit(question,'Der frühere Lesebeleg zeigt die Methode, nicht die Eignung für jede Aufgabe.')
            assert e['id'] in str(calls) and 'chat_read' in str(calls)
            assert all(f'Archivprobe {i} ' not in str(calls) for i in range(5,9))
            assert row['cognition']['previousExecution']['id']==e['id']
        row,calls=h.submit('Könntest du dir den erfolgreichen Abrufweg für spätere Nachfragen merken?',approve=[True])
        assert not calls and 'zurückgelesen' in display(row),display(row)
        saved_id=row['cognition']['memoryProofs'][0]['id']
        row,calls=h.submit('Was genau hast du dir gerade als Erfahrung gemerkt und warum ist das für deine zukünftigen Entscheidungen hilfreich?', 'Simulierte Antwort.')
        assert row['cognition']['route']=='Gespräch' and len(calls)==1
        assert saved_id not in str(calls) and 'Archivprobe' not in str(calls)
        meta=calls[0][0]['context']['selfKnowledge']['invocation']['memory']
        assert meta['method']==e['method'] and meta['transfer']=='offen' and meta['current']=='gespeichert und zurückgelesen'
        h.browser.close()
        h.boot(path,app)
        lesson=h.ev("async()=>(await education.read('legacy')).practice.find(x=>x.source?.receiptId)")
        assert lesson['source']['receiptId']==e['id'] and 'Archivprobe' not in str(lesson)
        assert not h.ev("()=>education.practiceContext('Plane eine Wanderung','legacy')")
        assert not h.ev("()=>education.practiceContext('Nachricht C3','anderes-projekt')")
        print('Confirmed source, linked reflection, consent, persisted hint, unrelated and foreign controls OK',flush=True)

        row,calls=h.submit('Was weißt du über unsere gespeicherten Gesprächsbeiträge?', 'Der lokale Projektverlauf ist dafür die mögliche Quelle.')
        ctx=calls[0][0]['context']
        assert ctx['profile211']=='recall' and ctx['practice270'][0]['method']=='chat_read',list(ctx)
        assert any('chat_read' in d['methods'] for d in ctx['callableTools'])
        assert not row['cognition'].get('executions')
        print('General recall received method hint and registry without implicit execution OK',flush=True)
        # The intercepted decision depends on both the received hint and the live contract.
        # Neither the source receipt nor any stored text is needed for it.
        packets=[]
        def planner(route):
            if route.request.method!='POST':return route.fallback()
            data=json.loads(route.request.post_data_json['messages'][-1]['content'])
            packets.append(data)
            ctx=data['context']
            decision=dict(intent='CHAT',answer='Bitte Bereich präzisieren.')
            for hint in ctx.get('practice270',[]):
                if not any(d['id']==hint['toolId'] and hint['method'] in d.get('contracts',{})
                           for d in ctx.get('callableTools',[])):continue
                a,b=map(int,re.findall(r'\bC(\d+)',data['currentUserMessage']))
                decision=dict(intent='INVOKE_TOOL',toolId=hint['toolId'],method=hint['method'],
                              input=dict(id=a,limit=b-a+1),columns=['role','characters'])
                break
            route.fulfill(headers={'Access-Control-Allow-Origin':'*'},json={
                'choices':[{'message':{'content':json.dumps(decision)},'finish_reason':'stop'}]})
        pattern='https://api.groq.com/**'
        h.page.route(pattern,planner)
        try:
            row,_=h.submit('Kannst du mir die gespeicherten Gesprächsbeiträge C13 bis C18 mit Rolle und Textlänge tabellarisch auflisten?',approve=[True])
        finally:
            h.page.unroute(pattern,planner)
        assert len(packets)==1 and 'Archivprobe' not in str(packets) and lesson['id'] not in str(packets)
        first=table(row,13,6)
        c=row['cognition']
        assert first!=e['id'] and lesson['id'] in str(c['local'])
        assert 'host:memory/chat_read' in c['sentContext']['methodHints'] and 'host:memory/chat_read' in c['applied']
        assert 'Methodenwahl · host:memory/chat_read' in c['local']
        print('Simulated planner used transmitted hint and contract, real host fetched different originals, exact Unicode counts OK',flush=True)
        h.browser.close()
        h.boot(path,app)
        row,calls=h.submit('Und die nächsten sechs bitte.')
        assert not calls and table(row,19,6)!=first
        row,calls=h.submit('Noch zwei weitere Beiträge.')
        assert not calls and table(row,25,2)!=first
        h.ev("()=>T.rows.at(-1).cognition.executions[0].page.columns.push('text')")
        row,calls=h.submit('Die folgenden drei.')
        assert not calls and 'nicht eindeutig' in display(row) and not row['cognition'].get('executions')
        assert 'Archivprobe' not in display(row)
        print('Metadata-only pages retained twice across restart, changed projection blocked before reading OK',flush=True)

        q='Kannst du mir die sechs gespeicherten Gesprächsbeiträge ab C13 mit ihrer jeweiligen Rolle und exakten Zeichenanzahl tabellarisch auflisten?'
        plan=dict(intent='INVOKE_TOOL',toolId='host:memory',method='chat_read',input=dict(id=13,limit=6),columns=['role','characters'])
        row,calls=h.submit('C13 bis C18 einschließlich. Nur C-Nummer, Rolle und Zeichenanzahl tabellarisch. Keine Originaltexte.',
                           json.dumps({**plan,'columns':['role','characters','text']}),approve=[True])
        table(row,13,6)
        row,calls=h.submit('Die nächsten drei bitte.')
        assert not calls and table(row,19,3)
        row,calls=h.submit('Zeige mir für C13 bis C18 die Rolle und die Zeichenanzahl der Texte als Tabelle.',
                           json.dumps({**plan,'columns':['role','characters','text']}),approve=[True])
        table(row,13,6)
        for bad in [dict(input=dict(id=14,limit=6)),dict(columns=['text']),dict(method='inventory')]:
            row,calls=h.submit(q,json.dumps({**plan,**bad}))
            assert calls and not row['cognition'].get('executions') and 'Archivprobe' not in display(row)
        row,calls=h.submit(q,json.dumps(plan),approve=[False])
        assert 'abgelehnt' in display(row) and not row['cognition'].get('executions')
        row,calls=h.submit(q,json.dumps(plan),approve=[True])
        table(row,13,6)
        h.ev("()=>delete T.rows.at(-1).cognition.executions[0].page.columns")
        row,calls=h.submit('Die nächsten vier.')
        assert not calls and 'nicht eindeutig' in display(row) and not row['cognition'].get('executions')
        row,calls=h.submit('Lies C42 bis C43')
        assert not calls and 'Archivprobe 42' in display(row)
        row,calls=h.submit('Die folgenden zwei.')
        assert not calls and 'Archivprobe 44' in display(row)
        row,calls=h.submit('Speichere die Methode aus C5702 für später.',approve=[False])
        assert not calls and 'Keine Methodenerfahrung' in display(row),display(row)
        h.ev("async()=>{T.rows[4].withdrawn=true;await T.Storage.put('memory',{id:'chat',value:{turns:T.rows}})}")
        assert not h.ev("()=>education.practiceContext('Beitrag C42','legacy')")
        row,calls=h.submit('Merke dir die Methode aus C5702.')
        assert not calls and 'Keine Speicherung' in display(row)
        assert not h.errors,h.errors
        print('Narrow scope, wrong reference and method, refusal, missing columns, ordinary originals, explicit older source and withdrawal OK',flush=True)
    finally:
        h.browser.close()

def orchestra392(path):
    """Real sandbox, project storage and UI. Provider replies below are scripted."""
    import secrets
    app=src.replace('return {editTarget,creativeSelectTool','window.orch={AdaptiveMethod311,Context211,Host220,Standard223,StudioExecutionGate313,WebResearch307,AutoWeb308,Router};return {editTarget,creativeSelectTool')
    app=app.replace("function arithmeticCheck(c,input,result){","window.check392=arithmeticCheck;function arithmeticCheck(c,input,result){")
    h.boot(path,app)
    try:
        # Different field and method names from the original user example.
        arithmetic=dict(description='Arithmetische Terme, 4 Dezimalstellen',
            input=dict(properties=dict(term=dict(type='string'))),
            output=dict(properties=dict(value=dict(type='number'))),
            tests=[dict(input=dict(term='8+3'),expected=dict(value=11)),dict(input=dict(term='2/3'),expected=dict(value=.6667))])
        assert h.ev("""c=>[['31/7',4.4286],['1,5+2',1],['36-36',0],['2x3',2],['-3+5',0]].map(([term,value])=>{
            try{check392(c,{term},{value});return true}catch{return false}
        })""",arithmetic)==[True,False,True,False,False]
        # The name has no semantic overlap with the requested operation.
        h.submit(holdout,fixture,review,approve=[True])
        first,=h.ev("()=>T.Storage.all('tools')")
        second=dict(first,id=h.ev('crypto.randomUUID()'),name='Kiesel')
        spec=dict(version='1',methods=dict(square=dict(contract['methods']['double'],description='Quadrat bilden',
            tests=[dict(input=dict(n=2),expected=4),dict(input=dict(n=6),expected=36)])))
        page=fixture.replace(json.dumps(contract),json.dumps(spec)).replace('double','square').replace('n=>n*2','n=>n*n')
        second['versions']=[dict(code=page)]
        h.ev("""t=>{window.qualified=orch.Standard223.qualify(t,new AbortController().signal)
          .then(async q=>{t.versions[0].standard223=q;await T.Storage.put('tools',t);return q.state})}""",second)
        h.page.get_by_role('button',name='Bestätigen',exact=True).last.click()
        assert h.ev('qualified')=='Vertrag und Sollwerttests bestanden'
        for t in ['Berechne (13+4)*3/2.', 'Wie viel ist (13+4)*3/2?']:
            row,calls=h.submit(t)
            assert not calls and row['t']=='25,5',(t,row['t'])
        row,calls=h.submit('Berechne 48*2. Nutze ein passendes Werkzeug.',json.dumps(dict(toolId='')),'96')
        assert any(d['id']==first['id'] for d in calls[0][0]['tools']),calls[0][0]
        row,calls=h.submit('Verdopple 37.',json.dumps(dict(toolId='')),'74')
        assert any(d['id']==first['id'] for d in calls[0][0]['tools']),calls[0][0]
        assert h.ev("""async()=>{const t=(await T.Storage.all('tools'))[0];
         return [core.toolIntent('Verdopple 37 ohne Werkzeug.',[t]),standard.eligible({...t,projectId:'elsewhere'}),standard.eligible({...t,revoked:true})]}""")==[False]*3
        n=secrets.randbelow(21)+11
        game='''<!doctype html><html lang="de"><head><title>Lichtspur</title></head>
        <body><canvas width="250" height="250"></canvas>
        <script>const canvas=document.querySelector('canvas'),ctx=canvas.getContext('2d');
        let points=0;canvas.onclick=()=>ctx.fillText('Punkte '+(++points),20,20*points);</script></body></html>'''
        q=f'Baue ein spielbares 3D-Spiel mit einem Lichtschiff. Verdopple {n} und nimm das Quadrat davon als Startwert.'
        plan=dict(prompt='Räumliche Rennstrecke',steps=[
            dict(intent='INVOKE_TOOL',toolId=first['id'],method='double',input=dict(n=n)),
            dict(intent='INVOKE_TOOL',toolId=second['id'],method='square',input={},fromPrevious='n')])
        row,calls=h.submit(q,json.dumps(plan),game,approve=[True]*4)
        assert len(calls)==2 and calls[0][0]['studio']=='studio:game' and calls[0][0]['request']==q,row['t']
        assert row.get('localDisplay') and str((2*n)**2) in calls[-1][0]['request'] and 'square' in (row.get('localDisplay') or row['t']) and 'Laufzeitprüfung' in (row.get('localDisplay') or row['t']),row['t']
        assert h.ev("async()=>(await T.Storage.get('assets','gameLab')).data.source")==game
        print('392: two real local calls and bound studio input',n,2*n,(2*n)**2,flush=True)
        h.browser.close()
        h.boot(path,app)
        o=h.ev("""async q=>orch.AdaptiveMethod311.studioOptions(q,'legacy',new AbortController().signal)""",'Erstelle ein Rennspiel und berechne den Punktewert als Quadrat.')
        assert any('square' in d.get('previouslyVerified',[]) for d in o['methods']),o
        assert not h.ev("async()=> (await orch.AdaptiveMethod311.studioOptions('Baue ein Spiel über Leuchttürme.', 'legacy', new AbortController().signal)).methods")
        assert h.ev("""async()=>{const task='Erstelle ein Rennspiel und berechne den Punktewert als Quadrat.';
         const ctl=new AbortController(), options=await orch.AdaptiveMethod311.studioOptions(task,'legacy',ctl.signal);
         const t=(await T.Storage.all('tools')).find(t=>standard.contract(t)?.methods.square);
         t.versions.push(t.versions[t.active]);t.active++;
         await T.Storage.put('tools',t);
         try{await orch.AdaptiveMethod311.prepareStudioData(task,{steps:[{intent:'INVOKE_TOOL',method:'square',input:{n:6},toolId:t.id}]},options,'legacy',ctl.signal,{});return false}
         catch(e){return /Werkzeugstand geändert/.test(e.message)}
         finally{t.versions.pop();t.active--;await T.Storage.put('tools',t)}}""")
        # Reject a provider handover. The previous working asset must survive.
        row,calls=h.submit(q,json.dumps(dict(plan,steps=plan['steps'][:1])),approve=[True,True,False])
        assert len(calls)==1 and 'bleiben lokal' in (row.get('localDisplay') or row['t']),row['t']
        assert h.ev("async()=>(await T.Storage.get('assets','gameLab')).data.source")==game
        invalid=json.dumps(dict(plan,steps=[dict(plan['steps'][0],toolId='host:github')]))
        row,calls=h.submit(q,invalid,invalid,approve=[True])
        assert len(calls)==2 and 'Vorgabe' in (row.get('localDisplay') or row['t']),(len(calls),row['t'])
        assert 'Host-Prüfung wiederholt fehlgeschlagen (STUDIO_UNKNOWN_METHOD)' in h.ev('orch.Router.connectionReport()')
        assert h.loc('#prompt').input_value()==q
        assert h.ev("async()=>(await T.Storage.get('assets','gameLab')).data.source")==game
        print('392: restart, verified experience, refusal, invalid method, bounded stop and preserved game OK',flush=True)
    finally:
        h.browser.close()

def links392(path):
    from urllib.parse import urlparse,parse_qs
    app=src.replace('return {editTarget,creativeSelectTool','window.ww={WebResearch307,AutoWeb308};return {editTarget,creativeSelectTool')
    h.boot(path,app)
    try:
        queries=[]
        def intercept(route):
            r=route.request
            assert 'authorization' not in r.headers and 'cookie' not in r.headers
            qs=parse_qs(urlparse(r.url).query)
            queries.append(qs)
            route.fulfill(json={'query':{'pages':[dict(pageid=521,title='Sonar',extract='Akustische Impulse dienen der Ortung unter Wasser.'),
              dict(pageid=402,title='Fremd',extract='Niemals weiterreichen.')] }},headers={'Access-Control-Allow-Origin':'*'})
        h.page.route('https://de.wikipedia.org/**',intercept)
        q='Lies https://de.wikipedia.org/wiki/Sonar'
        row,calls=h.submit(q,approve=[False])
        assert not calls and len(queries)==1 and queries[0]['titles']==['Sonar'] and 'generator' not in queries[0]
        assert 'Akustische Impulse' in row['t'] and 'Niemals' not in row['t'],row['t']
        for target in ['https://de.wikipedia.org/wiki/Sonar?token=secret','http://127.0.0.1/','https://de.wikipedia.org.evil.invalid/wiki/Sonar']:
            row,calls=h.submit('Lies '+target)
            assert not calls and len(queries)==1 and 'keine Seite' in row['t'],row['t']
        row,calls=h.submit('Lies https://de.wikipedia.org/wiki/Mein_Kennwort')
        assert not calls and len(queries)==1
        def metadata(route):
            r=route.request
            assert 'authorization' not in r.headers and 'cookie' not in r.headers
            qs=parse_qs(urlparse(r.url).query)
            queries.append(qs)
            data={'items':[dict(full_name='demo/sound',description='Klangwerkstatt'),dict(full_name='demo/other',description='Niemals weiterreichen.')]} if 'api.github.com' in r.url else {'message':{'items':[dict(DOI='10.1234/abc',title=['Schallwellen'],abstract='Schall breitet sich aus.')]}}
            route.fulfill(json=data,headers={'Access-Control-Allow-Origin':'*'})
        h.page.route('https://api.github.com/**',metadata)
        h.page.route('https://api.crossref.org/**',metadata)
        row,calls=h.submit('Vergleiche https://github.com/demo/sound und https://doi.org/10.1234/abc',approve=[False])
        assert not calls and len(queries)==3 and queries[-2]['q']==['repo:demo/sound'] and queries[-1]['filter']==['doi:10.1234/abc'],queries
        assert 'Klangwerkstatt' in row['t'] and 'Schallwellen' in row['t'] and 'Niemals' not in row['t'],row['t']
        print('392: exact public reference only, private, unrelated and unsupported targets excluded',flush=True)
    finally:
        h.browser.close()

def build392(path):
    h.boot(path,src)
    try:
        # Simulated review and generation, real Forge, sandbox and separate approvals.
        task='Erstelle ein 3D-Spiel mit einem Lichtschiff. Nutze als Startenergie den verdoppelten Wert von 17.'
        need=dict(intent='NEED_TOOL',method='double',input=dict(n=17),reason='Test einer fehlenden Skalierung',source='Verdoppelt ganze Zahlen.')
        plan=json.dumps(dict(prompt='Fliege durch eine Sternenwelt',steps=[need]))
        row,calls=h.submit(task,plan,json.dumps(need),approve=[True,False])
        assert not h.ev("()=>T.Storage.all('tools')") and len(calls)==2,row['t']
        print('392: refused development produces no tool',flush=True)
        game='''<!doctype html><html lang="de"><head><title>Lichtflug</title></head>
        <body><canvas width="250" height="250"></canvas>
        <script>const canvas=document.querySelector('canvas'),ctx=canvas.getContext('2d');
        let points=34;canvas.onclick=()=>ctx.fillText('Punkte '+(++points),20,20*points);</script></body></html>'''
        row,calls=h.submit(task,plan,json.dumps(need),fixture,review,game,approve=[True]*5)
        assert len(calls)==5 and '"result":34' in calls[-1][0]['request'],row.get('localDisplay',row['t'])
        assert h.ev("async()=>(await T.Storage.get('assets','gameLab')).data.source")==game
        print('392: explicit need, review, real Forge/contract, invocation and return to same studio OK',flush=True)
    finally:
        h.browser.close()

def stage392(path):
    h.boot(path,src)
    try:
        queries=[]
        def intercept(route):
            queries.append(route.request.url)
            route.fulfill(json={'query':{'pages':[dict(pageid=720,title='Navigation',extract='Landmarken dienen der Orientierung.')] }},headers={'Access-Control-Allow-Origin':'*'})
        for prefix in ['de','en']:
            h.page.route('https://'+prefix+'.wikipedia.org/**',intercept)
        q='Baue ein spielbares 3D-Spiel über die Navigation im Fjord.'
        plan=json.dumps(dict(prompt='Fjord, Bojen und ein Steuerrad',researchTerm='Navigation'))
        game='''<!doctype html><html lang="de"><head><title>Seefahrt</title></head>
        <body><canvas width="250" height="250"></canvas>
        <script>const canvas=document.querySelector('canvas'),ctx=canvas.getContext('2d');
        let points=0;canvas.onclick=()=>ctx.fillText('Bojen '+(++points),20,20*points);</script></body></html>'''
        partial={'choices':[{'message':{'content':'<html><script>UNVERIFIED'},'finish_reason':'length'}]}
        row,calls=h.submit(q,plan,partial,game,approve=[True]*2)
        assert len(calls)==3 and len(queries)==2 and all('Fjord' not in x for x in queries),row
        assert 'Landmarken dienen' in calls[-1][0]['request'] and 'UNVERIFIED' not in str(calls[-1]),calls[-1]
        assert q in calls[-1][0]['request'] and 'wikipedia.org' in row.get('localDisplay',row['t'])
        assert h.ev("async()=>(await T.Storage.get('assets','gameLab')).data.source")==game
        h.page.keyboard.press('Escape')
        row,calls=h.submit(q,json.dumps(dict(refusal=True,prompt='Unzulässig')),approve=[True])
        assert len(calls)==1 and h.ev("async()=>(await T.Storage.get('assets','gameLab')).data.source")==game
        print('392: bounded approved public search, length stop, compact recovery with original brief OK',flush=True)
    finally:
        h.browser.close()

def reuse392(path):
    # The second decision rejects a redundant build. No tool is installed.
    h.boot(path,src)
    try:
        task='Erstelle ein spielbares 3D-Spiel. Die Anzahl von xy in xyxxy bestimmt die Zahl der Tore.'
        inp=dict(text='xyxxy',needle='xy')
        need=dict(intent='NEED_TOOL',method='occurrences',input=inp,reason='Zählung benötigt',source='Zählt Treffer')
        plan=json.dumps(dict(prompt='Fliege durch Tore',steps=[need]))
        use=json.dumps(dict(intent='INVOKE_TOOL',toolId='host:text',method='occurrences',input=inp))
        game='''<!doctype html><html lang="de"><head><title>Tore</title></head>
        <body><canvas width="250" height="250"></canvas>
        <script>const canvas=document.querySelector('canvas'),ctx=canvas.getContext('2d');
        let points=2;canvas.onclick=()=>ctx.fillText('Tore '+(--points),20,20*points);</script></body></html>'''
        row,calls=h.submit(task,plan,use,game,approve=[True,True])
        assert len(calls)==3 and '"count":2' in calls[-1][0]['request'] and '"control":2' in calls[-1][0]['request'],row.get('localDisplay',row['t'])
        assert not h.ev("()=>T.Storage.all('tools')")
        print('392: existing local measurement supersedes proposed tool creation OK',flush=True)
    finally:
        h.browser.close()

def thread393(path):
    # Real send, persistent browser profile, build register, patch guards and router.
    app=src.replace('return {editTarget,creativeSelectTool',
      'window.R={OpenWork305,Chain222,Recall268,ActionFirst238,FidorlaTaskMemory304,Evidence75};return {editTarget,creativeSelectTool')
    def job():
        return h.ev("()=>R.Evidence75.read()")
    def stream(*edits):
        return '\n'.join([*map(json.dumps,edits),'{"done":true}'])
    h.boot(path,app)
    try:
        row,calls=h.submit('PoNe – Rückmeldung zur Orientierung. Beim Patchkonflikt C7 war der Strategiewechsel gut. Die Werkzeugliste allein hat mir wenig geholfen.', 'Danke für die Rückmeldung.')
        assert len(calls)==1 and row['cognition']['route']=='Gespräch' and not row['cognition']['effects'],row
        assert not h.ev("()=>R.ActionFirst238.orientation('Bitte speichere dieses Feedback als Erfahrung.')")
        assert not h.ev("()=>R.ActionFirst238.orientation('Feedback zum Entwurf. Prüfe den Patch jetzt.')")
        row,calls=h.submit('Feedback zum Werkzeugbau. Deine Einschätzung war hilfreich.',429)
        assert len(calls)==1 and not row['cognition'].get('executions')
        print('393: feedback, one bounded failed post, separate storage and action requests OK',flush=True)
        for q,ids in [('Suche den Reparaturweg zum Patchkonflikt C1',[3]),('Zeige mir Chatbeitrag C1 zum Reparaturweg',[1,2]),('Lösungsweg für Konflikt C9',[])]:
            found=h.ev("""q=>R.Recall268.select({turns:['Winterlied','Schnee','Patchkonflikt C1. Reparaturweg offen.'].map((t,i)=>({role:i===1?'assistant':'user',project:'legacy',t}))},'legacy',q).records.map(x=>x.id)""",q)
            assert found==ids,(q,found)
        q='Setze die unterbrochene Entwicklung meines Farbklangs V2 auf Grundlage der gesicherten Änderungen selbständig fort.'
        assert h.ev("""q=>{const c=R.Chain222,p=c.plan230(q);return p.kind==='development'&&p.noNew&&!!c.gate230(p,[],{toolId:'host:tools',method:'build'})&&c.progress230(p,[{toolId:'host:tools',method:'list',id:'ok',result:[]}]).every(x=>!x.done)}""",q)
        result=h.ev("""()=>{
          const q='Erarbeite einen alternativen Reparaturweg für Patchkonflikt C7.';
          const r={id:'R1',quote:q},o={toolId:'host:memory',method:'chat_search',status:'returned',origin:'model-call',requestId:'receipt',evidenceId:'receipt',dataIncluded:true,data:{records:[]}};
          const v={answer:'Alternativer Reparaturweg erfolgreich durchgeführt.',requirements:[{id:r.id,status:'supported',evidence:['receipt']}]};
          return R.OpenWork305.finalize(v,[r],[o],R.OpenWork305.policy(q),null,null,null,null,q);
        }""")
        assert result['state']=='incomplete' and result['requirements'][0]['status']=='open',result
        print('393: host rejects catalog and memory receipts as sole evidence for an actual repair OK',flush=True)
        large=fixture.replace('</head>','<!--'+'Basis '*2300+'--></head>')
        h.submit(holdout,large,review,approve=[True])
        first,=h.ev("()=>T.Storage.all('tools')")
        a=dict(before='<body>',after='<body><span>Licht</span>')
        b=dict(before='</body>',after='<footer>Nacht</footer></body>')
        noop=dict(before='<span>Licht</span>',after='<span>Licht</span>')
        h.submit('Erweitere Werkzeug-ID '+first['id']+' um eine Anzeige und eine Fußzeile.',stream(a,b,noop),stream(noop),approve=[True])
        saved=job()
        assert saved['patch']['edits']==[a,b]
        h.browser.close()
        h.boot(path,app)
        for task in [q,'Setze den Bauauftrag '+saved['id']+' für Farbklang V2 fort.', 'Bitte nimm die unterbrochene Entwicklung für Werkzeug-ID '+first['id']+' wieder auf.']:
            row,calls=h.submit(task,approve=[False])
            assert not calls and 'nicht freigegeben' in row['t'] and job()==saved,row
        row,calls=h.submit('Setze Bauauftrag '+saved['id']+' mit Ausgangsversion 5 fort.')
        assert not calls and 'Ausgangsversion' in row['t'] and job()==saved
        for bad in [q+' Werkzeug-ID '+saved['id'],q.replace('V2','V8'),q.replace('Farbklangs','Schwebeboots'),q.replace('V2','V2 für Bauauftrag 11111111-1111-4111-8111-111111111111')]:
            row,calls=h.submit(bad)
            assert not calls and 'Auftragsinventur' in row['t'] and job()==saved
        reg=h.ev('()=>R.Evidence75.read().then(R.Evidence75.resumeCommand)').split(': ')[1]
        h.submit('Auftrag pausieren: '+reg)
        row,calls=h.submit('Setze den Bauauftrag '+reg+' fort.',approve=[False])
        assert not calls and job()==saved
        row,calls=h.submit('Zeige mir den Reparaturweg für C1 aus Bauauftrag 11111111-1111-4111-8111-111111111111.')
        assert not calls and 'Kein eindeutiger Bezug' in row['t'] and not row['cognition'].get('buildRef393')
        row,calls=h.submit('Zeige mir den konkreten Reparaturweg für C1.')
        assert not calls and 'Isolierter Ersatz' in row['t'] and row['cognition']['buildRef393']['id']==saved['id'],row
        assert h.ev("""async row=>{
         const fn=R.FidorlaTaskMemory304.buildIntent;
         for(const last of [{...row,withdrawn:true},{...row,project:'other'},{...row,cognition:{...row.cognition,scope:'once'}},{...row,cognition:{}}])
          if(await fn('Weiter','legacy',last))return false;
         const changed=structuredClone(row);changed.cognition.buildRef393.patch='stale';
         if(!(await fn('Weiter','legacy',changed)).error)return false;
         if(await fn('Wie lässt sich der pausierte Bauauftrag fortsetzen?','legacy',row))return false;
         return (await fn('Setze fort','legacy',row)).job.id===row.cognition.buildRef393.id;
        }""",row)
        row,calls=h.submit('Dann mach.',approve=[False])
        assert not calls and 'nicht freigegeben' in row['t'] and job()==saved
        print('393: restart, tool/job/register IDs, paused slot, conflict vs chat, short continuation and refusals OK',flush=True)
        # Throttle one free provider, leave several of its models available and one eligible alternative.
        h.ev('window.audioTest=true')
        providers=[]
        def intercept(route):
            req=route.request
            if req.method=='GET':return route.fallback()
            providers.append('gemini' if 'googleapis.com' in req.url else 'groq')
            route.fulfill(status=429,json={'error':{'message':'fixture'}},headers={'Access-Control-Allow-Origin':'*'})
        for prefix in ['https://generativelanguage.googleapis.com/**','https://api.groq.com/**']:
            h.page.route(prefix,intercept)
        row,_=h.submit(q,approve=[True,False,True])
        assert len(providers)==2 and len(set(providers))==2,(providers,row['t'][:320])
        assert job()['patch']['edits']==[a,b] and h.ev("()=>T.Storage.all('tools')")==[first]
        print('393: two simulated 429s, isolated providers, unchanged two-post limit and retained patch OK',flush=True)
        assert 'Details im Routerprotokoll' in row['t'] and 'HTTP 429' in row['t'] and 'ohne Pause' not in row['t'],row['t']
        snapshot=job()
        for question in ('Wieso hast du nur zwei Anbieter probiert?', 'Warum hat der Router keine alternativen Modelle eingesetzt?'):
            row,calls=h.submit(question)
            assert not calls and len(providers)==2 and job()==snapshot
            assert row['cognition']['route']=='Routerauskunft' and 'HTTP 429' in row['localDisplay'] and 'Patchreparatur' in row['localDisplay'],row
        h.browser.close()
        h.boot(path,app)
        assert h.ev("""async id=>{
          const resume=rows=>R.FidorlaTaskMemory304.buildIntent('Weiter!', 'legacy',rows.at(-1),rows);
          if((await resume(T.rows))?.job?.id!==id)return false;
          for(const bad of [{withdrawn:true},{project:'other'},{kind:'once'},{requestId:'unknown'}]){
            const rows=structuredClone(T.rows);
            Object.assign(rows.at(-4),bad);
            if(await resume(rows))return false;
          }
          const rows=structuredClone(T.rows);
          rows.splice(-3,1);
          return !await resume(rows);
        }""",saved['id'])
        row,calls=h.submit('Setze fort!',approve=[False])
        assert not calls and 'nicht freigegeben' in row['t'] and job()==snapshot
        print('396: local diagnostics, restart, bound continuation, broken links and renewed consent OK',flush=True)

    finally:
        h.browser.close()

def kompass396(path):
    h.boot(path,src)
    try:
        # The planner may correct a classification before any action or mandatory proof.
        h.submit('Wir beide warten in der Sternwarte auf den Sonnenuntergang.', 'Ich lege die Karte auf den Tisch.')
        row,calls=h.submit('Wie hast du deine Gewohnheiten oder deine Vorgehensweise verbessert?', 'Ich zeichne den Weg ein.')
        assert len(calls)==1 and row['cognition']['route']=='Gespräch' and 'Evidence Journal' not in row['t'],row
        row,calls=h.submit('Stimmt deine vorherige Einschätzung?',
          json.dumps(dict(route='context',reason='Bezug zur letzten Nachricht')),
          json.dumps(dict(route='conversation',actions=[],reason='Persönliche Unterhaltung')),
          'Wir zeichnen gemeinsam.')
        assert len(calls)==3 and row['cognition']['route']=='Gespräch' and 'Evidence Journal' not in row['t'],row
        assert 'Wir zeichnen gemeinsam.' in row['t'] and 'Ich zeichne den Weg ein.' in json.dumps(calls[-1][0]),row
        for q in ['Warum hat dein Kollege das Modell der Lok nicht verwendet?',
                  'Warum hast du das Modell des Gebäudes gewählt?']:
            row,calls=h.submit(q,'Es war handlicher.')
            assert len(calls)==1 and row['cognition']['route']!='Routerauskunft'
        print('396: conversation, planner correction with retained context and unrelated models OK',flush=True)
    finally:
        h.browser.close()

def conversation394(path):
    # Only the host is under test. The browser harness intercepts all model traffic.
    def pad(start,n,end):
        k=n-len((start+end).encode('utf-16-le'))//2
        assert k>=0
        return start+(' Am Ufer winkt der Fährmann.'*110)[:k]+end

    h.boot(path,src)
    try:
        queries=[
            pad('Oh, ja, das machst du gut.(Ich lege meine Hand auf die Tischplatte, greife in die Papiertüte und führe den Pinsel zum Papier.',173,').'),
            pad('(Ich male weiter und weiter.) Mhh, oh, das wird bunt. (Ich hole den Pinsel aus dem Wasserglas und male einen Stern.',215,').🎨🖌️❤️'),
            pad('(Während ich den Tisch dekoriere, kommt Timo wieder ins Boot und setzt sich auf die Bank.',173,').'),
            'Weiter',
            pad('Also, es ist ein bisschen schief, aber ganz nett ist es allemal 🥰, und was hältst du hinter deinem Rücken',158,'?'),
            pad('Wo sind wir gerade und was ist eben passiert',86,'?')]
        replies=[pad('Ich drehe den Teller.',711,' 🖌️'),
                 pad('Das Papier wird langsam trocken.\n\nBlau.\n\nGold.\n\nGrün.\n\n',752,'Kommt Timo gleich wieder? 🎨'),
                 'Timo ist wieder da und betritt den Raum.',
                 pad('Timo ist wieder da! Ich stehe im Atelier.\n\nBlau.\n\nGold.\n\n',777,'Ein Schirm aus Notenpapier! 🎨'),
                 'Ein kleines Geschenk.', 'Das war die Flussfahrt.']
        routes=set()
        for i,(q,a) in enumerate(zip(queries,replies)):
            row,calls=h.submit(q,a)
            routes.add(row['cognition']['route'])
            assert len(calls)==1 and a[-8:] in row['t'],(i,row['t'][-100:])
            history=calls[0][0]['context'].get('history',[])
            assert len(history)==2*i and [x['role'] for x in history]==['user','assistant']*i,(i,history)
            if i>=4:
                assert 'Papiertüte' in str(history) and 'Schirm aus Notenpapier' in str(history)
        assert {'Gespräch','Fachauftrag'}<=routes,routes
        row,calls=h.submit('Was haben wir nach dem Wasserglas gemacht?','Es gab kein Wasserglas.','Timo kam an Bord.')
        assert len(calls)==2 and 'Timo kam' in row['t'] and row['cognition'].get('recovered'),row
        for packet,_,_ in calls:
            m=packet['context']['memory216']
            assert 'C3' in m['chronology'] and [x.split()[0] for x in m['excerpts']]==['C3','C4','C5','C6','C7','C8'],m
            assert 'Timo' in m['excerpts'][2] and 'Wasserglas' in m['excerpts'][0]
        _,calls=h.submit('Was haben wir vor der Papiertüte gesehen?','Der Anfang ist offen.')
        m=calls[0][0]['context']['memory216']
        assert len(m['excerpts'])==2 and 'Kein freigegebenes' in m['chronology']
        _,calls=h.submit('Was haben wir nach dem Ufer gemacht?','Welche Stelle meinst du?')
        assert 'nicht eindeutig' in calls[0][0]['context']['memory216']['chronology']
        row,calls=h.submit('Ich führe den Karren weiter über die Brücke.','Drei Nebelhörner!')
        assert row['cognition']['route']=='Gespräch' and len(calls)==1
        row,calls=h.submit('Zähle „xy“ im Text: xy0xyXYxy')
        assert not calls and '3' in row['t'],row
        row,calls=h.submit('Berechne 48*2.')
        assert not calls and '96' in row['t'],row
        _,calls=h.submit('Und was passiert jetzt?', 'Ein schwimmendes Theater taucht auf!')
        history=calls[0][0]['context']['history']
        assert 'Karren' in str(history) and 'xy0xy' not in str(history) and '48*2' not in str(history),history
        row,calls=h.submit('Unser Dirigent lacht, weil sogar der Regressionstest im Takt hüpft. 😂','Die Pauke ruft Zugabe!')
        assert len(calls)==1 and 'Zugabe' in row['t'] and not row['cognition'].get('executions'),row
    finally:
        h.browser.close()
    h.boot(path,src)
    try:
        rejected={'choices':[{'finish_reason':'content_filter','message':{'content':''}}]}
        row,calls=h.submit('Welche Kulisse siehst du?',rejected)
        assert len(calls)==1 and row['cognition'].get('declined'),row
        _,calls=h.submit('Ich gehe zum Steg.',503,'Ein Reiher wartet.')
        assert len(calls)==2 and calls[0][2]!=calls[1][2]
        for packet,_,_ in calls:
            history=packet['context']['history']
            assert 'Pauke' in str(history) and 'Kulisse' not in str(packet) and 'xy0xy' not in str(packet),history
        h.ev("""()=>T.rows.push(
            {role:'user',t:'Ich liebe Mandarinen.'},{role:'assistant',t:'Das merke ich mir.'},
            {role:'user',t:'Meine Schwester mag Pflaumen.'},{role:'assistant',t:'Ich selbst mag Kirschen.'})""")
        _,calls=h.submit('Was liebe ich besonders?', 'Mandarinen.')
        assert len(calls)==1 and 'Mandarinen' in str(calls[0][0]['context']['personalMemory'])
        assert all(word not in str(calls) for word in ('Pflaumen','Kirschen','Pauke'))
        print('394: mixed routes, scene, creative reply, chronological correction, local tasks, restart, refusal and model retry OK (intercepted)',flush=True)
    finally:
        h.browser.close()

def budgets394(path):
    # Expose existing functions only in this isolated test document.
    app=src.replace('return {measure383,history383','return {situated,measure383,history383').replace(
        'return {intent,score,select,songRows','return {sequence,intent,score,select,songRows').replace(
        'return {editTarget,creativeSelectTool','window.r394={Context211,Context216,ExperienceTransfer296};return {editTarget,creativeSelectTool')
    h.boot(path,app)
    try:
        # Legacy profile, a mixture of dated and unlabelled rows and a second project.
        h.ev("""async()=>{
          const turns=Array.from({length:5600},(_,i)=>({role:i%2?'assistant':'user',t:'Station '+i}));
          turns[502].t='Wir verzieren das Windrad.';
          turns[504].t='Jana steigt in die Seilbahn.';
          turns[506].project=turns[507].project='other';
          turns[506].t='Windrad';
          turns[508].t='Hinter der Lücke';
          turns[5599].t='Vor dem Tunnel halten wir an.';
          turns[5599].cognition={route:'Gespräch'};
          T.rows.splice(0,T.rows.length,...turns);
          await T.Storage.put('memory',{id:'chat',value:{turns}});
        }""")
    finally:
        h.browser.close()
    h.boot(path,app)
    try:
        initial=len(h.posts)
        result=h.ev("""()=>{
          const {sequence}=r394.Context216, t='Was geschah nach unserem Windrad?';
          const rows=T.rows, pick=turns=>sequence({turns},t,'legacy');
          const forward=pick(rows),back=sequence({turns:rows},'Was geschah vor unserem Windrad?','legacy');
          const blocked=[{withdrawn:true},{cognition:{scope:'once'}},{cognition:{privateContext:true}},{requestId:'other'}]
             .map(flags=>pick(rows.slice(502,506).map((r,i)=>i===3?{...r,...flags}:r)).items.length);
          const recent=turns=>T.Dialogue71.context({turns},'Wie geht es hier weiter?','legacy').recent;
          const tail=rows.slice(-4);
          const bridge=recent([...tail,...['studio:game','development'].flatMap((kind,i)=>[
            {role:'user',t:'Auftrag '+i,kind},{role:'assistant',kind,t:'Internes Ergebnis',cognition:{route:i?'Werkzeugbau':'Studio'}}])]);
          const lengths=[1199,1200,1201,2600].map(n=>recent([...tail,
            {role:'user',t:'Na und?'},{role:'assistant',t:'a'.repeat(n-4)+'ENDE',cognition:{route:'Fachauftrag',dialogueReply:true}}]));
          return {n:rows.length,forward,back,blocked,bridge,lengths};
        }""")
        assert result['n']==5600
        assert result['forward']['anchor']=='C503' and len(result['forward']['items'])==4 and 'Seilbahn' in str(result['forward'])
        assert [x.split()[0] for x in result['back']['items']]==['C499','C500','C501','C502','C503','C504']
        assert result['blocked']==[2]*4,result['blocked']
        assert len(result['bridge'])==4 and 'Tunnel' in str(result['bridge']) and 'Internes' not in str(result['bridge'])
        for window in result['lengths']:
            assert len(window)==6 and window[-1]['text'].endswith('ENDE') and len(window[-1]['text'])<=2400
        rules,packets=h.ev("""()=>{
          const rows=['change-on-stall','verify-expectations','learn-then-holdout','preserve-and-measure','evidence-first']
            .map(key=>({id:'local-'+key,key,principle:key+' '+'p'.repeat(140),sourceEvidence:'z'.repeat(1200)}));
          const select=q=>r394.ExperienceTransfer296.situated(q,rows).map(x=>x.key);
          const selections=['Unser Testpilot tanzt beim Regressionstest.','Überarbeite die Anzeige.',
             'Der Fehler tritt immer wieder auf.','Prüfe mit unabhängigen Gegenproben.'].map(select);
          const history=Array.from({length:36},(_,i)=>({role:i%2?'assistant':'user',text:'Turn '+i+' '+'a'.repeat(460)}));
          function run(p,n,stage,profile211='conversation'){
            const context={profile211,history,transferPrinciples296:rows,userRules:['u'.repeat(942)],selfKnowledge:{x:'s'.repeat(589)},
              callableTools:[{id:'Karte',name:'Karte',description:'k'.repeat(860)}]};
            const obj={context,currentUserMessage:'Karte '+'z'.repeat(509)};
            const r=r394.Context211.prepare('Y'.repeat(n),JSON.stringify(obj),p,700,stage);
            const c=JSON.parse(r.user).context;
            return [r.chars,r.limit,r.sources219.historyInput,r.sources219.historyCount,c.history?.map(x=>x.text.slice(0,7)),
              r.parts.transferPrinciples296||0,r.omitted,r.user.includes('sourceEvidence')];
          }
          return [selections,[run('groq',11676,0),run('or',12165,0),run('gemini',11676,0),run('groq',4680,1,'recall'),run('groq',4087,2)]];
        }""")
        assert rules==[[],['preserve-and-measure'],['change-on-stall','evidence-first'],['learn-then-holdout']],rules
        for size,limit,total,count,items,hints,omitted,raw in packets:
            assert size<=limit and total==36 and 2<=count<36 and not count%2 and hints<=1500 and not raw,packets
            assert items==[('Turn '+str(i)+' ')[:7] for i in range(36-count,36)] and 'history (Budgetauswahl)' in omitted,items
        assert packets[0][3]<packets[2][3] and packets[2][5]>0 and len(h.posts)==initial
        print('394: 5600 rows after restart, boundaries, interruptions, relevance and paired provider histories OK', [x[3] for x in packets],flush=True)
    finally:
        h.browser.close()

def schluesselloch397(path):
    """Check adapter bytes, typed evidence and the refusal path using a temporary profile."""
    app=src.replace('MainMenu80.mount();','window.sl397={Router,Context211,FidorlaTaskMemory304};MainMenu80.mount();')
    h.boot(path,app)
    try:
        wires=[]
        h.page.on('request',lambda r:wires.append(r.post_data_buffer) if r.method=='POST' else None)
        ask="""async data=>{
          try{await sl397.Router.ask('Prüfe nur die gegebenen Werte.',JSON.stringify(data),1300,
            {json:false,auditBounded:true,qualityAux:true,isolated:true,maxPosts:3,signal:new AbortController().signal})}
          catch(e){if(!e.connection)throw e}
          return (await T.Storage.get('memory','core210:routerLog')).value.at(-1);
        }"""
        h.queue[:]=[413]
        fixed={'source':'Farbstoff 🌱 '*3000,'request':'Messreihe lesen'}
        failed=h.ev(ask,fixed)
        assert failed['posts']==len(wires)==1 and failed['state']=='fehlgeschlagen' and not h.queue
        assert json.loads(json.loads(wires[0])['messages'][-1]['content'])==fixed
        assert failed['attempts211'][0]['unknownFormat'] and failed['attempts211'][0]['wireBytes']==len(wires[0])
        h.queue[:]=[413,dict(choices=[dict(message=dict(content='OK'),finish_reason='stop')],
          usage=dict(prompt_tokens=351,completion_tokens=8,total_tokens=359,completion_tokens_details=dict(reasoning_tokens=2)))]
        records=[{'Daten zur Luftfeuchtigkeit':{'Nummer':i,'Werte':[None,False,'ä ⚓']}} for i in range(24)]
        original={'task':'Proben zuordnen','orderPlan':{'kind':'inspection'},'orderProgress':[{'done':True}],
          'observations':[{'id':'synthetic','result':records}],'lookup397':True,
          'catalog':[dict(id='host:text',methods=['count'],contracts={'count':{'input':'text','output':'Zahl'}}),
                     dict(id='host:memory',methods=['search'],contracts={'search':{'input':'query'}})]}
        success=h.ev(ask,original)
        attempts=success['attempts211']
        assert len(wires)==3 and len(attempts)==2 and not h.queue and success['state']=='erfolgreich'
        assert len(wires[2])<len(wires[1]) and attempts[1]['stage']>attempts[0]['stage']
        for body,log in zip(wires[1:],attempts):
            payload=json.loads(json.loads(body)['messages'][-1]['content'])
            view=payload['observations'][0]['result']
            assert payload['task']==original['task'] and payload['observations'][0]['id']=='synthetic'
            assert [dict(zip(view['columns'],values)) for values in view['rows']]==records
            assert log['wireBytes']==len(body) and log['wireChars']==len(body.decode().encode('utf-16-le'))//2
        assert [attempts[1][key] for key in ('inputTokens','outputTokens','reasoningTokens')]==[351,8,2]
        controls=h.ev("""async()=>{
          const p='legacy',id=crypto.randomUUID(),requestId=crypto.randomUUID(),receipt={id:crypto.randomUUID(),
            chatRequestId:requestId,toolId:'host:memory',method:'search',share:'Einzelfreigabe'};
          const state='nicht abgeschlossen',u={project:p,role:'user',requestId,t:'Lies die Werte.'},
           a={project:p,role:'assistant',requestId,cognition:{requestId,orderId:id,orderState:state,executions:[receipt]}};
          const order={id,state,task:u.t,resumes:0,observations:[{...receipt,result:'Wert 43'}],receipts:[receipt]};
          await T.Storage.put('memory',{id:'order230:'+p+':'+id,value:order});
          const hits=async(text,project=p)=>!!(await sl397.FidorlaTaskMemory304.buildIntent(text,project,a,[u,a]))?.chain;
          const out=[];
          for(const q of ['Setzen wir dort fort.','Mach bitte weiter.','Na dann weiter, Leuchtturm! 🎯','Weiter?','Bitte nicht weiter.','Weiter! 🛑','Weiter mit einer anderen Aufgabe.'])out.push(await hits(q));
          out.push(await hits('Weiter!','other'));
          a.cognition.cancelled=true;out.push(await hits('Weiter!'));
          a.cognition.cancelled=false;u.withdrawn=true;out.push(await hits('Weiter!'));
          return out;
        }""")
        assert controls==[True]*3+[False]*7,controls
        assert len(wires)==3
        print('397: exact HTTP bytes, lossless rows, 413 adaptation, token telemetry and bound continuation controls OK')
    finally:
        h.browser.close()

with sync_playwright() as pw:
    h.pw=pw
    for test in (reflection_receipts,recall_transfer,inspect_draft,method_names,migration,mismatch,intent391,source391,binding390,refinement390,choices390,receipts390,open_work,stream_resume,anchor_conflicts,dependent_repair,review_recovery,protocol_recovery,patch_blocks,patches,revise,sections,resume,intent,limits,dispatch,build,decline,wrong_result,chat_reference,local_repair,adaptive_read,independent_checks,planning_recovery,method_continuation,bound_data,catalog_selection,single_local,retained_anchor390,persistent_conflict,orchestra392,links392,stage392,reuse392,build392,thread393,kompass396,paused393,conversation394,budgets394,schluesselloch397):
        with tempfile.TemporaryDirectory() as path:
            test(path)
    assert not h.errors,h.errors
