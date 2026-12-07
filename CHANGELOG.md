# Changelog

Alle für Nutzer sichtbaren Änderungen an HomeWake, neueste Version oben.

<!--
Regeln für die Pflege (E87):

- Jede für Nutzer sichtbare Änderung bekommt im selben Commit einen Eintrag unter
  „[Unveröffentlicht]“. Reines Aufräumen (refactor), Tests, CI und interne Werkzeuge nicht.
- Abschnitte in dieser Reihenfolge, leere weglassen:
    ### Breaking Changes  – Nutzer müssen etwas tun; immer mit „was zu tun ist“
    ### Neu               – neue Funktionen (feat)
    ### Geändert          – geändertes Verhalten oder geänderte Bedienung
    ### Behoben           – Fehlerbehebungen (fix)
    ### Entfernt          – weggefallene Funktionen oder Entities
- Ein Eintrag = ein Satz aus Sicht der Nutzer („Die Karte zeigt …“), kein Code-Detail, keine
  Personen-, Orts- oder Umgebungsdaten. Bei Bedarf Verweis auf die Entscheidung (E12).
- Beim Release: „[Unveröffentlicht]“ in „[X.Y.Z] – JJJJ-MM-TT“ umbenennen, darüber ein neues,
  leeres „[Unveröffentlicht]“ anlegen, Version in manifest.json, pyproject.toml und uv.lock
  setzen, Tag vX.Y.Z (Ablauf: README, „Release“).
- Versionsnummer: Breaking Change → erste Stelle (vor 1.0.0: zweite), sonst Neu → zweite
  Stelle, nur Behoben → dritte Stelle.
-->

## [Unveröffentlicht]

## [0.5.0] – 2026-12-07

### Breaking Changes

- HomeWake braucht jetzt Home Assistant 2026.12.0 oder neuer. Vor dem Update von HomeWake
  Home Assistant auf 2026.12.0 oder neuer aktualisieren (E108).

### Neu

- Jeder Raum hat die Tasten „Tag beginnen“ und „Tag beenden“, auch in der Karte: Sie ziehen den
  Wechsel zu Tag bzw. Nacht einmal pro Tag auf jetzt vor. Ist der Raum noch nicht geweckt, weckt
  „Tag beginnen“ ihn sofort mit Licht und Radio (E107).

### Behoben

- Beim Neustart von Home Assistant steht keine Warnung „Urlaubskalender … nicht lesbar“ mehr
  im Log, nur weil der Kalender noch nicht geladen war. HomeWake liest die Kalender nach dem
  Start noch einmal und warnt erst, wenn einer dann noch fehlt (E109).

## [0.4.0] – 2026-12-01

### Geändert

- HomeWake startet nach einem Neustart von Home Assistant deutlich schneller: Die Feiertage der
  nächsten 31 Tage merkt es sich und rechnet sofort damit, statt beim Start auf die
  Feiertags-Bibliothek zu warten. Tag-Sensoren und Weckzeiten stehen so früher für andere
  Integrationen bereit (E102).
- Der Status-Sensor einer Person heißt jetzt „Status nächster Wecker“, weil er den Status des
  nächsten Weckers zeigt. Bestehende Installationen behalten ihre Entity-ID (E104).
- Raum, Radio-Favorit und Standard-Favorit stehen auf der Geräteseite unter „Konfiguration“.
  Aktionen, die diese Auswahlen über Gerät oder Bereich ansprechen, erreichen sie dadurch nicht
  mehr und müssen die Entity direkt nennen (E105).
- Alle Entities haben eigene Symbole, die bei Status, Tag, Wach und den Schaltern mit dem
  Zustand wechseln (E105).

## [0.3.0] – 2026-11-29

### Neu

- Der Radio-Favorit einer Person lässt sich auch ohne Raum (oder in einem Raum ohne
  Lautsprecher) wählen: Die Auswahl zeigt dann die Favoriten aller Lautsprecher der
  HomeWake-Räume, ohne Doppelte (E95).
- Die Karte zeigt beim Wecker heute und morgen kleine Symbole für Licht und Radio (bei Personen
  ihr Wunsch, bei Räumen, was wirklich geschaltet wird) und in der Raumansicht zusätzlich
  wach/schläft. Dafür haben die Weckzeit-Sensoren der Räume und der Status-Sensor der Personen
  neue Attribute (E96).

### Geändert

- Neue, gelöschte und umbenannte Personen und Räume, ein Lautsprecherwechsel und das erste bzw.
  letzte Licht laden HomeWake nicht mehr neu; die übrigen Entities bleiben dabei verfügbar (E97).
- Wird eine Person oder ein Raum in HomeWake umbenannt, folgen Gerätename und die automatisch
  erzeugten Entity-IDs dem neuen Namen; selbst geänderte IDs bleiben. Automationen, die eine alte
  ID nutzen, müssen danach angepasst werden (E97).
- Laufende Einschaltversuche beim Wecken enden nicht mehr, wenn eine andere Person oder ein
  anderer Raum geändert wird, sondern nur noch, wenn ihr Raum gelöscht wird (E98).
- Die Diagnose-Datei zeigt Namen von Personen und Räumen, Bereiche, Lampen, Lautsprecher,
  Urlaubskalender und Schule lesbar, damit sie bei der Fehlersuche hilft; vom Urlaub stehen
  weiter nur heute und morgen darin. Vor dem öffentlichen Teilen bitte prüfen (E94).
- Neue Räume schlagen 13 % statt 30 % als Lautstärke beim Wecken vor; bestehende Räume behalten
  ihren Wert (E100).

### Behoben

- Im Raum-Dialog blieben Helligkeit und Sonnenstand stehen, nachdem die letzte Lampe wieder
  entfernt wurde, die Lautstärke verschwand dagegen mit dem Lautsprecher. Jetzt stehen alle drei
  Werte immer im Dialog und wirken nur mit Lichtern bzw. Lautsprecher (E99).

## [0.2.0] – 2026-11-27

Erste öffentliche Version.

### Neu

- Personen mit Wochenplan (Tagesbeginn und Tagesende je Wochentag, Pflicht-Zeile „Standard“),
  Ausnahme für einen Tag, Raum-Auswahl und Licht/Radio-Schaltern pro Profil.
- Räume fassen ihre Personen zusammen (früheste Person weckt) oder folgen ihrem Standardplan;
  Tagesbeginn und Tagesende werden an die gewählte Dämmerung angepasst. Sensoren für heute und
  morgen sowie „Wach“ und „Tag“ (z. B. für Adaptive Cover Pro).
- Feiertage offline über die Bibliothek `holidays`, Schulferien pro Person von
  mehr-schulferien.de, Urlaub aus einem Kalender in Home Assistant.
- Licht und Radio zur Weckzeit: Helligkeit, Lautstärke und Radio-Favorit, Ausschalten nach der
  eingestellten Dauer, erneute Versuche bei nicht erreichbaren Geräten, Nachholen bis 15 Minuten
  nach einem Neustart.
- Taste „Wecken beenden“ pro Raum.
- Eigene Dashboard-Karte `custom:homewake-card`, wird automatisch angemeldet; zeigt und bedient
  eine Person oder einen Raum.
- Hinweise unter *Reparaturen* (z. B. Kalender nicht lesbar, Schulferien veraltet, Raum gelöscht,
  Gerät fehlt, Radio-Favorit fehlt) und Diagnose-Datei mit geschwärzten Namen.
- Einrichtung vollständig über die Oberfläche; Installation über HACS bzw. den Marketplace als
  benutzerdefiniertes Repository oder als ZIP aus dem Release.
