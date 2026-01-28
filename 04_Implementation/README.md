# PostFinance PDF Handler

Automatische Konvertierung von PostFinance PDF-Kontoauszügen in Excel-Tabellen.

## Installation

### Voraussetzungen
- Python 3.10 oder höher

### Abhängigkeiten installieren

```bash
pip install -r requirements.txt
```

## Verwendung

```bash
python src/main.py
```

Das Programm:
1. Liest alle PDF-Dateien aus `../10_InputKontoAuszug/`
2. Extrahiert Transaktionsdaten
3. Gruppiert nach IBAN
4. Erstellt Excel-Dateien in `../11_OutputTabelle/`

## Projektstruktur

```
04_Implementation/
├── src/
│   ├── input/          # PDF-Scanning und Filename-Parsing
│   ├── processing/     # PDF-Parsing und Datenextraktion
│   ├── output/         # Excel-Generierung
│   ├── models/         # Datenmodelle
│   ├── utils/          # Logger und Konfiguration
│   └── main.py         # Entry Point
├── tests/              # Unit Tests
└── requirements.txt    # Python Dependencies
```

## Entwicklung

Siehe Dokumentation in:
- `../01_Requirements/SoftwareRequirementsSpecification.md`
- `../02_SoftwareDesign/SoftwareDesign.md`
- `../03_Tasklist/TaskList.md`
