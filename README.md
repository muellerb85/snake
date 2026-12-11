# Snake (Python / Tkinter)

Ein klassisches, reaktionsschnelles **Snake-Spiel** in Python (nur Standardbibliothek: `tkinter`, `winsound`, `json`).

## Features

* **20 × 20 Grid** (`480 × 480 px` Canvas) im kontrastreichen, barrierefreien Design (Cyan-Schlange mit Blickrichtungs-Augen, oranges Futter auf dunklem Anthrazit-Schachbrett).
* **Zwei Wand-Modi:** *Classic* (Tod an der Wand, Standard) und *Wrap* (Durchgleiten an den Rändern) – direkt im UI oder per Taste `T` umschaltbar.
* **Input-Buffer & 180°-Schutz:** Bis zu 3 schnelle Richtungswechsel pro Tick werden sauber gepuffert (z. B. schnelle U-Kurven ohne Selbstkollision).
* **Progression & Highscore:** Tempo steigert sich schrittweise mit dem Score (`130 ms` bis min. `65 ms`); der Highscore wird lokal in `highscore.json` gespeichert.
* **Retro-Sound & Pause:** Kurze Soundeffekte beim Fressen/Game Over (inkl. Mute-Toggle) sowie Pause- und Schnell-Neustart-Funktion.

## Starten

Voraussetzung: Python 3 (inkl. `tkinter` aus der Standardbibliothek, keine externen Pakete nötig).

```bash
python main.py
```

### Steuerung
* **Pfeiltasten / WASD:** Steuern
* **P / Leertaste:** Pause / Fortsetzen
* **Enter / Leertaste:** Start / Neustart
* **T:** Modus wechseln (*Classic* ↔ *Wrap*)
* **M:** Ton An / Aus

## Tests ausführen

```bash
python -m unittest -v test_snake.py
```

## Projektdokumente
* [GEMINI.md](GEMINI.md) – Projektkontext & Vorgaben
* [snake-info.md](snake-info.md) – Design-Entscheidungen
* [snake-plan.md](snake-plan.md) – Schritt-für-Schritt-Bauplan
