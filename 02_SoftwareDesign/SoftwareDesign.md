# Software Design Dokument
## PostFinance PDF Handler

**Version:** 1.0
**Datum:** 26. Januar 2026
**Technologie-Stack:** Python 3.10+

---

## 1. Architekturübersicht

### 1.1 High-Level-Architektur

```
┌─────────────────────────────────────────────────────────────┐
│                    PostFinancePdfHandler                     │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌────────────┐    ┌──────────────┐    ┌─────────────┐     │
│  │   Input    │───▶│  Processing  │───▶│   Output    │     │
│  │   Layer    │    │    Layer     │    │   Layer     │     │
│  └────────────┘    └──────────────┘    └─────────────┘     │
│       │                   │                    │             │
│       ▼                   ▼                    ▼             │
│  File Scanner      PDF Parser           Excel Writer        │
│  Filename Parser   Data Extractor       File Manager        │
│  Validator         Data Transformer                         │
│                    Sorter/Grouper                            │
│                                                               │
└─────────────────────────────────────────────────────────────┘

Input: 10_InputKontoAuszug/*.pdf
Output: 11_OutputTabelle/*.xlsx
```

### 1.2 Architekturmuster
- **Schichtenarchitektur** (Layered Architecture)
- **Pipeline-Verarbeitung** (ETL-Pattern: Extract, Transform, Load)
- **Modulares Design** mit klarer Trennung der Verantwortlichkeiten

---

## 2. Komponentendesign

### 2.1 Input Layer

#### 2.1.1 FileScanner
**Verantwortlichkeit:** Scannen des Input-Verzeichnisses und Identifikation aller PDF-Dateien

**Klasse:** `FileScanner`
```python
class FileScanner:
    def __init__(self, input_dir: str):
        self.input_dir = input_dir

    def scan_pdf_files(self) -> List[Path]:
        """Scannt das Input-Verzeichnis nach PDF-Dateien"""
        pass

    def validate_directory(self) -> bool:
        """Überprüft, ob das Verzeichnis existiert und lesbar ist"""
        pass
```

#### 2.1.2 FilenameParser
**Verantwortlichkeit:** Extraktion von IBAN und Zeitstempel aus Dateinamen

**Klasse:** `FilenameParser`
```python
class FilenameParser:
    FILENAME_PATTERN = r"REP_P_(CH\d+)_(\d+)_0_(\d{16})\.pdf"

    def parse(self, filename: str) -> FileMetadata:
        """
        Extrahiert IBAN und Zeitstempel aus dem Dateinamen
        Returns: FileMetadata(iban, timestamp, statement_month)
        """
        pass

    def extract_iban(self, filename: str) -> str:
        """Extrahiert IBAN (3. Segment)"""
        pass

    def extract_timestamp(self, filename: str) -> datetime:
        """Extrahiert und parst Zeitstempel"""
        pass

    def get_statement_month(self, timestamp: datetime) -> date:
        """
        Berechnet den Auszugsmonat (Vormonat des Zeitstempels)
        Beispiel: Timestamp 202501... -> Dezember 2024
        """
        pass
```

**Datenstruktur:**
```python
@dataclass
class FileMetadata:
    filename: str
    iban: str
    timestamp: datetime
    statement_month: date  # Der Monat, für den der Auszug gilt
```

### 2.2 Processing Layer

#### 2.2.1 PDFParser
**Verantwortlichkeit:** Extraktion von Tabellendaten aus PDF-Dateien

**Klasse:** `PDFParser`
```python
class PDFParser:
    def __init__(self, pdf_path: Path):
        self.pdf_path = pdf_path

    def extract_tables(self) -> List[pd.DataFrame]:
        """Extrahiert alle Tabellen aus dem PDF"""
        pass

    def parse_transactions(self) -> List[RawTransaction]:
        """Parst Transaktionen aus extrahierten Tabellen"""
        pass
```

**Technologie:** `pdfplumber` (empfohlen für Tabellenextraktion)

#### 2.2.2 DataExtractor
**Verantwortlichkeit:** Transformation roher PDF-Daten in strukturierte Transaktionen

**Klasse:** `DataExtractor`
```python
class DataExtractor:
    def extract_transaction(self, row: dict) -> Optional[Transaction]:
        """
        Extrahiert eine Transaktion aus einer Tabellenzeile
        Returns None, wenn es sich um einen Kontostand handelt
        """
        pass

    def is_balance_row(self, row: dict) -> bool:
        """
        Prüft, ob eine Zeile ein Kontostand ist
        (keine Gutschrift/Lastschrift vorhanden)
        """
        pass

    def consolidate_multiline_text(self, text_lines: List[str]) -> str:
        """
        Konsolidiert mehrzeilige Texte zu einer Zeile
        Leerzeilen dienen als Trennzeichen
        """
        pass

    def parse_date(self, date_str: str) -> date:
        """Parst Datumsangaben aus verschiedenen Formaten"""
        pass

    def parse_amount(self, amount_str: str) -> Decimal:
        """Parst Beträge (mit Tausender-Trennzeichen und Dezimalstellen)"""
        pass
```

**Datenstrukturen:**
```python
@dataclass
class RawTransaction:
    """Rohe Transaktionsdaten direkt aus PDF"""
    date_str: str
    text_lines: List[str]
    credit_str: Optional[str]
    debit_str: Optional[str]
    balance_str: Optional[str]
    page_number: int
    row_number: int

@dataclass
class Transaction:
    """Verarbeitete Transaktion"""
    datum: date
    text: str
    gutschrift: Optional[Decimal]
    lastschrift: Optional[Decimal]
    saldo: Optional[Decimal]
    source_file: str
    iban: str
```

#### 2.2.3 DataTransformer
**Verantwortlichkeit:** Gruppierung und Sortierung von Transaktionen

**Klasse:** `DataTransformer`
```python
class DataTransformer:
    def group_by_iban(self, transactions: List[Transaction]) -> Dict[str, List[Transaction]]:
        """Gruppiert Transaktionen nach IBAN"""
        pass

    def sort_by_date(self, transactions: List[Transaction]) -> List[Transaction]:
        """Sortiert Transaktionen chronologisch"""
        pass

    def merge_multi_page_transactions(self, transactions: List[Transaction]) -> List[Transaction]:
        """Behandelt Transaktionen, die über mehrere Seiten gehen"""
        pass
```

### 2.3 Output Layer

#### 2.3.1 ExcelWriter
**Verantwortlichkeit:** Generierung von Excel-Dateien

**Klasse:** `ExcelWriter`
```python
class ExcelWriter:
    def __init__(self, output_dir: str):
        self.output_dir = output_dir

    def write_transactions(self, iban: str, transactions: List[Transaction]) -> Path:
        """
        Schreibt Transaktionen in eine Excel-Datei
        Dateiname: Kontoauszug_{IBAN}.xlsx
        """
        pass

    def create_worksheet(self, workbook, transactions: List[Transaction]):
        """Erstellt ein Worksheet mit den Transaktionen"""
        pass

    def format_columns(self, worksheet):
        """Formatiert Spalten (Breite, Zahlenformat, Datumsformat)"""
        pass

    def add_header(self, worksheet):
        """Fügt Kopfzeile hinzu: Datum, Text, Gutschrift, Lastschrift, Saldo"""
        pass
```

**Technologie:** `openpyxl` (für .xlsx-Dateien)

**Excel-Format:**
```
┌────────────┬─────────────────────────┬─────────────┬─────────────┬─────────────┐
│   Datum    │          Text           │ Gutschrift  │ Lastschrift │    Saldo    │
├────────────┼─────────────────────────┼─────────────┼─────────────┼─────────────┤
│ 01.12.2024 │ Überweisung von...      │   1'500.00  │             │             │
│ 02.12.2024 │ Zahlung Miete           │             │   1'200.00  │   5'300.00  │
│ ...        │ ...                     │     ...     │     ...     │     ...     │
└────────────┴─────────────────────────┴─────────────┴─────────────┴─────────────┘
```

#### 2.3.2 FileManager
**Verantwortlichkeit:** Verwaltung von Output-Dateien

**Klasse:** `FileManager`
```python
class FileManager:
    def ensure_output_directory(self, output_dir: str):
        """Stellt sicher, dass das Output-Verzeichnis existiert"""
        pass

    def generate_filename(self, iban: str) -> str:
        """Generiert Dateinamen: Kontoauszug_{IBAN}.xlsx"""
        pass

    def handle_existing_file(self, filepath: Path) -> None:
        """
        Behandelt existierende Dateien (Überschreiben oder Backup)
        """
        pass
```

---

## 3. Datenfluss

### 3.1 Verarbeitungs-Pipeline

```
1. SCAN
   ├─ FileScanner scannt 10_InputKontoAuszug/
   └─ Findet alle PDF-Dateien

2. PARSE METADATA
   ├─ FilenameParser extrahiert IBAN & Zeitstempel
   └─ Erstellt FileMetadata für jede Datei

3. EXTRACT
   ├─ PDFParser öffnet jede PDF-Datei
   ├─ Extrahiert Tabellen mit pdfplumber
   └─ DataExtractor transformiert in Transaction-Objekte
       ├─ Filtert Kontostand-Zeilen heraus
       ├─ Konsolidiert mehrzeilige Texte
       └─ Parst Datums- und Betrags-Werte

4. TRANSFORM
   ├─ DataTransformer gruppiert nach IBAN
   ├─ Sortiert Transaktionen chronologisch
   └─ Merged mehrseitige Transaktionen

5. LOAD
   ├─ ExcelWriter erstellt Excel-Dateien
   ├─ Eine Datei pro IBAN
   └─ Speichert in 11_OutputTabelle/

6. VALIDATE & REPORT
   ├─ Logger dokumentiert Verarbeitung
   └─ Report mit Statistiken (Anzahl Dateien, Transaktionen, Fehler)
```

### 3.2 Sequenzdiagramm (Hauptablauf)

```
User -> Main: start()
Main -> FileScanner: scan_pdf_files()
FileScanner -> Main: List[Path]

Main -> FilenameParser: parse(filename)
FilenameParser -> Main: FileMetadata

Main -> PDFParser: extract_tables(pdf_path)
PDFParser -> Main: List[DataFrame]

Main -> DataExtractor: extract_transactions(tables)
DataExtractor -> Main: List[Transaction]

Main -> DataTransformer: group_by_iban(transactions)
DataTransformer -> Main: Dict[IBAN, List[Transaction]]

Main -> DataTransformer: sort_by_date(transactions)
DataTransformer -> Main: List[Transaction] (sorted)

Main -> ExcelWriter: write_transactions(iban, transactions)
ExcelWriter -> Main: Path (output_file)

Main -> User: Report (Success/Errors)
```

---

## 4. Technologie-Stack

### 4.1 Programmiersprache
**Python 3.10+**

Vorteile:
- Ausgereifte PDF-Parsing-Bibliotheken
- Exzellente Excel-Manipulation mit openpyxl
- Plattformunabhängig
- Einfache Wartung und Erweiterung

### 4.2 Abhängigkeiten

```toml
[tool.poetry.dependencies]
python = "^3.10"
pdfplumber = "^0.10.0"       # PDF-Tabellen-Extraktion
openpyxl = "^3.1.0"          # Excel-Generierung (.xlsx)
pandas = "^2.1.0"            # Datenverarbeitung
python-dateutil = "^2.8.0"  # Datumsverarbeitung
```

**Alternative Bibliotheken:**
- PDF-Parsing: `camelot-py`, `tabula-py`, `PyPDF2`
- Excel: `xlsxwriter` (schneller, aber read-only)

### 4.3 Projektstruktur

```
PostFinancePdfHandler/
├── 01_Requirements/
│   ├── UserRequirements.txt
│   └── SoftwareRequirementsSpecification.md
├── 02_SoftwareDesign/
│   └── SoftwareDesign.md
├── 03_Tasklist/
│   └── TaskList.md
├── 04_Implementation/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── main.py                    # Entry point
│   │   ├── input/
│   │   │   ├── __init__.py
│   │   │   ├── file_scanner.py        # FileScanner
│   │   │   ├── filename_parser.py     # FilenameParser
│   │   │   └── validator.py
│   │   ├── processing/
│   │   │   ├── __init__.py
│   │   │   ├── pdf_parser.py          # PDFParser
│   │   │   ├── data_extractor.py      # DataExtractor
│   │   │   └── data_transformer.py    # DataTransformer
│   │   ├── output/
│   │   │   ├── __init__.py
│   │   │   ├── excel_writer.py        # ExcelWriter
│   │   │   └── file_manager.py        # FileManager
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── file_metadata.py
│   │   │   └── transaction.py
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── logger.py
│   │       └── config.py
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_filename_parser.py
│   │   ├── test_pdf_parser.py
│   │   ├── test_data_extractor.py
│   │   └── test_excel_writer.py
│   ├── pyproject.toml                 # Poetry dependency management
│   ├── requirements.txt               # pip fallback
│   └── README.md
├── 10_InputKontoAuszug/               # Input directory
├── 11_OutputTabelle/                  # Output directory
└── CLAUDE.md
```

---

## 5. Fehlerbehandlung und Logging

### 5.1 Fehlerklassen

```python
class PostFinanceError(Exception):
    """Basis-Exception für alle Fehler"""
    pass

class FilenameParseError(PostFinanceError):
    """Fehler beim Parsen des Dateinamens"""
    pass

class PDFParseError(PostFinanceError):
    """Fehler beim Parsen der PDF-Datei"""
    pass

class DataExtractionError(PostFinanceError):
    """Fehler bei der Datenextraktion"""
    pass

class ExcelWriteError(PostFinanceError):
    """Fehler beim Schreiben der Excel-Datei"""
    pass
```

### 5.2 Logging-Strategie

**Log-Level:**
- `INFO`: Verarbeitungsfortschritt (Datei X von Y)
- `WARNING`: Übersprungene oder fehlerhafte Zeilen
- `ERROR`: Schwerwiegende Fehler (Datei kann nicht verarbeitet werden)
- `DEBUG`: Detaillierte Debugging-Informationen

**Log-Ausgabe:**
```
[2026-01-26 14:30:00] INFO: Starte Verarbeitung von 41 PDF-Dateien
[2026-01-26 14:30:01] INFO: Verarbeite REP_P_CH3109000000873736691_...pdf
[2026-01-26 14:30:02] INFO: IBAN: CH3109000000873736691, Auszugsmonat: Dez 2024
[2026-01-26 14:30:03] INFO: 47 Transaktionen extrahiert
[2026-01-26 14:30:04] WARNING: Zeile 15 übersprungen (Kontostand-Zeile)
[2026-01-26 14:30:10] INFO: Excel-Datei erstellt: Kontoauszug_CH3109000000873736691.xlsx
[2026-01-26 14:35:00] INFO: Verarbeitung abgeschlossen: 41 Dateien, 5 IBANs, 1247 Transaktionen
```

---

## 6. Testing-Strategie

### 6.1 Unit Tests
- `test_filename_parser.py`: Testen der IBAN/Zeitstempel-Extraktion
- `test_data_extractor.py`: Testen der Transaktions-Extraktion
- `test_data_transformer.py`: Testen der Sortierung/Gruppierung
- `test_excel_writer.py`: Testen der Excel-Generierung

### 6.2 Integration Tests
- End-to-End-Test mit Beispiel-PDF
- Validierung der generierten Excel-Dateien

### 6.3 Test-Daten
- Erstellen von synthetischen PDF-Beispielen
- Verwenden von anonymisierten echten Kontoauszügen

---

## 7. Performance-Überlegungen

### 7.1 Optimierungen
- **Parallel Processing**: Verarbeitung mehrerer PDFs gleichzeitig mit `multiprocessing`
- **Lazy Loading**: PDF-Dateien nur bei Bedarf laden
- **Caching**: Bereits verarbeitete Dateien überspringen (Hash-Vergleich)

### 7.2 Erwartete Performance
- **Einzelne PDF-Datei**: 2-5 Sekunden
- **41 PDF-Dateien**: ~3 Minuten (sequenziell), ~1 Minute (parallel)

---

## 8. Konfiguration

### 8.1 Configuration File (config.yaml)

```yaml
directories:
  input: "10_InputKontoAuszug"
  output: "11_OutputTabelle"

processing:
  parallel: true
  max_workers: 4
  skip_existing: false

output:
  excel_format: "xlsx"
  filename_pattern: "Kontoauszug_{iban}.xlsx"
  date_format: "DD.MM.YYYY"
  number_format: "#,##0.00"

logging:
  level: "INFO"
  file: "postfinance_handler.log"
  console: true
```

---

## 9. Erweiterbarkeit

### 9.1 Zukünftige Erweiterungen
1. **GUI-Interface**: Tkinter oder PyQt für Drag-and-Drop
2. **PDF-Generierung**: Erstellen von zusammengefassten Reports
3. **Datenbank-Export**: Speichern in SQLite/PostgreSQL
4. **Analyse-Features**: Ausgaben-Kategorisierung, Budget-Tracking
5. **Multi-Bank-Support**: Unterstützung anderer Banken (UBS, Credit Suisse)

### 9.2 Plugin-Architektur
```python
class BankStatementParser(ABC):
    @abstractmethod
    def parse(self, pdf_path: Path) -> List[Transaction]:
        pass

class PostFinanceParser(BankStatementParser):
    def parse(self, pdf_path: Path) -> List[Transaction]:
        # PostFinance-spezifische Logik
        pass
```

---

## 10. Deployment

### 10.1 Installation
```bash
# Mit Poetry
cd 04_Implementation
poetry install

# Mit pip
pip install -r requirements.txt
```

### 10.2 Ausführung
```bash
# Kommandozeile
python src/main.py

# Mit Argumenten
python src/main.py --input 10_InputKontoAuszug --output 11_OutputTabelle
```

### 10.3 Packaging
- **PyInstaller**: Erstellen von ausführbaren Dateien (.exe für Windows)
- **Docker**: Containerisierte Ausführung
