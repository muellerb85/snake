# GEMINI.md – Snake-Projektkontext & Vorgaben

Dieses Repository enthält das Projekt für ein klassisches, reaktionsschnelles **Snake-Spiel**. Die Details und der ausführliche Bauplan liegen in [snake-info.md](snake-info.md) und [snake-plan.md](snake-plan.md).

---

## 1. Tech-Stack & Projektstruktur

* **Ziel-Stack:** HTML5 `<canvas>`, Vanilla JavaScript und CSS (ohne Build-Step direkt im Browser lauffähig; Logik bei Bedarf auf Python/`pygame` übertragbar).
* **Vorhandene Dokumente:**
  * [snake-info.md](snake-info.md) – Design-Entscheidungen (Wände, Farben, Top-3-Features)
  * [snake-plan.md](snake-plan.md) – Schritt-für-Schritt-Umsetzungsplan & Test-Checkliste
* **Geplante Implementierungsdateien:** `index.html`, `style.css`, `game.js`

---

## 2. Verbindliche Design- & Gameplay-Vorgaben

### Spielfeld & Architektur
* **Grid:** `20 × 20` Felder (bei `24 px` pro Feld = `480 × 480 px` Canvas).
* **Schlange:** Array aus `{ x, y }`-Koordinaten (`snake[0]` = Kopf).
* **Spielzustände (`gameState`):** `'start'`, `'playing'`, `'paused'`, `'gameover'`.
* **Futter:** Spawnt ausschließlich auf freien Feldern (nie auf Schlangen-Segmenten).

### Wände (Standard + Toggle)
* **Standard (`'classic'`):** Kollision mit dem Spielfeldrand beendet das Spiel.
* **Umschaltbare Option (`'wrap'`):** Durchgleiten per Modulo-Rechnung (`(coord + GRID_SIZE) % GRID_SIZE`).

### Farbgebung & Sichtbarkeit (Barrierefrei, hoher Kontrast)
* **Hintergrund:** Dunkles Anthrazit `#0D0D12` mit dezentem Schachbrett-Raster `#13131B`.
* **Schlangen-Körper:** Kräftiges Cyan `#00B8D4`.
* **Schlangen-Kopf:** Helleres Cyan `#40F0FF` mit zwei kleinen Augen in Blickrichtung (klar abgesetzt).
* **Futter:** Leuchtendes Orange `#FF6D00` (starker Helligkeitskontrast, funktioniert auch bei Rot-Grün-Schwäche).

### Top-3 Must-Have-Mechaniken
1. **Steuerung mit Input-Buffer & 180°-Schutz:**
   * Fester Tick-Loop (`tickMs`, z. B. Start `130 ms`, beschleunigt mit steigendem Score bis min. `65 ms`).
   * Tastatureingaben (Pfeiltasten / WASD) in einer `inputQueue` (max. 2–3 Züge) puffern.
   * Neue Eingaben immer gegen die **letzte geplante Richtung** prüfen; direkte 180°-Umkehr und Duplikate ignorieren.
2. **Progression & Highscore:**
   * Wachsen beim Fressen, leicht steigende Geschwindigkeit, Score-Anzeige, persistenter Highscore über `localStorage` sowie sofortiger Restart (`Enter`/`Leertaste`).
3. **Klares Feedback:**
   * Eindeutiges Grid-Design, Pause-Funktion (`P`/`Leertaste`), kurze Web-Audio-Sounds (`AudioContext`) für Fressen und Game Over inkl. Mute-Button.
   * *Wichtig bei Selbstkollision:* Wenn in diesem Tick **nicht** gefressen wird, gibt die wegziehende Schwanzspitze ihr Feld frei und darf nicht als Kollision zählen.

---

## 3. Umsetzungs-Reihenfolge & Abnahme-Tests

1. Grundgerüst (`index.html`, `style.css`, HUD, Modus-Toggle, Mute-Button)
2. Raster, Schlange (mit abgesetztem Kopf) und Futter zeichnen
3. Fester Game-Loop (Tick-System)
4. Steuerung mit `inputQueue` & 180°-Schutz
5. Wand-Logik (`classic` vs. `wrap`) & Selbst-Kollision
6. Futter-Logik, Wachstum, Score, `localStorage`-Highscore & Tempo-Steigerung
7. Overlays (`start`, `paused`, `gameover`), schneller Neustart & Web-Audio-Feedback

**Pflicht-Tests nach der Umsetzung:**
* Schnelle U-Kurve innerhalb eines Ticks (`Hoch` + `Links`) ohne Selbst-Kollision.
* Wechsel zwischen `classic` (Wandtod) und `wrap` (gegenüber auftauchen).
* Kein Futter-Spawn auf dem Schlangenkörper.
* Highscore bleibt nach Seiten-Reload erhalten.
* Verfolgen der eigenen Schwanzspitze im Kreis löst kein falsches Game Over aus.
