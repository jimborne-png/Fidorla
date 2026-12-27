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
    page('Gib mir C5691 im Wortlaut.',5691,5691)
    row,calls=h.submit('Welche Methode?','Der Host hat einen Leseaufruf bestätigt.')
    assert calls and 'chat_read' in str(calls) and 'Archiv Nummer' not in str(calls),str(calls)[:550]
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

with sync_playwright() as pw, tempfile.TemporaryDirectory() as path:
    h.pw=pw
    h.boot(path,app)
    try:
        pages(path)
        assert not h.errors,h.errors
    finally:
        h.browser.close()
