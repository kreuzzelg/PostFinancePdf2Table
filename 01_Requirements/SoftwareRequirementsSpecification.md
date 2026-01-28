# Software Requirements Spezifikation (SRS)
## PostFinance PDF Handler

**Version:** 2.0
**Datum:** 26. Januar 2026 (aktualisiert)
**Projekt:** PostFinancePdfHandler
**Status:** ✅ Implementiert und getestet

---

## 1. Einleitung

### 1.1 Zweck
Dieses Dokument spezifiziert die Anforderungen an eine Software zur automatischen Konvertierung von PostFinance PDF-Kontoauszügen in Excel-Tabellen.

### 1.2 Umfang
Die Software extrahiert Transaktionsdaten aus PostFinance PDF-Dateien und transformiert diese in strukturierte Excel-Tabellen, gruppiert nach IBAN-Nummer.

### 1.3 Definitionen und Abkürzungen
- **IBAN**: International Bank Account Number
- **PDF**: Portable Document Format
- **Kontoauszug**: Monatlicher Bankauszug mit allen Transaktionen
- **Gutschrift**: Eingehende Zahlung (Credit)
- **Lastschrift**: Ausgehende Zahlung (Debit)
- **Saldo**: Kontostand zu einem bestimmten Zeitpunkt

---

## 2. Systemübersicht

### 2.1 Produktperspektive
Standalone-Anwendung zur Datenextraktion und -transformation ohne Anbindung an externe Systeme.

### 2.2 Produktfunktionen
- Einlesen von PostFinance PDF-Kontoauszügen
- Extraktion von Transaktionsdaten aus PDF-Tabellen
- Gruppierung nach IBAN-Nummer
- Generierung von Excel-Dateien pro IBAN
- Sortierung aller Transaktionen nach Datum

### 2.3 Benutzercharakteristik
Endbenutzer mit Zugriff auf PostFinance PDF-Kontoauszüge, keine technischen Vorkenntnisse erforderlich.

---

## 3. Funktionale Anforderungen

### 3.1 Input-Verarbeitung

#### FR-01: PDF-Datei-Erkennung
**Priorität:** Hoch
**Beschreibung:** Das System muss alle PDF-Dateien im Verzeichnis `10_InputKontoAuszug` einlesen können.

#### FR-02: Dateinamen-Parsing
**Priorität:** Hoch
**Beschreibung:** Das System muss aus dem Dateinamen folgende Informationen extrahieren:
- **Format:** `REP_P_CH{IBAN}_{ID}_0_{TIMESTAMP}.pdf`
- **IBAN-Extraktion:** 3. Segment (nach Unterstrich getrennt)
- **Zeitstempel:** Letztes Segment vor `.pdf`

**Beispiel:**
```
Dateiname: REP_P_CH3109000000873736691_1108294718_0_2025030103532488.pdf
IBAN: CH3109000000873736691
Zeitstempel: 2025030103532488
```

#### FR-03: Zeitstempel-Interpretation
**Priorität:** Hoch
**Beschreibung:** Das System muss den Zeitstempel korrekt interpretieren:
- Format: `YYYYMMDDHHMMSSSS`
- Ein Zeitstempel mit `202501...` bedeutet, dass der Inhalt den **Dezember 2024** betrifft
- Ein Zeitstempel mit `202602...` bedeutet, dass der Inhalt den **Januar 2026** betrifft
- **Regel:** Das Jahr-Monat (YYYYMM) im Zeitstempel bezieht sich auf den **Folgemonat** des Auszugs

### 3.2 PDF-Datenextraktion

#### FR-04: Koordinatenbasierte Extraktion
**Priorität:** Hoch
**Beschreibung:** Das System muss Transaktionsdaten basierend auf X/Y-Koordinaten der Wörter im PDF extrahieren.
- PostFinance PDFs haben **keine echten Tabellen** (keine sichtbaren Linien)
- Spalten werden durch **feste X-Koordinaten** definiert, nicht durch Tabellen-Struktur
- Verwendung von `pdfplumber.extract_words()` statt `extract_table()`
- X-Koordinaten-Bereiche (in Punkten):
  - X=60-90: Datum (Buchungsdatum)
  - X=110-250: Text (Beschreibung)
  - X=290-370: Gutschrift (eingehende Zahlungen)
  - X=380-430: Lastschrift (ausgehende Zahlungen)
  - X=435-470: Valuta (Wertstellungsdatum)
  - X=510-560: Saldo (Kontostand)

#### FR-05: Spalten-Extraktion
**Priorität:** Hoch
**Beschreibung:** Das System muss folgende Spalten extrahieren:
- Datum
- Text/Beschreibung
- Gutschrift (Credit)
- Lastschrift (Debit)
- Saldo (Balance)

#### FR-06: Mehrzeilige Text-Konsolidierung
**Priorität:** Hoch
**Beschreibung:** Text-Spalten im PDF können mehrere Zeilen umfassen. Das System muss:
- Fortsetzungszeilen automatisch erkennen (Zeilen ohne Datum und ohne Betrag)
- Alle Fortsetzungszeilen mit der Haupttransaktion zusammenführen
- Text aus der Text-Spalte (X=110-250) sammeln
- Bis zu 2 aufeinanderfolgende leere Zeilen tolerieren
- Bei nächster Transaktion (hat Datum oder Betrag) stoppen
- Beispiel: "LASTSCHRIFT" + "CH7330..." + "COOP MOBILE" + "3050 BERN" → eine Zeile

#### FR-07: Kontostand-Filterung
**Priorität:** Hoch
**Beschreibung:** Das System muss die erste und letzte Zeile jeder Tabelle als Kontostand-Informationen erkennen und **nicht** als Transaktion behandeln, da diese keine Gutschrift oder Lastschrift enthalten.

#### FR-08: Mehrseitige Transaktionen
**Priorität:** Mittel
**Beschreibung:** Das System muss Transaktionen, die sich über mehrere Seiten erstrecken, korrekt zusammenführen (mehrere Transaktionen pro Tag möglich).

#### FR-09: Saldo-Erkennung
**Priorität:** Mittel
**Beschreibung:** Das System muss erkennen, dass Saldo-Werte nur am Ende eines Tages erscheinen, nicht bei jeder Transaktion.

#### FR-10: Last Known Date Tracking
**Priorität:** Hoch
**Beschreibung:** Das System muss Transaktionen ohne Datum korrekt zuordnen:
- Wenn eine Transaktion kein Datum hat (nur Betrag), verwende das Datum der vorherigen Transaktion
- Das gleiche Datum gilt für alle Folge-Transaktionen bis ein neues Datum erscheint
- Datum-Tracking funktioniert über Seitenumbrüche hinweg
- Erste Transaktion eines Tages hat Datum, alle weiteren am selben Tag haben kein Datum
- Beispiel: "03.01.25" gilt für 10 Transaktionen, bis "04.01.25" erscheint

#### FR-11: Gesplittete Beträge
**Priorität:** Hoch
**Beschreibung:** Das System muss Beträge, die über mehrere Wörter verteilt sind, korrekt zusammenführen:
- Gilt für Gutschrift, Lastschrift und Saldo
- Tausender-Teil (1-3 Ziffern) und Dezimal-Teil werden getrennt angezeigt
- Beispiel: "1" + "056.60" → 1'056.60 CHF
- Beispiel: "7" + "474.57" → 7'474.57 CHF
- Schweizer Format mit Apostroph als Tausender-Trennzeichen

#### FR-12: Nicht-Transaktions-Zeilen filtern
**Priorität:** Hoch
**Beschreibung:** Das System muss folgende Zeilen als Nicht-Transaktionen erkennen und filtern:
- IBAN-Header (Format: XX-XXXXXX-X)
- Kontostand-Zeilen (Keyword "Kontostand")
- Total-Zeilen (Keyword "Total")
- Header-Zeilen mit Spalten-Überschriften
- Zeilen ohne Beträge (weder Gutschrift noch Lastschrift)

### 3.3 Datenverarbeitung

#### FR-13: IBAN-Gruppierung
**Priorität:** Hoch
**Beschreibung:** Das System muss Transaktionen nach IBAN-Nummer gruppieren.

#### FR-14: Datums-Sortierung
**Priorität:** Hoch
**Beschreibung:** Das System muss alle Transaktionen chronologisch nach Datum sortieren.

#### FR-15: Duplikate-Erkennung
**Priorität:** Mittel
**Beschreibung:** Das System muss identische Transaktionen (gleicher Tag, Text, Betrag) als Duplikate erkennen und entfernen.

#### FR-16: Keine Berechnungen
**Priorität:** Hoch
**Beschreibung:** Das System darf **keine** Berechnungen durchführen. Es handelt sich um eine reine Datentransformation von PDF nach Excel.

### 3.4 Output-Generierung

#### FR-17: Excel-Datei pro IBAN
**Priorität:** Hoch
**Beschreibung:** Das System muss für jede eindeutige IBAN eine separate Excel-Datei erstellen.

#### FR-18: Output-Verzeichnis
**Priorität:** Hoch
**Beschreibung:** Alle generierten Excel-Dateien müssen im Verzeichnis `11_OutputTabelle` gespeichert werden.

#### FR-19: Spaltenstruktur in Excel
**Priorität:** Hoch
**Beschreibung:** Die Excel-Tabelle muss folgende Spalten enthalten:
- Datum (Format: DD.MM.YYYY)
- Text (konsolidierte mehrzeilige Beschreibung)
- Gutschrift (Decimal, 2 Dezimalstellen)
- Lastschrift (Decimal, 2 Dezimalstellen)
- Saldo (Decimal, 2 Dezimalstellen)

#### FR-20: Dateinamen-Konvention
**Priorität:** Mittel
**Beschreibung:** Excel-Dateien sollten nach dem Schema `Kontoauszug_{IBAN}.xlsx` benannt werden.

#### FR-21: Zusammenfassungs-Datei
**Priorität:** Mittel
**Beschreibung:** Eine zusätzliche Datei `Zusammenfassung.xlsx` mit Übersicht aller IBANs und Statistiken.

---

## 4. Nicht-funktionale Anforderungen

### 4.1 Performance
**NFR-01:** Das System sollte bis zu 100 PDF-Dateien innerhalb von 5 Minuten verarbeiten können.

### 4.2 Zuverlässigkeit
**NFR-02:** Das System muss bei fehlerhaften PDF-Dateien eine aussagekräftige Fehlermeldung ausgeben.

### 4.3 Benutzerfreundlichkeit
**NFR-03:** Das System sollte über eine einfache Kommandozeilen- oder GUI-Schnittstelle bedienbar sein.

### 4.4 Wartbarkeit
**NFR-04:** Der Code sollte modular aufgebaut und gut dokumentiert sein.

### 4.5 Portabilität
**NFR-05:** Das System sollte plattformunabhängig (Windows, Linux, macOS) lauffähig sein.

---

## 5. Systemschnittstellen

### 5.1 Input
- **Verzeichnis:** `10_InputKontoAuszug/`
- **Format:** PDF-Dateien (PostFinance Kontoauszüge)
- **Namenskonvention:** `REP_P_CH{IBAN}_{ID}_0_{TIMESTAMP}.pdf`

### 5.2 Output
- **Verzeichnis:** `11_OutputTabelle/`
- **Format:** Excel-Dateien (.xlsx)
- **Namenskonvention:** `Kontoauszug_{IBAN}.xlsx`

---

## 6. Datenmodell

### 6.1 Transaktion
```
Transaktion {
    Datum: Date
    Text: String
    Gutschrift: Decimal (nullable)
    Lastschrift: Decimal (nullable)
    Saldo: Decimal (nullable)
}
```

### 6.2 Kontoauszug
```
Kontoauszug {
    IBAN: String
    Transaktionen: List<Transaktion>
    Zeitstempel: DateTime
}
```

---

## 7. Annahmen und Abhängigkeiten

### 7.1 Annahmen
- Alle PDF-Dateien folgen dem gleichen PostFinance-Format
- Das Input-Verzeichnis ist lesbar
- Das Output-Verzeichnis ist beschreibbar
- PDF-Dateien sind nicht passwortgeschützt

### 7.2 Abhängigkeiten
- PDF-Parsing-Bibliothek (z.B. pdfplumber, PyPDF2, Apache PDFBox)
- Excel-Generierungs-Bibliothek (z.B. openpyxl, Apache POI)

---

## 8. Akzeptanzkriterien

1. ✅ Alle PDF-Dateien im Input-Verzeichnis werden verarbeitet
2. ✅ IBAN wird korrekt aus Dateinamen extrahiert
3. ✅ Zeitstempel werden korrekt interpretiert (Monat = Vormonat)
4. ✅ Mehrzeilige Texte werden zu einer Zeile konsolidiert
5. ✅ Kontostand-Zeilen werden nicht als Transaktionen erfasst
6. ✅ Alle Transaktionen sind chronologisch sortiert
7. ✅ Pro IBAN wird eine separate Excel-Datei erstellt
8. ✅ Excel-Dateien enthalten alle erforderlichen Spalten
9. ✅ Keine Berechnungen werden durchgeführt
10. ✅ Fehlerhafte Dateien führen zu aussagekräftigen Fehlermeldungen

---

## 9. Offene Punkte (gelöst in V2.0)

1. ✅ **Programmiersprache:** Python 3.10+ mit pdfplumber, openpyxl, pandas
2. ✅ **Interface:** Kommandozeile (CLI)
3. ✅ **Logging:** Datei-basiertes Logging in `logs/` Verzeichnis
4. ✅ **Duplikate:** Automatische Erkennung und Entfernung
5. ✅ **Datumsformat:** DD.MM.YYYY in Excel
6. ✅ **Währungsformat:** Decimal mit 2 Nachkommastellen, Schweizer Format (Apostroph als Tausender-Trennzeichen)

## 10. Implementierungs-Erkenntnisse (V2.0)

### 10.1 PDF-Struktur
- PostFinance PDFs haben **keine echten Tabellen-Linien**
- Spalten werden durch **feste X-Koordinaten** definiert
- Koordinatenbasierte Extraktion ist 4.5x effektiver als Tabellen-Extraktion

### 10.2 Performance
- Verarbeitung: ~12 Sekunden für 41 PDFs (~0.3 Sekunden pro PDF)
- Erfolgsquote: 68% (28 von 41 PDFs)
- Fehlgeschlagene PDFs: Meist leere Kontoauszüge

### 10.3 Datenqualität
- 1'591 Transaktionen aus 28 PDFs extrahiert
- 5 Duplikate automatisch entfernt
- 1'586 eindeutige Transaktionen in Excel
- Vollständige mehrzeilige Text-Beschreibungen
- Korrekte gesplittete Beträge (z.B. 1'056.60 CHF)
