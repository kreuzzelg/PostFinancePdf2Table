# Gutschrift vs. Lastschrift Erkennung
## PostFinance PDF-Kontoauszüge

**Erstellt:** 26. Januar 2026

---

## 📋 Zusammenfassung

PostFinance PDF-Kontoauszüge verwenden eine **spaltenbasierte Struktur** zur Unterscheidung zwischen Gutschriften (eingehende Zahlungen) und Lastschriften (ausgehende Zahlungen).

```
┌─────────────────────────────────────────────────────────────────┐
│  HEADER-ZEILE (typischerweise Zeile 19 auf Seite 1):          │
├─────────────────────────────────────────────────────────────────┤
│  Spalte [1]: Datum                                              │
│  Spalte [3]: Text                                               │
│  Spalte [5]: Gutschrift    ◄─── EINGEHENDE Zahlungen           │
│  Spalte [7]: Lastschrift   ◄─── AUSGEHENDE Zahlungen           │
│  Spalte [8]: Valuta                                             │
│  Spalte [9-10]: Saldo (kann gesplittet sein wegen Leerzeichen) │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔍 Detaillierte Spalten-Struktur

### Header-Zeile Analyse

Aus der PDF-Extraktion mit `pdfplumber` (text-basierte Strategie):

```python
table_settings = {
    'vertical_strategy': 'text',
    'horizontal_strategy': 'text',
    'intersection_tolerance': 3
}
table = page.extract_table(table_settings=table_settings)
```

**Ergebnis (Zeile 19 auf Seite 1):**

```
Spalte [ 0]: (leer)
Spalte [ 1]: Datum           ◄─── Buchungsdatum (DD.MM.YY)
Spalte [ 2]: (leer)
Spalte [ 3]: Text            ◄─── Beschreibung der Transaktion
Spalte [ 4]: (leer)
Spalte [ 5]: Gutschrift      ◄─── EINGEHENDE Zahlungen (Credit)
Spalte [ 6]: (leer)
Spalte [ 7]: Lastschrift     ◄─── AUSGEHENDE Zahlungen (Debit)
Spalte [ 8]: Valuta          ◄─── Wertstellungsdatum
Spalte [ 9]: (leer)
Spalte [10]: Saldo           ◄─── Kontostand nach Transaktion
```

---

## 💡 Erkennungs-Regeln

### Regel 1: Spalten-basierte Erkennung (Primär)

```python
def identify_transaction_type(row):
    """
    Identifiziert, ob eine Transaktion eine Gutschrift oder Lastschrift ist.

    Args:
        row: Tabellenzeile aus pdfplumber

    Returns:
        'GUTSCHRIFT' | 'LASTSCHRIFT' | 'BOTH' | 'NONE'
    """
    gutschrift = row[5] if len(row) > 5 and row[5] else None
    lastschrift = row[7] if len(row) > 7 and row[7] else None

    # Prüfe, ob Werte Beträge sind (nicht Text wie "Gutschrift" oder Datum)
    def is_amount(value):
        if not value:
            return False
        str_val = str(value).strip()
        # Entferne Tausender-Trennzeichen und Dezimalpunkt
        test_val = str_val.replace('.', '').replace(',', '').replace("'", '').replace(' ', '')
        return test_val.isdigit() and '.' in str_val  # Muss Dezimalpunkt haben

    has_gutschrift = is_amount(gutschrift)
    has_lastschrift = is_amount(lastschrift)

    if has_gutschrift and has_lastschrift:
        return 'BOTH'  # Sehr selten
    elif has_gutschrift:
        return 'GUTSCHRIFT'
    elif has_lastschrift:
        return 'LASTSCHRIFT'
    else:
        return 'NONE'  # Kontostand-Zeile oder ungültige Zeile
```

### Regel 2: Textbasierte Erkennung (Sekundär/Fallback)

Falls Spalten nicht klar erkennbar sind:

```python
def identify_by_keywords(text_description):
    """
    Fallback-Methode basierend auf Transaktions-Beschreibung.

    Gutschrift-Keywords:
        - "GUTSCHRIFT"
        - "KONTOÜBERTRAG VON"
        - "LOHNZAHLUNG"
        - "EINZAHLUNG"

    Lastschrift-Keywords:
        - "LASTSCHRIFT"
        - "KAUF/DIENSTLEISTUNG"
        - "KONTOÜBERTRAG AUF"
        - "AUSLANDZAHLUNG"
        - "TWINT KAUF"
    """
    text_lower = text_description.lower()

    # Gutschrift-Muster
    if any(kw in text_lower for kw in [
        'gutschrift',
        'kontoübertrag von',
        'lohnzahlung',
        'einzahlung',
        'zinsgutschrift'
    ]):
        return 'GUTSCHRIFT'

    # Lastschrift-Muster
    if any(kw in text_lower for kw in [
        'lastschrift',
        'kauf/',
        'kontoübertrag auf',
        'auslandzahlung',
        'twint kauf',
        'gebühr',
        'spesen'
    ]):
        return 'LASTSCHRIFT'

    return 'UNKNOWN'
```

---

## 📊 Beispiele aus echten PDFs

### Beispiel 1: LASTSCHRIFT (Ausgehende Zahlung)

```
Zeile 23 (Seite 1):
────────────────────────────────────────────────────────────────
Spalte [ 1]: 01.01.25                    ◄─── Buchungsdatum
Spalte [ 3]: KAUF/DIENSTLEISTUNG VOM     ◄─── Beschreibung
Spalte [ 5]: (leer)                       ◄─── KEINE Gutschrift
Spalte [ 7]: 29.90                        ◄─── LASTSCHRIFT: 29.90 CHF
Spalte [ 8]: 31.12.24                     ◄─── Valutadatum
Spalte [ 9-10]: (leer)                    ◄─── Kein Saldo angegeben
────────────────────────────────────────────────────────────────

✓ Typ: LASTSCHRIFT
✓ Betrag: -29.90 CHF (ausgehend)
✓ Beschreibung: Kartenzahlung
```

### Beispiel 2: LASTSCHRIFT mit Saldo

```
Zeile 34 (Seite 1):
────────────────────────────────────────────────────────────────
Spalte [ 1]: (leer)                       ◄─── Fortsetzungszeile
Spalte [ 3]: KAUF/DIENSTLEISTUNG VOM
Spalte [ 5]: (leer)                       ◄─── KEINE Gutschrift
Spalte [ 7]: 113.45                       ◄─── LASTSCHRIFT: 113.45 CHF
Spalte [ 8]: 31.12.24
Spalte [ 9]: 7                            ◄─── Saldo Teil 1
Spalte [10]: 427.87                       ◄─── Saldo Teil 2 → 7'427.87 CHF
────────────────────────────────────────────────────────────────

✓ Typ: LASTSCHRIFT
✓ Betrag: -113.45 CHF (ausgehend)
✓ Saldo nach Transaktion: 7'427.87 CHF
```

### Beispiel 3: GUTSCHRIFT (Eingehende Zahlung)

```
Zeile 6 (Seite 3):
────────────────────────────────────────────────────────────────
Spalte [ 1]: (Datum in vorheriger Zeile)
Spalte [ 3]: VOM                          ◄─── Beschreibung (Teil)
Spalte [ 5]: 244.49                       ◄─── GUTSCHRIFT: 244.49 CHF
Spalte [ 7]: (leer)                       ◄─── KEINE Lastschrift
Spalte [ 8]: (leer)
────────────────────────────────────────────────────────────────

✓ Typ: GUTSCHRIFT
✓ Betrag: +244.49 CHF (eingehend)
✓ Beschreibung: Eingehende Überweisung oder Rückerstattung
```

### Beispiel 4: Beide Spalten gefüllt (selten)

```
Zeile 20 (Seite 3):
────────────────────────────────────────────────────────────────
Spalte [ 3]: VOM
Spalte [ 5]: 7.40                         ◄─── GUTSCHRIFT: 7.40 CHF
Spalte [ 7]: 220.33                       ◄─── LASTSCHRIFT: 220.33 CHF
────────────────────────────────────────────────────────────────

⚠️ Sonderfall: Beide Spalten gefüllt
   Interpretation 1: Zwei separate Transaktionen in einer Zeile
   Interpretation 2: Fehlerhafte Extraktion (sehr wahrscheinlich)

→ Empfehlung: Als zwei separate Transaktionen behandeln oder manuelle
               Überprüfung der Original-PDF
```

### Beispiel 5: KONTOSTAND (zu filtern!)

```
Zeile 21 (Seite 1):
────────────────────────────────────────────────────────────────
Spalte [ 1]: 31.12.24
Spalte [ 3]: Kontostand                   ◄─── Keyword!
Spalte [ 5]: (leer)                       ◄─── KEINE Gutschrift
Spalte [ 7]: (leer)                       ◄─── KEINE Lastschrift
Spalte [ 9]: 7                            ◄─── Saldo Teil 1
Spalte [10]: 591.09                       ◄─── Saldo Teil 2 → 7'591.09 CHF
────────────────────────────────────────────────────────────────

⛔ KEINE Transaktion!
✓ Typ: KONTOSTAND (Eröffnungs- oder Schlusssaldo)
✓ Regel: Zeilen mit "Kontostand" im Text MÜSSEN gefiltert werden
```

---

## 🔑 Wichtige Besonderheiten

### 1. Saldo kann gesplittet sein

```python
def parse_saldo(row):
    """
    Saldo kann über zwei Spalten verteilt sein wegen Tausender-Trennzeichen.

    Beispiel:
        Spalte [9]: "7"
        Spalte [10]: "427.87"
        → Saldo = "7 427.87" = 7'427.87 CHF
    """
    saldo_part1 = str(row[9]).strip() if len(row) > 9 and row[9] else ""
    saldo_part2 = str(row[10]).strip() if len(row) > 10 and row[10] else ""

    if saldo_part1 and saldo_part2:
        # Beide Teile vorhanden → Kombinieren
        saldo_str = f"{saldo_part1}'{saldo_part2}"  # Mit Apostroph
        return parse_amount(saldo_str)
    elif saldo_part2:
        # Nur Teil 2 → Direkter Betrag
        return parse_amount(saldo_part2)
    else:
        return None
```

### 2. Mehrzeilige Transaktionen

```
Transaktion kann über mehrere Zeilen gehen:

Zeile N:   [Datum] [Beschreibung Teil 1] [Betrag] [Valuta] [Saldo?]
Zeile N+1: [leer]  [Beschreibung Teil 2] [leer]   [leer]   [leer]
Zeile N+2: [leer]  [Beschreibung Teil 3] [leer]   [leer]   [leer]
Zeile N+3: [leer]  [Beschreibung Teil 4] [leer]   [leer]   [leer]

Regel: Betrag (Spalte 5 oder 7) steht NUR in der ERSTEN Zeile!
```

### 3. Kontostand-Zeilen erkennen

```python
def is_balance_row(row):
    """
    Kontostand-Zeilen haben:
    - Text "Kontostand" in Spalte [3]
    - ODER: Keine Gutschrift UND keine Lastschrift
    - ODER: Erste/letzte Zeile eines Auszugs
    """
    text = str(row[3]).lower() if len(row) > 3 and row[3] else ""

    if 'kontostand' in text:
        return True

    # Prüfe, ob weder Gutschrift noch Lastschrift vorhanden
    gutschrift = row[5] if len(row) > 5 else None
    lastschrift = row[7] if len(row) > 7 else None

    if not gutschrift and not lastschrift:
        # Könnte Kontostand sein
        # Zusätzliche Prüfung: Hat die Zeile nur Saldo?
        saldo = row[9] if len(row) > 9 else None
        if saldo:
            return True

    return False
```

---

## 📐 Visuelle Darstellung

```
┌──────────────────────────────────────────────────────────────────────────┐
│                        TRANSAKTION (Erste Zeile)                         │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                            │
│  Spalte:  [1]      [2]    [3]           [4]    [5]         [6]    [7]    │
│           Datum    leer   Text          leer   Gutschrift  leer   Last-  │
│                                                                    schrift│
│                                                                            │
│  Werte:   01.01.25       KAUF/DIENST-         (leer)             29.90   │
│                          LEISTUNG VOM                                     │
│                                                                            │
│                          └─────────────┘       └──────┘           └────┘ │
│                          Beschreibung          Spalte 5           Spalte 7│
│                                                                            │
│           [8]      [9]    [10]                                            │
│           Valuta   Saldo  Saldo                                           │
│                    Teil1  Teil2                                           │
│                                                                            │
│           31.12.24        (leer)                                          │
│                                                                            │
│                                                                            │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │ AUSWERTUNG:                                                       │  │
│  ├───────────────────────────────────────────────────────────────────┤  │
│  │ ✓ Gutschrift (Spalte 5):  LEER → Keine eingehende Zahlung       │  │
│  │ ✓ Lastschrift (Spalte 7): 29.90 → AUSGEHENDE Zahlung: -29.90 CHF│  │
│  │ ✓ Saldo (Spalte 9-10):    LEER → Nicht angegeben                 │  │
│  │                                                                    │  │
│  │ → Transaktionstyp: LASTSCHRIFT (Debit)                           │  │
│  │ → Betrag: -29.90 CHF                                              │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│                                                                            │
└──────────────────────────────────────────────────────────────────────────┘


┌──────────────────────────────────────────────────────────────────────────┐
│                        GUTSCHRIFT-BEISPIEL                                │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                            │
│  Spalte:  [1]      [3]           [5]         [7]         [8]             │
│           Datum    Text          Gutschrift  Lastschrift Valuta          │
│                                                                            │
│  Werte:   28.01.25 GUTSCHRIFT    350.00      (leer)      28.01.25        │
│                                                                            │
│                    └────────┘    └──────┘    └──────┘                    │
│                    Typ           Betrag      Leer!                        │
│                                                                            │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │ AUSWERTUNG:                                                       │  │
│  ├───────────────────────────────────────────────────────────────────┤  │
│  │ ✓ Gutschrift (Spalte 5):  350.00 → EINGEHENDE Zahlung: +350.00   │  │
│  │ ✓ Lastschrift (Spalte 7): LEER → Keine ausgehende Zahlung        │  │
│  │                                                                    │  │
│  │ → Transaktionstyp: GUTSCHRIFT (Credit)                           │  │
│  │ → Betrag: +350.00 CHF                                             │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│                                                                            │
└──────────────────────────────────────────────────────────────────────────┘
```

---

## 🎯 Implementierungs-Empfehlungen

### Python-Code für DataExtractor

```python
class DataExtractor:
    def extract_transaction(self, row: pd.Series, metadata: FileMetadata) -> Optional[Transaction]:
        """Extrahiert eine Transaktion aus einer Tabellenzeile."""

        # 1. Prüfe, ob es eine Kontostand-Zeile ist (überspringen!)
        if self.is_balance_row(row):
            return None

        # 2. Extrahiere Datum
        datum = self._get_date(row, column=1)
        if not datum:
            return None  # Keine Transaktion ohne Datum

        # 3. Extrahiere Beschreibung
        text = self._get_text(row, column=3)

        # 4. Extrahiere Gutschrift (Spalte 5)
        gutschrift_str = self._get_column_value(row, column=5)
        gutschrift = self.parse_amount(gutschrift_str)

        # 5. Extrahiere Lastschrift (Spalte 7)
        lastschrift_str = self._get_column_value(row, column=7)
        lastschrift = self.parse_amount(lastschrift_str)

        # 6. Prüfe, ob mindestens ein Betrag vorhanden ist
        if not gutschrift and not lastschrift:
            return None  # Keine gültige Transaktion

        # 7. Extrahiere Saldo (Spalte 9-10, kann gesplittet sein)
        saldo = self._parse_split_saldo(row, col1=9, col2=10)

        # 8. Erstelle Transaction-Objekt
        return Transaction(
            datum=datum,
            text=text or "",
            gutschrift=gutschrift,
            lastschrift=lastschrift,
            saldo=saldo,
            source_file=metadata.filename,
            iban=metadata.iban
        )

    def is_balance_row(self, row: pd.Series) -> bool:
        """Prüft, ob eine Zeile eine Kontostand-Zeile ist."""
        text = str(row[3]).lower() if 3 in row.index else ""

        # Keyword-Check
        if 'kontostand' in text:
            return True

        # Kein Betrag in Gutschrift/Lastschrift
        gutschrift = self._get_column_value(row, column=5)
        lastschrift = self._get_column_value(row, column=7)

        return not gutschrift and not lastschrift

    def _parse_split_saldo(self, row: pd.Series, col1: int, col2: int) -> Optional[Decimal]:
        """Parst Saldo, der über zwei Spalten verteilt sein kann."""
        part1 = str(row[col1]).strip() if col1 in row.index and pd.notna(row[col1]) else ""
        part2 = str(row[col2]).strip() if col2 in row.index and pd.notna(row[col2]) else ""

        if part1 and part2:
            # Kombiniere: "7" + "427.87" → "7'427.87"
            combined = f"{part1}'{part2}"
            return self.parse_amount(combined)
        elif part2:
            # Nur Teil 2 vorhanden
            return self.parse_amount(part2)
        else:
            return None

    def _get_column_value(self, row: pd.Series, column: int) -> Optional[str]:
        """Holt Wert aus einer bestimmten Spalte."""
        if column in row.index and pd.notna(row[column]):
            value = str(row[column]).strip()
            if value and value.lower() not in ['none', 'nan', '']:
                return value
        return None
```

---

## ✅ Zusammenfassung

| Aspekt | Details |
|--------|---------|
| **Gutschrift** | Spalte [5] - Eingehende Zahlungen (Credit) |
| **Lastschrift** | Spalte [7] - Ausgehende Zahlungen (Debit) |
| **Erkennung** | Spaltenbasiert (primär), Keyword-basiert (fallback) |
| **Kontostand** | Kein Betrag in Spalte 5 & 7, oder "Kontostand" im Text |
| **Saldo** | Spalte [9-10], kann gesplittet sein! |
| **Datum** | Spalte [1] - Buchungsdatum (DD.MM.YY) |
| **Valuta** | Spalte [8] - Wertstellungsdatum |
| **Besonderheit** | Nur EINE der beiden Spalten ist normalerweise gefüllt |

---

## 📌 Wichtige Hinweise

1. **Niemals beide Spalten gleichzeitig gefüllt** (in normalen Fällen)
   - Wenn doch: Fehlerhafte Extraktion oder Sonderfall

2. **Kontostand-Zeilen MÜSSEN gefiltert werden**
   - Erste Zeile: Eröffnungssaldo
   - Letzte Zeile: Schlusssaldo
   - Keyword: "Kontostand"

3. **Saldo-Parsing ist komplex**
   - Kann über 2 Spalten verteilt sein
   - Tausender-Trennzeichen beachten

4. **Mehrzeilige Transaktionen**
   - Betrag steht NUR in erster Zeile
   - Folgezeilen haben leere Betrags-Spalten

5. **Header steht am Ende der Seite**
   - Nicht am Anfang!
   - Zeile 19 auf Seite 1 (typisch)

---

*Erstellt am: 26. Januar 2026*
*Analysiert: REP_P_CH3109000000873736691_1108294718_0_2025020103101650.pdf*
