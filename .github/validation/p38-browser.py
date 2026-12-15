"""P38. Run at the repository root. Actual Chromium / IndexedDB, simulated provider."""
import importlib.util
import json
import subprocess
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

spec=importlib.util.spec_from_file_location('browser',Path(__file__).with_name('p34-browser.py'))
h=importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
old='8e354c43feee432f811831f2b2af901b02cef4e8'
src=Path('index.html').read_text()
assertion='Ich habe es dauerhaft gespeichert.'

def read(key):
    return h.ev("async id=>(await T.Storage.get('memory',id))?.value",key)
def entries():
    return (read('knowledge:v1') or {}).get('entries',[])
def checked(q,answer=None,approval=None):
    return h.submit(q,*([answer] if answer else []),approve=[] if approval is None else [approval])
def compare(pw,before):
    with tempfile.TemporaryDirectory() as path:
        h.pw=pw
        h.boot(path,subprocess.check_output(['git','show',old+':index.html']).decode() if before else src)
        start=len(h.posts)
        test,_=checked('speichertest',assertion if before else None)
        assert ('IndexedDB-Rücklesen: OK' in test['t'])!=before
        if before:
            assert h.posts[-1][0]['context']['profile211']=='extended'
        else:
            assert test['t'].count(': OK')==7
        first,_=checked('Merke dir bitte, dass ich Zedernholz liebe.',assertion if before else None,None if before else True)
        if before:assert assertion in first['t']
        second,_=checked('Bitte speichere meine Lieblingsfarbe Aquamarin.',assertion if before else None,None if before else True)
        where,_=checked('Wo hast du das gespeichert?',assertion if before else None)
        reflection,_=checked('Was hast du selbst gemacht?')
        auto,_=checked('Ich mag Gletschertee.',assertion,None if before else True)
        repeat,_=checked('Kannst du dir das merken?')
        stored=entries()
        count=len(h.posts)-start
        tokens=sum(v['tokens'] for x in read('chat')['turns'] for v in x.get('cognition',{}).get('models',{}).values())
        print('before' if before else 'after',count,'POSTs',tokens,'fixture tokens',len(stored),'entries')
        assert len(stored)==(0 if before else 3)
        assert tokens==17*count and count==(5 if before else 1)
        if not before:
            assert stored[1]['id'] in where['t'] and stored[1]['id'] in reflection['t']
            assert stored[2]['requestId']==auto['requestId'] and stored[2]['id'] in repeat['t']
            assert stored[2]['origin']=='Eigener Vorschlag' and stored[2]['text']=='Ich mag Gletschertee.'
            assert 'bereits vorhanden' in repeat['t']
            assert not h.ev("async()=>(await T.Storage.all('memory')).some(r=>r.id.startsWith('toolkv:qa74:'))")
        checked('Ich mag eine sternförmige Laterne.', 'Das ist eine gute Idee.')
        checked('speichertest v74')
        _,calls=h.submit('Schreibe daraus ein Gedicht.', 'Stern und Laterne leuchten so gern.')
        history=calls[0][0].get('history',[])
        print('Dialogue -> QA -> creative: history',len(history))
        assert ('sternförmige Laterne' in str(history))!=before
        assert 'qa74:' not in str(history)
        assert not h.errors,h.errors
        h.browser.close()

with sync_playwright() as pw,tempfile.TemporaryDirectory() as path:
    compare(pw,True)
    compare(pw,False)
    h.boot(path,src)
    checked('Ich mag eine sternförmige Laterne.', 'Das ist eine gute Idee.')
    checked('Kannst du dir das merken?',approval=True)
    assert entries()[0]['text']=='Ich mag eine sternförmige Laterne.'
    _,calls=h.submit('Schreibe daraus ein Gedicht.', 'Stern und Laterne leuchten so gern.')
    assert 'sternförmige Laterne' in str(calls[0][0]['history'])
    print('Dialogue -> write -> creative OK')
    checked('Merke dir bitte, dass ich Bernsteinglas sammle.',approval=False)
    assert len(entries())==1
    row,_=checked('Wo hast du das gespeichert?')
    assert 'nicht freigegeben' in row['t']
    checked('Ich liebe Korbflechten.',assertion,False)
    assert len(entries())==1
    row,_=checked('Wie geht es dir?',assertion)
    assert assertion not in row['t']
    checked('Bitte speichere meine Lieblingsfarbe Malachit.',approval=True)
    key=entries()[-1]['id']
    h.browser.close()
    h.boot(path,src)
    row,_=checked('Wo hast du das gespeichert?')
    assert key in row['t']
    _,calls=checked('Was ist meine Lieblingsfarbe?', 'Malachit.')
    assert 'Malachit' in str(calls[0][0]['context']['personalMemory'])
    print('Refusal, restart, personal recall OK')
    checked('Merke dir bitte, dass ich Pastellkreide bevorzuge.',approval=True)
    h.page.get_by_role('button',name='Rückgängig · Persönliche Vorlieben').last.click()
    h.wait("T.Storage.get('memory','knowledge:v1').then(r=>r.value.entries.length===2)")
    row,_=checked('Hast du das gespeichert?')
    assert 'nicht mehr' in row['t']
    assert not h.errors,h.errors
    print('Changed state after undo OK')
    checked('Kannst du Dateien speichern?', 'Dafür gibt es verschiedene Funktionen.')
    assert len(entries())==2
    plan=dict(intent='CHAT',answer=assertion,memories=[dict(category='Projekt-Details',text='Die Datenbank heißt Nebelwal.')])
    response=dict(choices=[dict(message=dict(content=json.dumps(plan)),finish_reason='stop')],usage=dict(total_tokens=17))
    row,calls=checked('Für das Projekt heißt die Datenbank Nebelwal.',response,True)
    assert len(calls)==1 and entries()[-1]['origin']=='Modellvorschlag'
    marker=entries()[-1]['id']
    assert marker in row['t'] and assertion not in row['t']
    report,calls=checked('Was hast du gemacht?')
    assert marker in report['t'] and not calls and '17 gemeldete Tokens' in report['t']
    data,calls=checked('Was hast du gespeichert?')
    assert not calls and 'Nebelwal' in data['localDisplay'] and 'Nebelwal' not in data['t']
    assert 'Nebelwal' in h.loc('#messages .ai').last.inner_text()
    print('Structured proposal, consent, reflection and local readback OK')
    checked('Kannst du dir merken, dass ich Lavendel liebe?',approval=True)
    data,_=checked('Lies das bitte zurück.')
    assert data['localDisplay'].endswith('ich Lavendel liebe')
    checked('Merke dir dauerhaft: Erhalte die ursprüngliche Reihenfolge.')
    data,_=checked('Wo hast du das gespeichert?')
    assert 'development74:ledger' in data['t']
    print('Natural request and explicit rule OK')
    h.browser.close()
