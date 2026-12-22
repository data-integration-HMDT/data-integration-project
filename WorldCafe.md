# World Café · Team data-integration-HMDT · 18.12.26

## Who sat where
| Member  | Round 1 | Round 2 | Round 3 |
|---------|---------|---------|---------|
| Henri   | E       | C       | B       |
| Timo    | D       | E       | A       |
| Ibrahim | C       | -       | -       |
| Marvin  | A       | -       | -       |

## Table A · Sources and licences
- Feedback we got:
  - Unsere offenen Quellen (Stadt Köln, Geobasis NRW, KVB) dürfen mit Quellenangabe weiterverwendet und veröffentlicht werden (`dl-de/zero-2.0` bzw. `dl-de/by-2.0`).
  - Bei `mietspiegeltabelle.de` (`© Zarenga GmbH`, keine offene Lizenz) aufpassen: Wenn in einem Datensatz auch nur eine nicht-öffentliche Quelle steckt, darf der gesamte Datensatz nicht einfach komplett veröffentlicht werden. Deshalb nochmal genau prüfen und im Zweifel öffentlich erstmal nur die offenen Spalten nutzen oder Erlaubnis anfragen.
  - Quellen, Datum und Lizenzen haben wir in `README.md` (Punkt 3) und `docs/quellen.md` festgehalten.
- Ideas from other teams:
  - Die Lizenztexte direkt als Datei mit ins Repo packen und Einschränkungen (z. B. nicht-kommerziell) klar dazu schreiben (Team 7).
  - Bei privaten/eingeschränkten Quellen einfach direkt beim Anbieter anfragen (Kino-Team hat eine Genehmigung von der FFA bekommen). -> Wie wir bei ImmoScout24 gemacht haben
  - Kurz dokumentieren, dass die `robots.txt` geprüft und eingehalten wurde (Fahrrad-Team).

## Table B · Web scraping
- Feedback we got:
  - Wir kontrollieren, ob das Scraping funktioniert hat, aber nicht ob die Daten vollständig sind.
  - Umgang mit Errors beim Scraping einer Website funktioniert sehr gut.
- Ideas from other teams:
  - Die Übereinstimmung von Processed Data checken
  - Browser Automation Library für Websiten, die es Scrapern schwer machen

- Info von Prof. Breuer: Für Web Scraping gibt es in der Benotung eine eigene Bewertungskategorie. Wir sollten unseren Scraper (`base.py`, `mieten.py`) und die Pipeline daher nochmal in Ruhe durchchecken und sauber dokumentieren.

## Table C · Cleaning and validation
- Feedback we got:
  - Entscheidungen genauer festhalten
  - Automatisierung zur Bereinigung einbauen
- Ideas from other teams:
  - Entscheidungen zur Bereinigung notieren und festhalten
  - die Prinzipien aus den Vorlesungen nutzen
  - fehlende/ kleine Datenmengen durch weitere Quellen ergänzen
  - Datenqualität für verschiedene Kategorien genauer definieren
  
- Aus `Notes/note03.txt`: Datenbereinigung noch genauer und automatisierter aufsetzen und sowohl in der `README.md` als auch direkt in den Skripten festhalten.

## Table D · Integration
- Feedback we got:
  - Join über `stadtteil_id` (als Text) mit normalisierten Stadtteilnamen und `validate="one_to_one"` auf unsere 86 Stadtteile läuft sauber.
- Ideas from other teams:
  - Bei Merges `indicator=True` nutzen und im Notebook eine kleine Match-Rate-Tabelle ausgeben (wie viele Zeilen gematcht / übrig geblieben sind).
  - Nicht zugeordnete Zeilen vor dem Export ausgeben und Eindeutigkeit der Keys per `assert` prüfen.
  - Falls wir noch ältere Jahre mit reinnehmen: Stichtage, Basisjahre und ggf. Inflation/Zensus-Brüche beachten.

## Table E · The dataset
- Feedback we got:
  - Empfehlung am Tisch: zusätzlich eine englische Version der `README.md` anlegen, damit das Repo besser zugänglich ist.
  - Viele andere Teams schauen sich Entwicklungen über mehrere Jahre an. Bei uns ist es bisher nur ein Stand (2025/2026), obwohl Mietspiegel und Datenkatalog auch frühere Jahre haben.
  - Lizenzgrenzen und Anleitung zum Nachbauen/Erweitern des Datensatzes klar in der Doku erklären.
- Ideas from other teams:
  - Offene Datensätze für eine feste Zitierbarkeit (DOI) über Zenodo hochladen.
  - Bei gemischten/privaten Quellen nur Code + Anleitung zur Reproduktion teilen statt die fremden Daten direkt zu veröffentlichen (Gateway-Ansatz vom Film-Team).

## Harvest
- Patterns: Fast alle Teams kombinieren offene und gescrapte/eingeschränkte Quellen und haben dasselbe Problem bei der Veröffentlichung. Viele sichern ihre Joins über ein festes Raster und `validate="one_to_one"` ab.
- Solutions: Lizenztexte direkt ins Repo legen, Match-Rates mit `indicator=True` im Notebook anzeigen, englische README ergänzen.
- Open questions:
  - Wie gehen wir final mit `mietspiegeltabelle.de` um (Anfrage, andere Quelle oder für Zenodo nur die offenen Spalten)?
  - Nehmen wir historische Jahre (2022–2025) dazu und schärfen damit die Forschungsfragen?
  - Wie gehen wir mit dem Mix aus deutschen und englischen Variablennamen um (im Log festhalten)?

## Next steps
- [ ] Web Scraping (`base.py`, `mieten.py`) und Pipeline nochmal genau prüfen (eigene Bewertungskategorie)
- [ ] Datenbereinigung genauer/automatisierter machen und in `README.md` + Skripten dokumentieren
- [ ] Lizenzfrage `mietspiegeltabelle.de` klären und Lizenztexte der offenen Quellen ins Repo legen
- [ ] Forschungsfragen schärfen und prüfen, ob historische Daten (2022–2025) sinnvoll dazu passen
- [ ] Englische Version der `README.md` ergänzen
- [ ] Umgang mit DE/EN-Variablennamen klären und in ein Log-File eintragen (`Notes/note01.txt` / `note03.txt`)
- [ ] Match-Rate-Check (`indicator=True`) im Notebook ergänzen
- [ ] Tisch B & C hier noch von Henri und Ibrahim nachtragen lassen
- [ ] Repo einmal komplett mit den Bewertungskriterien abgleichen
