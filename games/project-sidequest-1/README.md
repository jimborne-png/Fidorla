## End-to-End-Selbsttest 1: Project Sidequest

Dieses PR fügt einen eigenständigen, mobilen 2D-Side-Scroller als reproduzierbaren Praxisfall für Fidorlas Spiele-Studio hinzu.

### Umfang
- Touch-Steuerung: links, rechts, springen, ducken; zusätzlich Tastatursteuerung.
- Side-Scrolling-Level mit Plattformen, Abgründen, Stachelfallen und Zielbereich.
- Patrouillierende Gegner; Treffer durch Aufspringen.
- Münzen und Kristalle als Sammelobjekte.
- Fünf wirksame Upgrade-Typen: Sprungkraft, Tempo, Rüstung, Magnet und Doppelsprung.
- HUD, Pause, Respawn/Checkpoints und Neustart.
- Integrierte lokale Logiktests (Kollision, Clamp, Upgrade-Daten, Levelobjekte, Zielposition).

### Akzeptanzkriterien für Fidorlas eigentlichen E2E-Lauf
1. Spielidee aus natürlicher Sprache erfassen und als vollständigen Spielentwurf erzeugen.
2. HTML/JavaScript/CSS-Artefakt im Spiele-Studio speichern.
3. Gespeichertes Werk über seine echte ID erneut laden.
4. Spiel im Studio starten und Eingaben auf Touch sowie Tastatur verarbeiten.
5. Sprung, Ducken, Plattformkollisionen, Gegnerkontakt und Sammelobjekte praktisch prüfen.
6. Kristalle ausgeben; Upgrade-Werte müssen die Bewegung bzw. Trefferpunkte nachweislich ändern.
7. Neustart und gespeicherten Entwurf erneut öffnen.
8. Ergebnisse mit RequestIDs, Werk-ID, Testfällen und tatsächlichen Beobachtungen protokollieren.

### Status / Beweisgrenze
Der HTML-Prototyp und seine eingebauten deterministischen Logiktests sind implementiert. Die Tests laufen beim Laden im Browser und können über „Selbsttest anzeigen“ eingesehen werden. Eine echte Browserausführung, Touch-Regression, Speicherung im Fidorla-Spiele-Studio oder ein Fidorla-eigener Erstellungszyklus wurde durch dieses PR nicht ausgeführt und wird daher nicht als bestanden behauptet.
