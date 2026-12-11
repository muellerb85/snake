# Projektplan: Einfaches Snake-Spiel

Dieser Plan beschreibt Schritt für Schritt, wie du ein schlichtes, aber sich „richtig gut“ anfühlendes Snake-Spiel programmierst – direkt basierend auf den Punkten aus [snake-info.md](snake-info.md).

---

## 1. Empfohlener Tech-Stack (einfach & ohne Setup)

* **HTML5 Canvas + Vanilla JavaScript + CSS** (3 kleine Dateien: `index.html`, `style.css`, `game.js`).
* **Vorteile:** Läuft direkt im Browser (kein Build-Tool, keine Installation), perfektes 2D-Raster, `localStorage` für den Highscore und **Web Audio API** für kurze Retro-Sounds ohne externe Audiodateien.
* *(Hinweis: Alle Logik-Schritte lassen sich 1:1 auch auf Python + `pygame` übertragen, falls du lieber Python nutzt.)*

---

## 2. Geplante Architektur & Datenmodell

Bevor du loslegst, stehen diese Grundbausteine fest:

* **Spielfeld (Grid):** z. B. `20 × 20` Felder (bei `24 px` pro Feld ergibt das ein `480 × 480 px` großes `<canvas>`).
* **Schlange:** Ein Array aus `{ x, y }`-Koordinaten (`snake[0]` ist der Kopf).
* **Bewegungsrichtung & Input-Buffer:**
  * Aktuelle Richtung `{ dx, dy }` (z. B. `{ dx: 1, dy: 0 }` für rechts).
  * `inputQueue`: Ein Array mit maximal 2–3 gepufferten Richtungswechseln.
* **Futter:** Eine Koordinate `{ x, y }`, die nur auf freien Feldern spawnt.
* **Modus-Umschalter:** `wallMode`: `'classic'` (Standard: Tod an der Wand) oder `'wrap'` (Durch die Wände gleiten).
* **Zustände (`gameState`):** `'start'`, `'playing'`, `'paused'`, `'gameover'`.
* **Score & Tempo:** `score`, `highScore` (via `localStorage`) und `tickMs` (z. B. Start bei `130 ms`, sinkt langsam bis minimal `65 ms`).

### Farbpalette (hoher Kontrast & barrierefrei)
* **Hintergrund:** Dunkles Anthrazit `#0D0D12` mit dezentem Schachbrett-Raster (`#13131B`)
* **Schlangen-Körper:** Kräftiges Cyan `#00B8D4`
* **Schlangen-Kopf:** Helleres Cyan `#40F0FF` + zwei kleine Augen (zeigt sofort die Blickrichtung)
* **Futter:** Leuchtendes Orange `#FF6D00` (klarer Kontrast, auch bei Rot-Grün-Schwäche)

---

## 3. Schritt-für-Schritt-Umsetzungsplan

### Schritt 1: Grundgerüst & UI-Layout aufbauen
* `index.html` anlegen mit:
  * HUD-Leiste oben: **Score**, **Highscore**
  * `<canvas>` für das Spielfeld
  * Kleine Steuerungsleiste: **Wand-Modus-Toggle** (*Classic* / *Durch Wände*), **Sound An/Aus**
* `style.css` für zentriertes, dunkles Layout und klare Typografie.

### Schritt 2: Raster, Schlange und Futter zeichnen
* Eine `draw()`-Funktion schreiben:
  1. Hintergrund & dezentes Schachbrett-Raster zeichnen.
  2. Futter als abgerundetes Quadrat oder Kreis zeichnen.
  3. Alle Segmente der Schlange zeichnen – `snake[0]` (Kopf) in hellerem Cyan mit kleinen Augen passend zur aktuellen Richtung.

### Schritt 3: Fester Game-Loop (Tick-System)
* Statt mit der Monitor-FPS zu bewegen, nutzt du einen festen Zeitschritt (`tickMs`):
  * Mit `requestAnimationFrame` prüfen, ob seit dem letzten Tick `tickMs` Millisekunden vergangen sind (oder `setTimeout`-Loop mit variablem `tickMs`).
* Pro Tick:
  1. Nächste Richtung aus dem `inputQueue` holen (falls vorhanden).
  2. Neue Kopfposition berechnen: `nextHead = { x: head.x + dx, y: head.y + dy }`.

### Schritt 4: Steuerung mit Input-Buffer & 180°-Schutz
* `keydown`-Listener für **Pfeiltasten / WASD** (und optional **Leertaste** für Pause/Restart).
* Bei Tastendruck:
  1. Vergleiche die gewünschte Richtung mit der **letzten geplanten Richtung** (letztes Element in `inputQueue`, sonst aktuelle Richtung).
  2. **180°-Schutz:** Ist die neue Richtung exakt entgegengesetzt (`newDx === -lastDx && newDy === -lastDy`) oder identisch, ignoriere sie.
  3. Sonst an `inputQueue` anhängen (solange `inputQueue.length < 3`).
* Dadurch funktionieren schnelle Doppelklicks in Kurven (*Hoch → Links*) zuverlässig, ohne dass sich die Schlange selbst umdreht.

### Schritt 5: Wand-Logik (Classic vs. Wrap) & Selbst-Kollision
* **Wand-Check vor dem Einfügen des neuen Kopfs:**
  * Wenn `wallMode === 'classic'`: Prüfen, ob `nextHead.x < 0 || nextHead.x >= GRID_SIZE || nextHead.y < 0 || nextHead.y >= GRID_SIZE` → **Game Over**.
  * Wenn `wallMode === 'wrap'`: Position per Modulo umbrechen:
    `nextHead.x = (nextHead.x + GRID_SIZE) % GRID_SIZE`
    `nextHead.y = (nextHead.y + GRID_SIZE) % GRID_SIZE`
* **Selbst-Kollision:** Prüfen, ob `nextHead` auf einem der Körpersegmente liegt.
  *(Kleiner Profi-Trick: Wenn in diesem Tick **nicht** gefressen wird, bewegt sich das allerletzte Schwanzsegment weg – es zählt also nicht als Kollision, falls der Kopf genau dorthin zieht.)*

### Schritt 6: Fressen, Wachstum, Score & Tempo
* `snake.unshift(nextHead)` fügt den neuen Kopf vorne an.
* Prüfen, ob `nextHead` auf dem Futter liegt:
  * **Ja:** `score += 1`, Highscore in `localStorage` aktualisieren, neues Futter auf einer freien Zelle spawnen, `tickMs` leicht verringern (z. B. `Math.max(65, 130 - score * 2)`), Fress-Sound abspielen. *(Schwanz bleibt dran → Schlange wächst).*
  * **Nein:** `snake.pop()` entfernt das letzte Segment → Schlange bewegt sich weiter.

### Schritt 7: Spielzustände, Feedback & Feinschliff
* **Overlays im Canvas:**
  * `'start'`: Kurze Erklärung („Taste drücken zum Starten“).
  * `'paused'`: „Pause“ (mit `P` oder `Leertaste` umschaltbar).
  * `'gameover'`: Endstand, Highscore-Hinweis und **sofortiger Restart** per `Enter` oder `Leertaste`.
* **Retro-Audio (optional, aber sehr wirkungsvoll):**
  * Mit der Browser-eigenen `AudioContext`-API zwei winzige Töne generieren: kurzer hoher Beep beim Fressen, tiefer abfallender Ton bei Game Over – komplett abschaltbar über den Mute-Button.

---

## 4. Test-Checkliste nach der Umsetzung

Wenn dein erster Prototyp läuft, teste gezielt diese 5 Fälle:
1. **Schnelle Kurve:** Fahre nach rechts und drücke innerhalb eines Ticks extrem schnell `Hoch` + `Links`. Die Schlange muss sauber eine U-Kurve fahren, statt in sich selbst zu crashen.
2. **Wand-Toggle:** Im *Classic*-Modus stirbt man am Rand; im *Wrap*-Modus taucht man exakt gegenüber wieder auf.
3. **Futter-Spawn:** Auch bei langer Schlange darf kein Apfel *auf* einem Schlangen-Segment erscheinen.
4. **Highscore:** Seite neu laden → der bisherige Rekord bleibt erhalten.
5. **Schwanzspitze:** In einen Kreis fahren und direkt hinter der eigenen Schwanzspitze herziehen darf keinen falschen Game Over auslösen.
