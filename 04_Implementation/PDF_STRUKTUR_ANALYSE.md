# PostFinance PDF Struktur-Analyse

**Analysierte Datei:** `REP_P_CH3109000000873736691_1108294718_0_2025020103101650.pdf`

---

## 📄 Gesamt-Übersicht

```
┌────────────────────────────────────────────────────────────────┐
│                     PostFinance Kontoauszug                     │
│                                                                  │
│  Datei: REP_P_CH3109000000873736691_1108294718_0_2025...pdf   │
│  Format: PDF 1.7                                                │
│  Seiten: 14                                                     │
│  Seitengröße: 595.3 x 841.9 Punkte (A4)                       │
└────────────────────────────────────────────────────────────────┘
```

---

## 🔍 Seite 1 - Detaillierte Struktur

```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃                              SEITE 1 (Erste Seite)                        ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

╔════════════════════════════════════════════════════════════════════════╗
║  [1] HEADER - Bank Information                          (Zeile 1-5)    ║
╠════════════════════════════════════════════════════════════════════════╣
║                                                                          ║
║  PostFinance AG                                                         ║
║  Sie werden betreut von                                                 ║
║  Franziska Notter und Team                                             ║
║  Telefon +41 58 448 14 14                                              ║
║  www.postfinance.ch                                                     ║
║                                                                          ║
╚════════════════════════════════════════════════════════════════════════╝

╔════════════════════════════════════════════════════════════════════════╗
║  [2] ADRESSE - Kundeninformation                        (Zeile 6-7)    ║
╠════════════════════════════════════════════════════════════════════════╣
║                                                                          ║
║  Ni Cheng und Yu Min                                                    ║
║  Mellingen                                                              ║
║                                                                          ║
╚════════════════════════════════════════════════════════════════════════╝

╔════════════════════════════════════════════════════════════════════════╗
║  [3] ERÖFFNUNGSSALDO                                    (Zeile 8)      ║
╠════════════════════════════════════════════════════════════════════════╣
║                                                                          ║
║  31.12.24 Kontostand 7 591.09                                          ║
║  └─────┘            └──────┘                                           ║
║   Datum              Betrag                                             ║
║                                                                          ║
╚════════════════════════════════════════════════════════════════════════╝

╔════════════════════════════════════════════════════════════════════════╗
║  [4] TRANSAKTIONEN - Mehrzeilig                        (Zeile 9-25)    ║
╠════════════════════════════════════════════════════════════════════════╣
║                                                                          ║
║  ┌──────────────────────────────────────────────────────────────────┐  ║
║  │ Transaktion 1: KAUF/DIENSTLEISTUNG (mehrzeilig)                 │  ║
║  ├──────────────────────────────────────────────────────────────────┤  ║
║  │ 01.01.25 KAUF/DIENSTLEISTUNG VOM 31.12.2024    29.90  31.12.24 │  ║
║  │ KARTEN NR. XXXX4146                                              │  ║
║  │ ALPAMARE                                                         │  ║
║  │ PFÄFFIKON (CH)                                                   │  ║
║  └──────────────────────────────────────────────────────────────────┘  ║
║                                                                          ║
║  ┌──────────────────────────────────────────────────────────────────┐  ║
║  │ Transaktion 2: KAUF/DIENSTLEISTUNG                              │  ║
║  ├──────────────────────────────────────────────────────────────────┤  ║
║  │ KAUF/DIENSTLEISTUNG VOM 31.12.2024             19.87  31.12.24 │  ║
║  │ KARTEN NR. XXXX4146                                              │  ║
║  │ BP TANKSTELLE MAIENFELD                                          │  ║
║  │ MAIENFELD (CH)                                                   │  ║
║  │ TREIBSTOFF 19.87                                                 │  ║
║  └──────────────────────────────────────────────────────────────────┘  ║
║                                                                          ║
║  ┌──────────────────────────────────────────────────────────────────┐  ║
║  │ Transaktion 3: KAUF/DIENSTLEISTUNG mit Saldo                    │  ║
║  ├──────────────────────────────────────────────────────────────────┤  ║
║  │ KAUF/DIENSTLEISTUNG VOM 31.12.2024         113.45  31.12.24     │  ║
║  │                                                     7 427.87  ◄──│─ SALDO
║  │ KARTEN NR. XXXX4146                                              │  ║
║  │ GRATANK AG                                                       │  ║
║  │ NESSELNBACH (CH)                                                 │  ║
║  │ TREIBSTOFF 113.45                                                │  ║
║  └──────────────────────────────────────────────────────────────────┘  ║
║                                                                          ║
║  ┌──────────────────────────────────────────────────────────────────┐  ║
║  │ Transaktion 4: KONTOÜBERTRAG                                    │  ║
║  ├──────────────────────────────────────────────────────────────────┤  ║
║  │ 02.01.25 KONTOÜBERTRAG AUF                 953.30  02.01.25     │  ║
║  │                                                     6 474.57  ◄──│─ SALDO
║  │ CH1709000000918830497                                            │  ║
║  │ EUR 1'000.00 ZUM KURS VON 0.9533                                │  ║
║  └──────────────────────────────────────────────────────────────────┘  ║
║                                                                          ║
║  ┌──────────────────────────────────────────────────────────────────┐  ║
║  │ Transaktion 5: LASTSCHRIFT                                       │  ║
║  ├──────────────────────────────────────────────────────────────────┤  ║
║  │ 03.01.25 LASTSCHRIFT                            29.95  03.01.25 │  ║
║  │ CH7330000003310800141                                            │  ║
║  │ COOP MOBILE                                                      │  ║
║  │ CONTACT CENTER                                                   │  ║
║  │ 3050 BERN                                                        │  ║
║  └──────────────────────────────────────────────────────────────────┘  ║
║                                                                          ║
╚════════════════════════════════════════════════════════════════════════╝

╔════════════════════════════════════════════════════════════════════════╗
║  [5] ADRESSBLOCK (Rechts)                             (Zeile 31-40)    ║
╠════════════════════════════════════════════════════════════════════════╣
║                                                                          ║
║  00.820000                                                              ║
║  ED                                                                     ║
║  65600                                                                  ║
║  Post CH AG                                                             ║
║  P.P.                                                                   ║
║  CH-4808 Zofingen A-PRIORITY                                           ║
║  Herr Cheng Ni und                                                     ║
║  Frau Min Yu                                                            ║
║  Kreuzzelgstrasse 10                                                   ║
║  5507 Mellingen                                                         ║
║                                                                          ║
╚════════════════════════════════════════════════════════════════════════╝

╔════════════════════════════════════════════════════════════════════════╗
║  [6] FOOTER - Dokument-Informationen                   (Zeile 41-47)   ║
╠════════════════════════════════════════════════════════════════════════╣
║                                                                          ║
║  Privatkonto                                                            ║
║  Seite: 1 / 14                                                         ║
║  Kontoauszug 01.01.2025 - 31.01.2025 Datum: 01.02.2025                ║
║  IBAN CH31 0900 0000 8737 3669 1 CHF                                   ║
║  Kontonummer 87-373669-1                                               ║
║  BIC POFICHBEXXX                                                        ║
║  Datum Text Gutschrift Lastschrift Valuta Saldo  ◄── TABELLEN-HEADER  ║
║                                                                          ║
╚════════════════════════════════════════════════════════════════════════╝
```

---

## 🔍 Seite 2 - Fortsetzung der Transaktionen

```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃                          SEITE 2 (Folgeseite)                             ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

╔════════════════════════════════════════════════════════════════════════╗
║  [1] TRANSAKTIONEN (Fortsetzung)                       (Zeile 1-45)    ║
╠════════════════════════════════════════════════════════════════════════╣
║                                                                          ║
║  ┌──────────────────────────────────────────────────────────────────┐  ║
║  │ Transaktion 6: LASTSCHRIFT (Versicherung)                       │  ║
║  ├──────────────────────────────────────────────────────────────────┤  ║
║  │ 03.01.25 LASTSCHRIFT                         1 056.60  03.01.25 │  ║
║  │ CH8830000001600011259                                            │  ║
║  │ CSS KRANKEN-VERSICHERUNG AG                                      │  ║
║  │ TRIBSCHENSTRASSE 21                                              │  ║
║  │ 6002 LUZERN                                                      │  ║
║  └──────────────────────────────────────────────────────────────────┘  ║
║                                                                          ║
║  ┌──────────────────────────────────────────────────────────────────┐  ║
║  │ Transaktion 7: LASTSCHRIFT (Versicherung)                       │  ║
║  ├──────────────────────────────────────────────────────────────────┤  ║
║  │ LASTSCHRIFT                                    306.60  03.01.25 │  ║
║  │ CH0230000002319545324                                            │  ║
║  │ HELSANA VERSICHERUNGEN AG                                        │  ║
║  │ ZÜRICHSTRASSE 130                                                │  ║
║  │ 8600 DÜBENDORF                                                   │  ║
║  └──────────────────────────────────────────────────────────────────┘  ║
║                                                                          ║
║  ┌──────────────────────────────────────────────────────────────────┐  ║
║  │ Transaktion 8: LASTSCHRIFT (Banküberweisung)                    │  ║
║  ├──────────────────────────────────────────────────────────────────┤  ║
║  │ LASTSCHRIFT                                    250.00  03.01.25 │  ║
║  │ UBS SWITZERLAND AG (FORMERLY                                     │  ║
║  │ CREDIT SUISSE)                                                   │  ║
║  │ BAHNHOFSTRASSE 45                                                │  ║
║  │ 8001 ZÜRICH                                                      │  ║
║  │ CH2031000071007911000                                            │  ║
║  │ BALLETTSCHULE S.WEISSBARTH                                       │  ║
║  │ NEUMARKTPLATZ 10                                                 │  ║
║  │ 5200 BRUGG AG                                                    │  ║
║  │ SENDER REFERENZ:                                                 │  ║
║  │ 20250102000800776204317                                          │  ║
║  └──────────────────────────────────────────────────────────────────┘  ║
║                                                                          ║
║  ┌──────────────────────────────────────────────────────────────────┐  ║
║  │ Transaktion 9: TWINT GELD SENDEN                                │  ║
║  ├──────────────────────────────────────────────────────────────────┤  ║
║  │ TWINT GELD SENDEN VOM 03.01.2025               169.00  03.01.25 │  ║
║  │ AN TELEFON-NR. +41764521499                                      │  ║
║  │ ,                                                                │  ║
║  └──────────────────────────────────────────────────────────────────┘  ║
║                                                                          ║
║  ┌──────────────────────────────────────────────────────────────────┐  ║
║  │ Transaktion 10: TWINT KAUF                                       │  ║
║  ├──────────────────────────────────────────────────────────────────┤  ║
║  │ TWINT KAUF/DIENSTLEISTUNG VOM                   53.40  03.01.25 │  ║
║  │ 03.01.2025                                                       │  ║
║  │ DIGITEC GALAXUS                                                  │  ║
║  │ ZÜRICH                                                           │  ║
║  └──────────────────────────────────────────────────────────────────┘  ║
║                                                                          ║
║  ┌──────────────────────────────────────────────────────────────────┐  ║
║  │ Transaktion 11: TWINT KAUF                                       │  ║
║  ├──────────────────────────────────────────────────────────────────┤  ║
║  │ TWINT KAUF/DIENSTLEISTUNG VOM                   22.05  03.01.25 │  ║
║  │ 03.01.2025                                                       │  ║
║  │ GALAXUS MOBILE                                                   │  ║
║  │ ZÜRICH                                                           │  ║
║  └──────────────────────────────────────────────────────────────────┘  ║
║                                                                          ║
║  ┌──────────────────────────────────────────────────────────────────┐  ║
║  │ Transaktion 12: KAUF/DIENSTLEISTUNG (EUR)                       │  ║
║  ├──────────────────────────────────────────────────────────────────┤  ║
║  │ KAUF/DIENSTLEISTUNG VOM 02.01.2025              73.37  02.01.25 │  ║
║  │ EUR 75.90 ZUM KURS VON 0.9524                                    │  ║
║  │ BETRAG IN KONTOWÄHRUNG 72.29                                     │  ║
║  │ 1.5% BEARBEITUNGSZUSCHLAG 1.08                                   │  ║
║  │ KARTEN NR. XXXX4138                                              │  ║
║  │ DM DROGERIE MARKT                                                │  ║
║  │ BAD SAECKINGE                                                    │  ║
║  │ DEUTSCHLAND                                                      │  ║
║  └──────────────────────────────────────────────────────────────────┘  ║
║                                                                          ║
╚════════════════════════════════════════════════════════════════════════╝
```

---

## 📊 Transaktions-Struktur (Detailliert)

### Anatomie einer einzelnen Transaktion:

```
┌─────────────────────────────────────────────────────────────────────┐
│                   TRANSAKTION (Mehrzeilige Struktur)                │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  Zeile 1: [Datum] [Typ/Beschreibung] [Betrag] [Valuta] [Saldo?]   │
│           └─────┘ └────────────────┘ └─────┘ └──────┘ └───────┘    │
│           8 Zeichen  Variable Länge  Dezimal  8 Zeichen Optional    │
│           DD.MM.YY                   mit .'   DD.MM.YY              │
│                                                                       │
│  Zeile 2-n: Zusätzliche Informationen (mehrzeilig)                  │
│             - IBAN/Kontonummer                                       │
│             - Empfängername                                          │
│             - Adresse (Straße)                                       │
│             - Adresse (PLZ/Ort)                                      │
│             - Referenznummer                                         │
│             - Kartennummer (bei Kartenzahlungen)                     │
│             - Währungsumrechnungen (bei Fremdwährung)                │
│                                                                       │
│  [Leerzeile] = Ende der Transaktion                                 │
│                                                                       │
└─────────────────────────────────────────────────────────────────────┘
```

### Beispiele verschiedener Transaktionstypen:

```
┌──────────────────────────────────────────────────────────────────────┐
│ TYP 1: Einfache Kartenzahlung (4 Zeilen)                            │
├──────────────────────────────────────────────────────────────────────┤
│ 01.01.25 KAUF/DIENSTLEISTUNG VOM 31.12.2024    29.90  31.12.24     │
│ KARTEN NR. XXXX4146                                                  │
│ ALPAMARE                                                             │
│ PFÄFFIKON (CH)                                                       │
│                                                                       │
│ ✓ Gutschrift: -                                                      │
│ ✓ Lastschrift: 29.90                                                │
│ ✓ Saldo: Nicht angegeben                                            │
└──────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│ TYP 2: Kartenzahlung mit Saldo (6 Zeilen)                           │
├──────────────────────────────────────────────────────────────────────┤
│ KAUF/DIENSTLEISTUNG VOM 31.12.2024         113.45  31.12.24         │
│                                                     7 427.87          │
│ KARTEN NR. XXXX4146                                                  │
│ GRATANK AG                                                           │
│ NESSELNBACH (CH)                                                     │
│ TREIBSTOFF 113.45                                                    │
│                                                                       │
│ ✓ Gutschrift: -                                                      │
│ ✓ Lastschrift: 113.45                                               │
│ ✓ Saldo: 7'427.87 (auf Zeile 2!)                                    │
└──────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│ TYP 3: Kontoübertrag mit Währung (4 Zeilen)                         │
├──────────────────────────────────────────────────────────────────────┤
│ 02.01.25 KONTOÜBERTRAG AUF                 953.30  02.01.25          │
│                                                     6 474.57          │
│ CH1709000000918830497                                                │
│ EUR 1'000.00 ZUM KURS VON 0.9533                                    │
│                                                                       │
│ ✓ Gutschrift: -                                                      │
│ ✓ Lastschrift: 953.30                                               │
│ ✓ Saldo: 6'474.57                                                    │
│ ✓ Währung: EUR → CHF                                                 │
└──────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│ TYP 4: Lastschrift mit Adresse (6 Zeilen)                           │
├──────────────────────────────────────────────────────────────────────┤
│ 03.01.25 LASTSCHRIFT                            29.95  03.01.25     │
│ CH7330000003310800141                                                │
│ COOP MOBILE                                                          │
│ CONTACT CENTER                                                       │
│ 3050 BERN                                                            │
│                                                                       │
│ ✓ Gutschrift: -                                                      │
│ ✓ Lastschrift: 29.95                                                │
│ ✓ Saldo: Nicht angegeben                                            │
│ ✓ IBAN: CH7330000003310800141                                       │
└──────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│ TYP 5: TWINT Zahlung (4 Zeilen)                                     │
├──────────────────────────────────────────────────────────────────────┤
│ TWINT KAUF/DIENSTLEISTUNG VOM                   53.40  03.01.25     │
│ 03.01.2025                                                           │
│ DIGITEC GALAXUS                                                      │
│ ZÜRICH                                                               │
│                                                                       │
│ ✓ Gutschrift: -                                                      │
│ ✓ Lastschrift: 53.40                                                │
│ ✓ Saldo: Nicht angegeben                                            │
│ ✓ Zahlmethode: TWINT                                                 │
└──────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│ TYP 6: Fremdwährung mit Gebühren (8 Zeilen)                         │
├──────────────────────────────────────────────────────────────────────┤
│ KAUF/DIENSTLEISTUNG VOM 02.01.2025              73.37  02.01.25     │
│ EUR 75.90 ZUM KURS VON 0.9524                                        │
│ BETRAG IN KONTOWÄHRUNG 72.29                                         │
│ 1.5% BEARBEITUNGSZUSCHLAG 1.08                                       │
│ KARTEN NR. XXXX4138                                                  │
│ DM DROGERIE MARKT                                                    │
│ BAD SAECKINGE                                                        │
│ DEUTSCHLAND                                                          │
│                                                                       │
│ ✓ Gutschrift: -                                                      │
│ ✓ Lastschrift: 73.37 CHF                                            │
│ ✓ Original: 75.90 EUR                                                │
│ ✓ Wechselkurs: 0.9524                                                │
│ ✓ Gebühr: 1.08 CHF (1.5%)                                           │
└──────────────────────────────────────────────────────────────────────┘
```

---

## 🔑 Wichtige Erkenntnisse für die Datenextraktion

### 1. Mehrzeilige Struktur
```
Problem: Transaktionen spannen sich über mehrere Zeilen
Lösung:  - Leerzeilen als Trennzeichen verwenden
         - Erste Zeile enthält Hauptinformationen
         - Folgezeilen sind Zusatzinformationen
```

### 2. Saldo-Position ist variabel
```
Problem: Saldo kann auf Zeile 1 oder Zeile 2 stehen
Lösung:  - Nach Betrags-Pattern suchen (z.B. "7 427.87")
         - Kann durch Leerzeichen getrennt sein (Tausender)
```

### 3. Kein fixer Tabellen-Header
```
Problem: Header steht ganz unten auf Seite 1 (Zeile 47)
         "Datum Text Gutschrift Lastschrift Valuta Saldo"
Lösung:  - Text-basierte Extraktion statt Header-Erkennung
         - Pattern-Matching für Datumsfelder (DD.MM.YY)
```

### 4. Betrags-Format
```
Format:  - Tausender-Trennung mit ' (Apostroph) oder Leerzeichen
         - Dezimalstellen mit . (Punkt)
         - Beispiele: "1 056.60", "7 427.87", "29.90"
Lösung:  - Regex für Beträge: \d+[\s']?\d+\.\d{2}
```

### 5. Datum-Format
```
Format:  DD.MM.YY (ohne Jahrhundert)
         Beispiel: "01.01.25", "31.12.24"
Lösung:  - 20YY für 2000-2099
```

### 6. Gutschrift vs. Lastschrift
```
Regel:   - Gutschrift = Eingehende Zahlung (selten im Sample)
         - Lastschrift = Ausgehende Zahlung (häufig)
         - Nur EINE der beiden Spalten ist gefüllt pro Transaktion
```

### 7. Kontostand-Zeilen
```
Regel:   Erste und letzte Zeile = Kontostand
         "31.12.24 Kontostand 7 591.09"
         → Kein Gutschrift/Lastschrift
         → Muss gefiltert werden!
```

---

## 📐 Layout-Übersicht (visuell)

```
┌─────────────────────────────────────────────────────────────────┐
│ PostFinance AG                                    Post CH AG     │ ◄─ Header
│ Betreuer Info                                     Adressblock    │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│ Kunde: Ni Cheng und Yu Min                                      │ ◄─ Kunde
│        Mellingen                                                 │
│                                                                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│ 31.12.24 Kontostand 7 591.09                                    │ ◄─ Eröffnungssaldo
│                                                                   │
│ ┌───────────────────────────────────────────────────────────┐  │
│ │ Transaktion 1                                             │  │
│ │ - Datum, Beschreibung, Betrag, Valuta, Saldo            │  │
│ │ - Zusatzinfos (mehrzeilig)                               │  │
│ └───────────────────────────────────────────────────────────┘  │
│                                                                   │
│ ┌───────────────────────────────────────────────────────────┐  │
│ │ Transaktion 2                                             │  │ ◄─ Transaktionen
│ │ ...                                                        │  │   (Hauptbereich)
│ └───────────────────────────────────────────────────────────┘  │
│                                                                   │
│ ┌───────────────────────────────────────────────────────────┐  │
│ │ Transaktion 3                                             │  │
│ │ ...                                                        │  │
│ └───────────────────────────────────────────────────────────┘  │
│                                                                   │
│ ... (mehrere Transaktionen) ...                                 │
│                                                                   │
├─────────────────────────────────────────────────────────────────┤
│ Privatkonto                           Seite: 1 / 14            │ ◄─ Footer
│ Kontoauszug 01.01.2025 - 31.01.2025  Datum: 01.02.2025        │
│ IBAN CH31 0900 0000 8737 3669 1 CHF                            │
│ Kontonummer 87-373669-1                                         │
│ BIC POFICHBEXXX                                                 │
│ Datum Text Gutschrift Lastschrift Valuta Saldo                 │ ◄─ Header (!)
└─────────────────────────────────────────────────────────────────┘
```

---

## 🎯 Herausforderungen für die Extraktion

| Herausforderung | Beschreibung | Aktueller Status |
|----------------|--------------|------------------|
| 🔴 Mehrzeilige Transaktionen | Jede Transaktion 3-10 Zeilen | ⚠️ Teilweise gelöst |
| 🟡 Variabler Saldo | Steht auf Zeile 1 oder 2 | ✅ Gelöst |
| 🟡 Header-Position | Ganz unten statt oben | ✅ Umgangen |
| 🟢 Datum-Format | DD.MM.YY konsistent | ✅ Gelöst |
| 🟢 Betrags-Format | Mit Tausender-Trennung | ✅ Gelöst |
| 🔴 Leerzeilen als Trenner | Nicht immer vorhanden | ⚠️ Heuristik |
| 🟡 Kontostand filtern | Erste/letzte Zeile | ✅ Gelöst |

---

## 📝 Zusammenfassung

**PDF-Typ:** PostFinance Privatkonto-Auszug
**Format:** Mehrzeiliges Text-basiertes Layout (keine sichtbaren Tabellenlinien)
**Besonderheit:** Header am Ende, mehrzeilige Transaktionen, variabler Saldo

**Für erfolgreiche Extraktion benötigt:**
- Text-basierte Tabellen-Extraktion (nicht linienbasiert)
- Mehrzeilige Text-Konsolidierung
- Flexible Pattern-Matching für Beträge
- Leerzeilen-Erkennung für Transaktionstrennung
- Kontostand-Filterung (erste/letzte Zeile)

---

*Erstellt am: 26. Januar 2026*
*Analysierte Datei: REP_P_CH3109000000873736691_1108294718_0_2025020103101650.pdf*
