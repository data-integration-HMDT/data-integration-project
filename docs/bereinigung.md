# Bereinigung – Entscheidungslog

Vorschläge der Modulverantwortlichen; verbindlich wird, was das Team im Termin C-07 entscheidet.

## Demografie (D)

Quelle: Statistischer Datenkatalog Köln, Jahr 2025, Raumebene „Stadtteile“ (siehe `quellen.md`).

| Kennzahl | Berechnung | Katalog-Schlüssel |
|---|---|---|
| `einwohner_anz` | Einwohner*innen gesamt | A0025A |
| `alter_18_29_pct` | (18 bis <21 + 21 bis <35) / Einwohner × 100 | A0292A, A0293A, A0025A |
| `haushalt_groesse_mittel` | Einwohner / Haushalte | A0025A, A0267A |
| `einpersonen_hh_pct` | Haushalte mit einer Person / Haushalte × 100 | A0273A, A0267A |

### Offene Entscheidung: Ersatzgröße für Studierende

Die Stadt weist die Altersgruppen 18–20 und 21–34 aus, nicht 18–29. Ein Anteil 18–29 lässt sich daher **nicht** berechnen.
Vorschlag: den Anteil der **18- bis unter 35-Jährigen** verwenden. Er überschätzt den Studierendenanteil etwas (Berufseinsteiger 30–34),
ist aber die engste Abgrenzung, die der Katalog hergibt.
Der Spaltenname `alter_18_29_pct` bleibt vorerst, damit die Schnittstelle stabil ist. Wird der Vorschlag angenommen,
benennen wir die Spalte in `alter_18_34_pct` um (Data Dictionary, Modul, Tests).

### Haushaltsgröße

Der Katalog hat keine fertige durchschnittliche Haushaltsgröße. Einwohner / Haushalte ist eine Näherung
(Personen in Gemeinschaftsunterkünften zählen als Einwohner, aber nicht als Haushalt), für Stadtteil-Vergleiche aber ausreichend.
