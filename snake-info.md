# Snake Game Design – Zusammenfassung

Dieses Dokument fasst die wichtigsten Erkenntnisse zur Gestaltung eines klassischen **Snake-Spiels** zusammen (Mechanik, Farbwahl und Kern-Features).

---

## 1. Wände: Durchgleiten vs. Sterben

Die Spielerschaft teilt sich je nach gewünschtem Spielgefühl in zwei Lager:

### Durch die Wände gleiten (Wrap-Around / Borderless)
Die Schlange verschwindet an einem Rand und taucht auf der gegenüberliegenden Seite wieder auf (Torus-Prinzip).
* **Vorteile:**
  * Flüssiger Spielfluss (*Flow-State*), weniger abrupte Tode durch kleine Eingabefehler am Rand.
  * Einsteigerfreundlicher und entspannter (*Casual Play*).
  * Ränder dienen als Abkürzungen und Fluchtwege – ermöglicht längere Runden und höhere Scores.
* **Nachteile:**
  * Mögliche Orientierungsprobleme, wenn Kopf und Schwanz an gegenüberliegenden Rändern liegen.
  * Für Puristen oft zu verzeihend (weniger Nervenkitzel).

### An der Wand sterben (Feste Grenzen / Classic)
Eine Kollision mit dem äußeren Spielfeldrand beendet das Spiel sofort.
* **Vorteile:**
  * Klassisches Retro-/Nostalgie-Gefühl (wie bei frühen Nokia-Handys und Arcade-Versionen).
  * Höherer Anspruch, stärkere Spannung und präziseres Raummanagement nötig (Ecken als Gefahrenzonen).
  * Hohe Scores fühlen sich für kompetitive Spieler „verdienter“ an.
* **Nachteile:**
  * Höheres Frustpotenzial bei knappen Toden am Rand oder ungünstig gespawntem Futter in Ecken.

### Praxis-Fazit für Entwickler
Bekannte Titel wie **Nokia Snake II** (offenes Feld vs. Box/Labyrinthe) oder **Google Snake** (Borderless vs. Wall-Modi) lösen das über eine Auswahlmöglichkeit:
* **Standard/Classic:** Sterben an der Wand.
* **Optionaler Modus (Toggle):** „Keine Wände / Wrap-Around“ per Modulo-Berechnung – minimaler Code-Aufwand, deckt aber beide Spielertypen ab.

---

## 2. Farbgebung der Schlange

Entscheidend ist ein starker **Helligkeitskontrast** zum Hintergrund sowie ein **klar unterscheidbarer Kopf** (z. B. hellerer Farbton oder Augen), um bei hohem Tempo die Richtung sofort zu erkennen.

1. **Allrounder & barrierefrei (Empfehlung): Cyan / Kräftiges Blau**
   * Schlange in elektrischem Cyan oder sattem Blau auf dunklem Anthrazit (z. B. `#0D0D12` statt hartem `#000000`), kombiniert mit orangem oder magentafarbenem Futter.
   * Sehr augenschonend, hoher Kontrast und auch bei Rot-Grün-Schwäche problemlos erkennbar (wie z. B. bei Google Snake).
2. **Klassisch-Modern: Kräftiges Grün / Neon-Grün**
   * Neon-/Limettengrün auf dunklem Grund oder tiefes Waldgrün auf hellem Off-White/Cremegelb.
   * Sofortiger Wiedererkennungswert als „Snake“.
3. **Nokia-Retro-Look: Dunkle Pixel auf blassem LCD-Grün**
   * Dunkles Anthrazit/Tannengrün auf hellem Salbei-Grün für maximalen Nostalgie-Faktor.

---

## 3. Top 3 Must-Have-Features für klassisches Snake

1. **Präzise Steuerung mit Input-Buffer & 180°-Schutz**
   * Eine kleine **Eingabe-Warteschlange** (2–3 Tastenanschläge puffern), damit schnelle Richtungswechsel innerhalb eines Ticks (z. B. *Hoch → Links* für eine enge Kurve) nicht verschluckt werden.
   * Direkte 180°-Umkehr in den eigenen Körper blockieren, um versehentliche Sofort-Tode zu verhindern.
2. **Spannendes Fortschritts- & Highscore-System**
   * Mit jedem gefressenen Item wächst die Schlange und idealerweise steigt das Tempo leicht an (optional: zeitlich begrenzte Bonus-Früchte).
   * Dauerhaft sichtbarer aktueller Punktestand, **gespeicherter Highscore** und ein schneller **Restart** ohne Umwege.
3. **Klares Raster (Grid) & knackiges Feedback**
   * Gut erkennbares Spielfeldraster (z. B. dezentes Schachbrettmuster oder klare Segmentabstände), damit Abstände exakt abschätzbar sind.
   * Kurze, klare Sound-Effekte beim Fressen und beim Crash (inkl. Mute-Option) sowie eine Pause-Funktion.
