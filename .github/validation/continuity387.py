"""Chromium + persistent IndexedDB, generated histories, intercepted provider responses."""
import importlib.util
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

spec=importlib.util.spec_from_file_location('browser',Path(__file__).with_name('p34-browser.py'))
h=importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
app=Path('index.html').read_text().replace('return {editTarget,creativeSelectTool',
 'window.lab={Context211,Host220,Education270,Recall268,Context216,Device,Router,Chain222,Profile227,Core210};return {editTarget,creativeSelectTool')

def seed(rows):
    h.ev("""async rows=>{
      T.rows.splice(0,T.rows.length,...rows);
      await T.Storage.put('memory',{id:'chat',value:{turns:rows}});
    }""",rows)

def history(n):
    return [dict(project='legacy',role='user' if i%2 else 'assistant',t=f'Archiv Nummer {i}.') for i in range(1,n+1)]

def page(q,first,last):
    row,calls=h.submit(q)
    text=row.get('localDisplay',row['t'])
    assert not calls and 'host:memory/chat_read' in text,(q,text[:250],str(calls)[:160])
    e=row['cognition']['executions'][-1]
    assert e['page']['ids']==list(range(first,last+1)),e
    assert e['id'] in text and all(f'Archiv Nummer {i}.' in text for i in range(first,last+1)),text[:350]
    return e

def controls():
    small=h.ev("""()=>{
      const tools=lab.Host220.catalog([]),work={currentUserMessage:'Welche Methode liest einen Chatbeitrag C9?',context:{profile211:'conversation',callableTools:tools}};
      return [0,1,2].map(n=>JSON.parse(lab.Context211.prepare('System',JSON.stringify(work),'groq',1024,n).user).context.callableTools)
    }""")
    for entries in small:
        assert any(e['id']=='host:memory' and 'chat_read' in e['methods'] for e in entries),entries
    assert 'chat_read' in small[0][0]['contracts'],small
    row,calls=h.submit('Hallo!','Hallo zurück!')
    assert not calls[0][0]['context'].get('callableTools')
    seed(history(24))
    page('Lies C6–C9.',6,9)
    row,calls=h.submit('Speichere diese Methode.',approve=[False])
    assert not calls and 'Keine Methodenerfahrung' in row.get('localDisplay',row['t'])
    assert not h.ev("async()=>(await lab.Education270.read('legacy')).practice.some(x=>x.source?.receiptId)")
    page('Zeige mir C11 bis C13.',11,13)
    h.ev("()=>{T.rows.at(-1).cognition.executions[0].page.nextId=22}")
    row,calls=h.submit('Die nächsten drei.')
    assert not calls and not row['cognition'].get('executions') and 'nicht eindeutig' in row['t'],row
    print('PASS 7/9/17 compact real register across three budgets, no greeting catalog, denied learning, invalid cursor refused')

def compatibility():
    import json
    pattern='https://api.groq.com/**'
    options=[]
    def handler(route):
        if route.request.method!='POST':return route.fallback()
        data=route.request.post_data_json
        options.append(('max_tokens' in data,'max_completion_tokens' in data))
        headers={'Access-Control-Allow-Origin':'*'}
        if options[-1][0]:
            return route.fulfill(status=400,headers=headers,json={'error':{'message':'unsupported max_tokens use max_completion_tokens instead'}})
        route.fulfill(headers=headers,json={'choices':[{'message':{'content':'Antwort'},'finish_reason':'stop'}]})
    h.page.route(pattern,handler)
    try:
        for i in range(2):
            h.ev("""async()=>lab.Router.ask('Antwort',JSON.stringify({currentUserMessage:'Welche Farbe hatte die Fähre?',context:{profile211:'conversation'}}),780,
            {signal:new AbortController().signal,dialogue:true,conversationOnly:true,auditBounded:true,maxPosts:3,json:false})""")
        assert options==[(True,False),(False,True),(False,True)],options
    finally:
        h.page.unroute(pattern,handler)
    print('PASS 18 successful HTTP 400 parameter correction reused within model and budget')

def pages(path):
    seed(history(5700))
    one=page('Kannst du mir C19 bis C26 zeigen?',19,26)
    assert one['page']['nextId']==27
    h.browser.close()
    h.boot(path,app)
    two=page('Und die nächsten acht bitte.',27,34)
    assert one['id']!=two['id']
    page('Noch vier weitere Einträge.',35,38)
    page('Die folgenden fünf Chatbeiträge nach C200.',201,205)
    prior=page('Gib mir C5691 im Wortlaut.',5691,5691)
    ref=h.ev("""()=>T.CognitiveEngine.previousExecution('Welche Methode hat gerade C5691 gelesen?',T.rows,'legacy',T.CognitiveEngine.begin('legacy'))""")
    assert ref['id']==prior['id'] and 'Archiv Nummer' not in str(ref)
    row,calls=h.submit('Welche Methode?','Der Host hat einen Leseaufruf bestätigt.')
    assert calls and 'chat_read' in str(calls) and 'Archiv Nummer' not in str(calls),str(calls)[:550]
    page('Zwei weitere Einträge bitte.',5692,5693)
    print('PASS 4/5/6/7/11/13 actual host, stable references, next pages across restart, local payload stays private')
    assert h.ev("""()=>['C17 ist ein Bahnhof','Mal sehen','Die nächsten drei Aufgaben','Lösche C5','Lies C6 und analysiere die Sprache','Weiter'].every(q=>!lab.Recall268.pageSpec(q,T.rows,'legacy'))""")
    rows=history(30)
    for i in (10,12): rows[i]['t']='Wann kam das Kometenlicht?'
    rows[11]['t']='Bitte entsperre den Tresor.'
    rows[13]['t']='Pünktlich zum Sonnenaufgang.'
    seed(rows)
    hits=h.ev("""()=>lab.Recall268.select({turns:T.rows},'legacy','Kometenlicht').records.map(x=>x.id)""")
    assert hits==[13,14],hits
    row,calls=h.submit('Liste die letzten drei Chatbeiträge.')
    assert not calls and 'Archiv Nummer 28.' in row['t'] and 'Archiv Nummer 27.' not in row['t'],row['t'][:210]
    print('PASS chronological vs topical search and retry')


def transferred_call():
    # Simulate the planner only. Derive action from the delivered hint,
    # reference from the new request and answer from actual host evidence.
    import json,re
    packets=[]
    def planner(route):
        if route.request.method!='POST':return route.fallback()
        packet=json.loads(route.request.post_data_json['messages'][-1]['content'])
        packets.append(packet)
        hints=packet.get('practice270',[])
        obs=packet.get('observations',[])
        if obs:
            actual=obs[-1]
            response=dict(action='finish',evidenceIds=[actual['id']],answer=actual['result']['records'][0]['text'])
        elif hints:
            ref=int(re.search(r'C(\d+)',packet['task'])[1])
            response=dict(action='call',toolId=hints[0]['toolId'],method=hints[0]['method'],input=dict(id=ref,limit=1))
        else:
            response=dict(action='missing',answer='Keine passende Methodenerfahrung vorhanden.')
        route.fulfill(headers={'Access-Control-Allow-Origin':'*'},json={'choices':[{'message':{'content':json.dumps(response)},'finish_reason':'stop'}]})
    pattern='https://api.groq.com/**'
    h.page.route(pattern,planner)
    try:
        row,calls=h.submit('Werkzeugkette: Lies aus dem gespeicherten Chatverlauf den Originalbeitrag C41.',approve=[True])
        assert len(packets)==2 and len(row['cognition']['executions'])==1,(row['t'][:260],str(packets)[:260])
        assert 'host:memory/chat_read' in row['cognition']['applied'],row['cognition']
        assert 'Archiv Nummer 41.' in row.get('localDisplay',row['t'])
        assert 'Archiv Nummer 5.' not in str(packets)
        page('Und die folgenden zwei bitte.',42,43)
        print('PASS 8/9 simulated planner used delivered hint, real confirmed read, chain to local pagination')
    finally:
        h.page.unroute(pattern,planner)

def experience(path):
    seed(history(60))
    target='Zum Chatbeitrag C47?'
    assert not h.ev("q=>lab.Education270.practiceContext(q,'legacy')",target)
    e=page('Lies C5 bis C8',5,8)
    row,calls=h.submit('Merke dir diese Vorgehensweise für ähnliche Aufgaben.',approve=[True])
    assert not calls and 'zurückgelesen' in row.get('localDisplay',row['t']),row
    h.browser.close()
    h.boot(path,app)
    lesson=h.ev("async()=>(await lab.Education270.read('legacy')).practice[0]")
    assert lesson['source']['receiptId']==e['id'] and 'Archiv Nummer' not in str(lesson),lesson
    assert not h.ev("()=>lab.Education270.practiceContext('Finde eine Farbe für die Kuppel','legacy')")
    assert not h.ev("q=>lab.Education270.practiceContext(q,'neu')",target)
    # Independent host execution with a different target from the learning example.
    check=h.ev("""async q=>{
       const [hint]=await lab.Education270.practiceContext(q,'legacy');
       if(!hint)throw Error('Missing conditional suggestion');
       const r=await lab.Host220.invoke(hint.toolId,hint.method,{id:47,limit:1},new AbortController().signal,'legacy');
       return r.result.records.map(x=>[x.id,x.text])
    }""",target)
    assert check==[[47,'Archiv Nummer 47.']],check
    row,calls=h.submit(target,'Eine registrierte Lesemethode ist verfügbar.')
    assert calls and 'practice270' in str(calls) and 'chat_read' in str(calls),str(calls)[:660]
    assert 'Archiv Nummer 5.' not in str(calls)
    transferred_call()
    h.ev("""async()=>{const r=await T.Storage.get('memory','chat');r.value.turns[4].withdrawn=true;await T.Storage.put('memory',r)}""")
    assert not h.ev("q=>lab.Education270.practiceContext(q,'legacy')",target)
    print('PASS 8/9 explicit method consent, persisted hint, new lookup and negative controls, withdrawn source invalidates suggestion')


def safeguards(path):
    assert h.ev("lab.Device.get('tone')")=='Herzlich & locker'
    for tone in ['Kreativ & verspielt','Sachlich & präzise','Herzlich & locker']:
        assert h.ev("async t=>{await lab.Device.set('tone',t);return lab.Device.get('tone')}",tone)==tone
    rows=history(14)
    for i,attr in enumerate([{'scope':'once'},{'cancelled':True},{'localDisplay':True},{'stalled':True},{'localRecall':True}]):
        rows[i*2+1]['cognition']=attr
    rows[10]['withdrawn']=True
    rows[12]['project']=rows[13]['project']='another'
    seed(rows)
    check=h.ev("""async()=>{
      const c={turns:T.rows},p='legacy',signal=new AbortController().signal;
      return [lab.Core210.history(c,p,'Archiv'),
       lab.Education270.recent275(T.rows,p),T.Dialogue71.context(c,'Archiv',p).recent,
       lab.Recall268.select(c,p,'Archiv').records,
       lab.Recall268.read(c,p,1,8).records,lab.Recall268.read(c,p,9,6).records,
       await lab.Recall268.reply('Zeige die letzten 14 Beiträge.',p,signal)];
    }""")
    assert all(not x for x in check[:-1]) and 'Archiv Nummer' not in check[-1],check
    seed([dict(project='legacy',role='user',t='Wir stehen vor einem Observatorium.'),
          dict(project='legacy',role='assistant',t='Die Tür quietscht. Wohin schaust du?',cognition=dict(route='Gespräch'))])
    rejected={'choices':[{'finish_reason':'content_filter','message':{'content':''}}]}
    row,calls=h.submit('Welche Kulisse siehst du?',rejected)
    assert len(calls)==1 and row['cognition'].get('declined'),row
    row,calls=h.submit('Zum Himmel natürlich.','Die Sterne funkeln.')
    assert len(calls)==1 and 'Observatorium' in str(calls) and 'Kulisse' not in str(calls),str(calls)[:480]
    row,calls=h.submit('Durch das Teleskop.',503,'Ein kleiner Komet erscheint.')
    assert len(calls)==2 and calls[0][2]!=calls[1][2],str(calls)[:460]
    for packet,_,_ in calls:
        assert 'Sterne funkeln' in str(packet) and 'Kulisse' not in str(packet),packet
    print('PASS 1/2/10/11/12/15 privacy, fresh tone, real route and model switch with simulated HTTP 503 and content refusal')
    row,calls=h.submit('Wie würdest du es umschreiben?','Am Nachthimmel leuchtet ein Komet.')
    assert calls and 'kleiner Komet' in str(calls[0]),str(calls)[:280]
    print('PASS 3 last answer retained')
    for genre in ['romantisches Kammerspiel für Erwachsene','Monsterkomödie mit schwarzem Humor','Panzerstrategie und Survival-Horror','Märchen für Vorschulkinder']:
        seed([])
        q='Wie findest du das Genre '+genre+'?'
        row,calls=h.submit(q,'Wir können über die Figuren sprechen.')
        assert calls and q in str(calls[0]) and 'Wir können' in row['t'],(q,row['t'][:180])
    print('PASS 14/16 independent genre prompts reach model untouched, content quality untested')
    h.ev("""async()=>T.Storage.put('memory',{id:'device:settings',value:{tone:'Kreativ, offen & verspielt'}})""")
    h.browser.close()
    h.boot(path,app)
    assert h.ev("lab.Device.get('tone')")=='Kreativ, offen & verspielt'
    print('PASS legacy tone reloaded')

def transport():
    def ask(*answers):
        h.queue[:]=answers
        before=len(h.posts)
        h.ev("""async()=>{
          const payload={currentUserMessage:'Welche Farbe hatte die Fähre?',context:{profile211:'conversation',
           history:Array.from({length:16},(_,i)=>({role:i%2?'assistant':'user',text:'Fähre '+i+' '+String(i).repeat(970)})),
           userRules:['Bordbuch beachten'],selfKnowledge:{subject:'Fidorla'}}};
          await lab.Router.ask('Antwort',JSON.stringify(payload),860,{signal:new AbortController().signal,dialogue:true,conversationOnly:true,auditBounded:true,maxPosts:3,json:false})
        }""")
        return h.posts[before:]
    first=ask(413,'Violett.')
    second=ask('Violett.')
    assert len(first)==2 and len(second)==1 and first[0][2]==second[0][2],(len(first),len(second))
    sizes=list(map(lambda p:len(str(p[0])),first+second))
    assert sizes[0]>sizes[1]==sizes[2],sizes
    for pkt,_,_ in first+second:
        assert 'Fähre 15' in str(pkt) and 'Bordbuch beachten' in str(pkt) and pkt['context']['selfKnowledge']['subject']=='Fidorla'
    print('PASS 18 repeat uses successful reduction after simulated HTTP 413, POSTs 2 then 1, packet lengths',sizes)

with sync_playwright() as pw, tempfile.TemporaryDirectory() as path:
    h.pw=pw
    h.boot(path,app)
    try:
        controls()
        pages(path)
        experience(path)
        safeguards(path)
        transport()
        compatibility()
        assert not h.errors,h.errors
    finally:
        h.browser.close()
