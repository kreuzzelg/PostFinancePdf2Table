# TaskList - PostFinance PDF Handler
## Implementation Roadmap

**Version:** 1.0
**Datum:** 26. Januar 2026
**Status:** Bereit zur Implementierung

---

## Phasen-Übersicht

```
Phase 1: Projekt-Setup          [Geschätzt: 1h]
Phase 2: Input Layer            [Geschätzt: 3h]
Phase 3: Processing Layer       [Geschätzt: 8h]
Phase 4: Output Layer           [Geschätzt: 3h]
Phase 5: Testing & Debugging    [Geschätzt: 4h]
Phase 6: Dokumentation & Polish [Geschätzt: 2h]
```

---

## Phase 1: Projekt-Setup

### Task 1.1: Projektstruktur erstellen
**Priorität:** Hoch
**Abhängigkeiten:** Keine
**Status:** ⏳ Ausstehend

**Beschreibung:**
Erstellen der Verzeichnis- und Dateistruktur gemäß Software Design.

**Schritte:**
```bash
cd 04_Implementation
mkdir -p src/{input,processing,output,models,utils}
mkdir -p tests
touch src/__init__.py
touch src/main.py
touch src/{input,processing,output,models,utils}/__init__.py
```

**Akzeptanzkriterien:**
- [ ] Alle Verzeichnisse sind erstellt
- [ ] `__init__.py` Dateien existieren in allen Packages

---

### Task 1.2: Dependency Management einrichten
**Priorität:** Hoch
**Abhängigkeiten:** Task 1.1
**Status:** ⏳ Ausstehend

**Beschreibung:**
Python-Abhängigkeiten mit Poetry oder pip konfigurieren.

**Schritte:**
1. `pyproject.toml` oder `requirements.txt` erstellen
2. Abhängigkeiten definieren:
   - pdfplumber
   - openpyxl
   - pandas
   - python-dateutil

**Kommandos:**
```bash
# Option A: Poetry
poetry init
poetry add pdfplumber openpyxl pandas python-dateutil

# Option B: pip
pip install pdfplumber openpyxl pandas python-dateutil
pip freeze > requirements.txt
```

**Akzeptanzkriterien:**
- [ ] Alle Bibliotheken sind installierbar
- [ ] `pyproject.toml` oder `requirements.txt` existiert

---

### Task 1.3: Logging und Konfiguration
**Priorität:** Mittel
**Abhängigkeiten:** Task 1.1
**Status:** ⏳ Ausstehend

**Beschreibung:**
Logger und Konfigurations-Module erstellen.

**Dateien:**
- `src/utils/logger.py`
- `src/utils/config.py`

**Akzeptanzkriterien:**
- [ ] Logger ist konfiguriert (Console + File Output)
- [ ] Config-Klasse lädt Verzeichnispfade

---

## Phase 2: Input Layer

### Task 2.1: Datenmodelle definieren
**Priorität:** Hoch
**Abhängigkeiten:** Task 1.1
**Status:** ⏳ Ausstehend

**Beschreibung:**
Dataclasses für FileMetadata und Transaction erstellen.

**Dateien:**
- `src/models/file_metadata.py`
- `src/models/transaction.py`

**Code-Struktur:**
```python
# file_metadata.py
@dataclass
class FileMetadata:
    filename: str
    iban: str
    timestamp: datetime
    statement_month: date

# transaction.py
@dataclass
class Transaction:
    datum: date
    text: str
    gutschrift: Optional[Decimal]
    lastschrift: Optional[Decimal]
    saldo: Optional[Decimal]
    source_file: str
    iban: str
```

**Akzeptanzkriterien:**
- [ ] Dataclasses sind vollständig definiert
- [ ] Type Hints sind korrekt

---

### Task 2.2: FileScanner implementieren
**Priorität:** Hoch
**Abhängigkeiten:** Task 2.1
**Status:** ⏳ Ausstehend

**Beschreibung:**
Klasse zum Scannen des Input-Verzeichnisses nach PDF-Dateien.

**Datei:** `src/input/file_scanner.py`

**Funktionalität:**
- Verzeichnis validieren
- PDF-Dateien finden
- Liste von Pfaden zurückgeben

**Akzeptanzkriterien:**
- [ ] Scannt `10_InputKontoAuszug/` erfolgreich
- [ ] Gibt Liste von PDF-Pfaden zurück
- [ ] Fehlerbehandlung bei nicht existierendem Verzeichnis

---

### Task 2.3: FilenameParser implementieren
**Priorität:** Hoch
**Abhängigkeiten:** Task 2.1
**Status:** ⏳ Ausstehend

**Beschreibung:**
Parser für Dateinamen-Extraktion (IBAN, Zeitstempel, Auszugsmonat).

**Datei:** `src/input/filename_parser.py`

**Funktionalität:**
- Regex-Pattern: `REP_P_(CH\d+)_(\d+)_0_(\d{16})\.pdf`
- IBAN extrahieren (3. Segment)
- Zeitstempel parsen (letztes Segment)
- Auszugsmonat berechnen (Vormonat des Zeitstempels)

**Edge Cases:**
- Jahreswechsel: `202501...` → Dezember 2024
- Ungültige Dateinamen → Exception

**Akzeptanzkriterien:**
- [ ] IBAN wird korrekt extrahiert
- [ ] Zeitstempel wird korrekt geparst
- [ ] Auszugsmonat ist Vormonat des Zeitstempels
- [ ] Unit Tests bestehen

---

### Task 2.4: Unit Tests für Input Layer
**Priorität:** Hoch
**Abhängigkeiten:** Task 2.2, 2.3
**Status:** ⏳ Ausstehend

**Beschreibung:**
Unit Tests für FileScanner und FilenameParser.

**Datei:** `tests/test_filename_parser.py`

**Test-Cases:**
```python
def test_extract_iban():
    filename = "REP_P_CH3109000000873736691_1108294718_0_2025030103532488.pdf"
    assert parser.extract_iban(filename) == "CH3109000000873736691"

def test_extract_timestamp():
    filename = "REP_P_CH3109000000873736691_1108294718_0_2025030103532488.pdf"
    timestamp = parser.extract_timestamp(filename)
    assert timestamp.year == 2025
    assert timestamp.month == 3

def test_statement_month():
    # Timestamp 202501... sollte Dezember 2024 bedeuten
    timestamp = datetime(2025, 1, 15)
    month = parser.get_statement_month(timestamp)
    assert month.year == 2024
    assert month.month == 12
```

**Akzeptanzkriterien:**
- [ ] Alle Tests bestehen
- [ ] Code Coverage > 80%

---

## Phase 3: Processing Layer

### Task 3.1: PDFParser implementieren
**Priorität:** Hoch
**Abhängigkeiten:** Task 2.1
**Status:** ⏳ Ausstehend

**Beschreibung:**
PDF-Parsing mit pdfplumber zur Tabellenextraktion.

**Datei:** `src/processing/pdf_parser.py`

**Funktionalität:**
- PDF öffnen mit pdfplumber
- Tabellen auf allen Seiten extrahieren
- Rohdaten als pandas DataFrame zurückgeben

**Code-Skeleton:**
```python
import pdfplumber

class PDFParser:
    def extract_tables(self, pdf_path: Path) -> List[pd.DataFrame]:
        tables = []
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                table = page.extract_table()
                if table:
                    df = pd.DataFrame(table[1:], columns=table[0])
                    tables.append(df)
        return tables
```

**Akzeptanzkriterien:**
- [ ] Tabellen werden aus PDF extrahiert
- [ ] Spalten werden korrekt erkannt
- [ ] Mehrseitige PDFs werden unterstützt

---

### Task 3.2: DataExtractor implementieren
**Priorität:** Hoch
**Abhängigkeiten:** Task 3.1
**Status:** ⏳ Ausstehend

**Beschreibung:**
Transformation von Rohdaten in Transaction-Objekte.

**Datei:** `src/processing/data_extractor.py`

**Funktionalität:**
1. **Kontostand-Filterung**: Erste/letzte Zeilen erkennen und überspringen
2. **Mehrzeilige Texte**: Konsolidierung mit Leerzeilen als Trennzeichen
3. **Datums-Parsing**: Verschiedene Formate unterstützen (DD.MM.YYYY, etc.)
4. **Betrags-Parsing**: Tausender-Trennzeichen und Dezimalstellen behandeln

**Code-Logik:**
```python
def is_balance_row(self, row: dict) -> bool:
    """Kontostand hat keine Gutschrift/Lastschrift"""
    return not row.get('Gutschrift') and not row.get('Lastschrift')

def consolidate_multiline_text(self, text_lines: List[str]) -> str:
    """Mehrzeilige Texte zu einer Zeile zusammenführen"""
    result = []
    for line in text_lines:
        if line.strip():  # Nicht-leere Zeile
            result.append(line.strip())
        else:  # Leerzeile = Trennung
            break
    return ' '.join(result)

def parse_amount(self, amount_str: str) -> Decimal:
    """Parse '1'500.00' oder '1,500.00' zu Decimal"""
    cleaned = amount_str.replace("'", "").replace(",", "")
    return Decimal(cleaned)
```

**Akzeptanzkriterien:**
- [ ] Kontostand-Zeilen werden übersprungen
- [ ] Mehrzeilige Texte werden korrekt konsolidiert
- [ ] Beträge werden korrekt geparst
- [ ] Transaction-Objekte werden erstellt

---

### Task 3.3: DataTransformer implementieren
**Priorität:** Hoch
**Abhängigkeiten:** Task 3.2
**Status:** ⏳ Ausstehend

**Beschreibung:**
Gruppierung nach IBAN und chronologische Sortierung.

**Datei:** `src/processing/data_transformer.py`

**Funktionalität:**
```python
def group_by_iban(self, transactions: List[Transaction]) -> Dict[str, List[Transaction]]:
    """Gruppiert Transaktionen nach IBAN"""
    from collections import defaultdict
    grouped = defaultdict(list)
    for t in transactions:
        grouped[t.iban].append(t)
    return dict(grouped)

def sort_by_date(self, transactions: List[Transaction]) -> List[Transaction]:
    """Sortiert chronologisch"""
    return sorted(transactions, key=lambda t: t.datum)
```

**Akzeptanzkriterien:**
- [ ] Transaktionen werden nach IBAN gruppiert
- [ ] Transaktionen sind chronologisch sortiert
- [ ] Mehrere IBANs werden unterstützt

---

### Task 3.4: Unit Tests für Processing Layer
**Priorität:** Hoch
**Abhängigkeiten:** Task 3.1, 3.2, 3.3
**Status:** ⏳ Ausstehend

**Beschreibung:**
Tests für PDF-Parsing und Datenextraktion.

**Dateien:**
- `tests/test_pdf_parser.py`
- `tests/test_data_extractor.py`
- `tests/test_data_transformer.py`

**Akzeptanzkriterien:**
- [ ] Alle Tests bestehen
- [ ] Mock-PDF für Tests vorhanden

---

## Phase 4: Output Layer

### Task 4.1: ExcelWriter implementieren
**Priorität:** Hoch
**Abhängigkeiten:** Task 2.1
**Status:** ⏳ Ausstehend

**Beschreibung:**
Excel-Datei-Generierung mit openpyxl.

**Datei:** `src/output/excel_writer.py`

**Funktionalität:**
```python
from openpyxl import Workbook
from openpyxl.styles import Font

class ExcelWriter:
    def write_transactions(self, iban: str, transactions: List[Transaction]) -> Path:
        wb = Workbook()
        ws = wb.active
        ws.title = "Transaktionen"

        # Header
        headers = ["Datum", "Text", "Gutschrift", "Lastschrift", "Saldo"]
        ws.append(headers)

        # Formatierung: Header fett
        for cell in ws[1]:
            cell.font = Font(bold=True)

        # Daten
        for t in transactions:
            ws.append([
                t.datum.strftime("%d.%m.%Y"),
                t.text,
                float(t.gutschrift) if t.gutschrift else "",
                float(t.lastschrift) if t.lastschrift else "",
                float(t.saldo) if t.saldo else ""
            ])

        # Spaltenbreite anpassen
        ws.column_dimensions['A'].width = 12
        ws.column_dimensions['B'].width = 50
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 15
        ws.column_dimensions['E'].width = 15

        # Speichern
        output_path = Path(self.output_dir) / f"Kontoauszug_{iban}.xlsx"
        wb.save(output_path)
        return output_path
```

**Akzeptanzkriterien:**
- [ ] Excel-Datei wird erstellt
- [ ] Header ist fett formatiert
- [ ] Spaltenbreiten sind angepasst
- [ ] Datumsformat: DD.MM.YYYY
- [ ] Zahlenformat: #,##0.00

---

### Task 4.2: FileManager implementieren
**Priorität:** Mittel
**Abhängigkeiten:** Task 4.1
**Status:** ⏳ Ausstehend

**Beschreibung:**
Verwaltung von Output-Verzeichnis und Dateinamen.

**Datei:** `src/output/file_manager.py`

**Funktionalität:**
- Output-Verzeichnis erstellen (falls nicht vorhanden)
- Dateinamen generieren: `Kontoauszug_{IBAN}.xlsx`
- Existierende Dateien überschreiben (mit Warning)

**Akzeptanzkriterien:**
- [ ] Output-Verzeichnis wird erstellt
- [ ] Dateinamen sind korrekt formatiert

---

### Task 4.3: Unit Tests für Output Layer
**Priorität:** Hoch
**Abhängigkeiten:** Task 4.1, 4.2
**Status:** ⏳ Ausstehend

**Beschreibung:**
Tests für Excel-Generierung.

**Datei:** `tests/test_excel_writer.py`

**Test-Cases:**
- Excel-Datei existiert nach Generierung
- Header ist korrekt
- Daten sind korrekt formatiert
- Spaltenbreiten sind gesetzt

**Akzeptanzkriterien:**
- [ ] Alle Tests bestehen

---

## Phase 5: Integration & Testing

### Task 5.1: Main-Entry-Point erstellen
**Priorität:** Hoch
**Abhängigkeiten:** Task 2.x, 3.x, 4.x
**Status:** ⏳ Ausstehend

**Beschreibung:**
Hauptprogramm, das alle Komponenten orchestriert.

**Datei:** `src/main.py`

**Code-Struktur:**
```python
def main():
    logger.info("Starte PostFinance PDF Handler")

    # 1. Scan Input
    scanner = FileScanner(input_dir="10_InputKontoAuszug")
    pdf_files = scanner.scan_pdf_files()
    logger.info(f"{len(pdf_files)} PDF-Dateien gefunden")

    # 2. Process each PDF
    all_transactions = []
    for pdf_path in pdf_files:
        # Parse filename
        metadata = FilenameParser().parse(pdf_path.name)

        # Extract transactions
        parser = PDFParser(pdf_path)
        tables = parser.extract_tables()
        extractor = DataExtractor()
        transactions = extractor.extract_transactions(tables, metadata)
        all_transactions.extend(transactions)

    # 3. Group and sort
    transformer = DataTransformer()
    grouped = transformer.group_by_iban(all_transactions)

    # 4. Write Excel files
    writer = ExcelWriter(output_dir="11_OutputTabelle")
    for iban, transactions in grouped.items():
        sorted_transactions = transformer.sort_by_date(transactions)
        output_path = writer.write_transactions(iban, sorted_transactions)
        logger.info(f"Excel erstellt: {output_path}")

    logger.info("Verarbeitung abgeschlossen")

if __name__ == "__main__":
    main()
```

**Akzeptanzkriterien:**
- [ ] Programm läuft ohne Fehler
- [ ] Alle PDFs werden verarbeitet
- [ ] Excel-Dateien werden generiert

---

### Task 5.2: End-to-End Test
**Priorität:** Hoch
**Abhängigkeiten:** Task 5.1
**Status:** ⏳ Ausstehend

**Beschreibung:**
Integration Test mit echten PDF-Dateien.

**Test-Schritte:**
1. Ausführen mit den 41 PDFs in `10_InputKontoAuszug/`
2. Validieren der generierten Excel-Dateien in `11_OutputTabelle/`
3. Prüfen:
   - Anzahl der Excel-Dateien = Anzahl eindeutiger IBANs
   - Transaktionen sind chronologisch sortiert
   - Keine Kontostand-Zeilen in den Transaktionen
   - Mehrzeilige Texte sind konsolidiert

**Akzeptanzkriterien:**
- [ ] Alle 41 PDFs werden verarbeitet
- [ ] 5 eindeutige IBANs ergeben 5 Excel-Dateien (zu prüfen)
- [ ] Transaktionen sind korrekt sortiert
- [ ] Datenqualität ist hoch

---

### Task 5.3: Fehlerbehandlung verbessern
**Priorität:** Mittel
**Abhängigkeiten:** Task 5.2
**Status:** ⏳ Ausstehend

**Beschreibung:**
Robuste Fehlerbehandlung für Edge Cases.

**Szenarien:**
- Korrupte PDF-Dateien
- Fehlende Tabellen in PDF
- Ungültige Dateinamen
- Fehlende Berechtigungen für Output-Verzeichnis

**Akzeptanzkriterien:**
- [ ] Aussagekräftige Fehlermeldungen
- [ ] Programm stürzt nicht ab
- [ ] Fehlerhafte Dateien werden übersprungen mit Warnung

---

## Phase 6: Dokumentation & Polish

### Task 6.1: README.md erstellen
**Priorität:** Mittel
**Abhängigkeiten:** Task 5.1
**Status:** ⏳ Ausstehend

**Beschreibung:**
Benutzer-Dokumentation mit Installation und Usage.

**Datei:** `04_Implementation/README.md`

**Inhalt:**
- Projektbeschreibung
- Installation (Poetry/pip)
- Verwendung
- Beispiele
- Troubleshooting

**Akzeptanzkriterien:**
- [ ] README ist vollständig
- [ ] Installationsanleitung funktioniert

---

### Task 6.2: Code-Kommentare und Docstrings
**Priorität:** Niedrig
**Abhängigkeiten:** Task 5.1
**Status:** ⏳ Ausstehend

**Beschreibung:**
Docstrings für alle Klassen und Methoden hinzufügen.

**Akzeptanzkriterien:**
- [ ] Alle öffentlichen Methoden haben Docstrings
- [ ] Komplexe Logik ist kommentiert

---

### Task 6.3: Performance-Optimierung (Optional)
**Priorität:** Niedrig
**Abhängigkeiten:** Task 5.2
**Status:** ⏳ Ausstehend

**Beschreibung:**
Parallele Verarbeitung mit multiprocessing.

**Implementierung:**
```python
from multiprocessing import Pool

def process_pdf(pdf_path):
    # ... processing logic
    return transactions

with Pool(processes=4) as pool:
    results = pool.map(process_pdf, pdf_files)
```

**Akzeptanzkriterien:**
- [ ] Verarbeitungszeit reduziert (Benchmark)
- [ ] Keine Race Conditions

---

## Zusammenfassung

### Gesamt-Tasks: 20
- **Hoch-Priorität**: 15 Tasks
- **Mittel-Priorität**: 4 Tasks
- **Niedrig-Priorität**: 1 Task

### Geschätzte Gesamtzeit: ~21 Stunden

### Kritischer Pfad:
```
1.1 → 1.2 → 2.1 → 2.3 → 3.1 → 3.2 → 3.3 → 4.1 → 5.1 → 5.2
```

### Nächster Schritt:
**Task 1.1: Projektstruktur erstellen** 🚀
