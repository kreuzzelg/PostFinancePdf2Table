"""
Koordinatenbasierter Extractor für PostFinance PDFs
Verwendet X/Y-Koordinaten statt Tabellen-Struktur
"""
import re
from datetime import datetime, date
from decimal import Decimal
from typing import List, Optional, Dict, Tuple
from collections import defaultdict
import pdfplumber

from models.transaction import Transaction
from models.file_metadata import FileMetadata
from utils.logger import logger


class CoordinateBasedExtractor:
    """
    Extrahiert Transaktionen basierend auf X/Y-Koordinaten der Wörter.

    PostFinance PDFs haben keine echten Tabellen-Linien, sondern
    verwenden feste X-Positionen für Spalten.

    Typische X-Koordinaten (ungefähr):
        X=60-70:   Datum (Buchungsdatum)
        X=110-240: Text (Beschreibung)
        X=300-360: Gutschrift (eingehende Zahlungen)
        X=390-420: Lastschrift (ausgehende Zahlungen)
        X=440-460: Valuta (Wertstellungsdatum)
        X=520-540: Saldo
    """

    # X-Koordinaten-Bereiche für Spalten (in Punkten)
    COL_DATUM_X = (60, 90)        # Buchungsdatum
    COL_TEXT_X = (110, 250)       # Beschreibung
    COL_GUTSCHRIFT_X = (290, 370) # Eingehende Zahlungen
    COL_LASTSCHRIFT_X = (380, 430)# Ausgehende Zahlungen
    COL_VALUTA_X = (435, 470)     # Wertstellungsdatum
    COL_SALDO_X = (510, 560)      # Kontostand

    def __init__(self):
        """Initialisiert den Extractor."""
        self.date_pattern = re.compile(r'\b\d{2}\.\d{2}\.\d{2}\b')
        self.amount_pattern = re.compile(r"[\d\s']+\.\d{2}")

    def extract_transactions(
        self,
        pdf_path: str,
        metadata: FileMetadata
    ) -> List[Transaction]:
        """
        Extrahiert Transaktionen aus PDF basierend auf Koordinaten.

        Args:
            pdf_path: Pfad zur PDF-Datei
            metadata: Metadaten der Datei

        Returns:
            Liste von Transaction-Objekten
        """
        transactions = []
        last_known_date = None  # Tracking für Zeilen ohne Datum

        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    logger.debug(f"Verarbeite Seite {page_num}/{len(pdf.pages)}")

                    # Extrahiere Transaktionen von dieser Seite mit last_known_date
                    page_transactions, last_known_date = self._extract_from_page(
                        page, metadata, page_num, last_known_date
                    )
                    transactions.extend(page_transactions)

        except Exception as e:
            logger.error(f"Fehler beim Lesen der PDF: {e}")
            return []

        logger.info(f"{metadata.filename}: {len(transactions)} Transaktion(en) extrahiert")
        return transactions

    def _extract_from_page(
        self,
        page,
        metadata: FileMetadata,
        page_num: int,
        last_known_date: Optional[date] = None
    ) -> Tuple[List[Transaction], Optional[date]]:
        """
        Extrahiert Transaktionen von einer Seite.

        Args:
            page: pdfplumber page object
            metadata: FileMetadata
            page_num: Seitennummer
            last_known_date: Letztes bekanntes Datum von vorheriger Seite

        Returns:
            Tuple (Transaktionen, letztes bekanntes Datum)
        """

        # Extrahiere alle Wörter mit Koordinaten
        words = page.extract_words(
            x_tolerance=3,
            y_tolerance=3,
            keep_blank_chars=False
        )

        if not words:
            logger.debug(f"Seite {page_num}: Keine Wörter gefunden")
            return [], last_known_date

        # Gruppiere Wörter nach Y-Koordinate (Zeilen)
        lines = self._group_words_into_lines(words)

        # Extrahiere Transaktionen mit Last-Known-Date Tracking und mehrzeiligem Text
        transactions = []
        current_date = last_known_date
        sorted_y_coords = sorted(lines.keys())

        i = 0
        while i < len(sorted_y_coords):
            y_coord = sorted_y_coords[i]
            line_words = lines[y_coord]

            transaction, new_date = self._parse_line_as_transaction(
                line_words, metadata, y_coord, current_date
            )

            # Wenn neues Datum gefunden, aktualisiere current_date
            if new_date:
                current_date = new_date

            if transaction:
                # Sammle mehrzeilige Text-Fortsetzungen
                additional_text = []
                j = i + 1
                empty_lines_count = 0
                max_empty_lines = 2  # Stoppe erst nach 2 aufeinanderfolgenden leeren Zeilen

                while j < len(sorted_y_coords):
                    next_y = sorted_y_coords[j]
                    next_line_words = lines[next_y]

                    # Prüfe, ob dies eine Fortsetzungszeile ist
                    continuation_result = self._get_continuation_text(next_line_words)

                    if continuation_result == False:
                        # Nächste Transaktion gefunden (hat Datum oder Betrag)
                        break

                    if continuation_result is None:
                        # Leere Zeile (kein Text in Text-Spalte)
                        empty_lines_count += 1
                        if empty_lines_count >= max_empty_lines:
                            # Zu viele leere Zeilen hintereinander → Ende
                            break
                        j += 1
                        continue

                    # Text gefunden → Reset empty line counter
                    empty_lines_count = 0
                    additional_text.append(continuation_result)
                    j += 1

                # Füge zusätzlichen Text zur Transaktion hinzu
                if additional_text:
                    full_text = transaction.text + ' ' + ' '.join(additional_text)
                    transaction.text = full_text.strip()
                    logger.debug(f"Mehrzeiliger Text: {len(additional_text)} Fortsetzungszeile(n)")

                transactions.append(transaction)
                i = j  # Springe über die verarbeiteten Fortsetzungszeilen
            else:
                i += 1

        logger.debug(f"Seite {page_num}: {len(transactions)} Transaktion(en)")
        return transactions, current_date

    def _group_words_into_lines(self, words: List[Dict]) -> Dict[float, List[Dict]]:
        """
        Gruppiert Wörter nach Y-Koordinate (Zeilen).

        Args:
            words: Liste von Wort-Dictionaries mit x0, top, text, etc.

        Returns:
            Dictionary {y_coord: [word1, word2, ...]}
        """
        lines = defaultdict(list)
        y_tolerance = 3  # Punkte

        for word in words:
            y_rounded = round(word['top'] / y_tolerance) * y_tolerance
            lines[y_rounded].append({
                'x0': word['x0'],
                'x1': word['x1'],
                'top': word['top'],
                'text': word['text']
            })

        # Sortiere Wörter in jeder Zeile nach X-Koordinate
        for y in lines:
            lines[y] = sorted(lines[y], key=lambda w: w['x0'])

        return dict(lines)

    def _parse_line_as_transaction(
        self,
        line_words: List[Dict],
        metadata: FileMetadata,
        y_coord: float,
        last_known_date: Optional[date] = None
    ) -> Tuple[Optional[Transaction], Optional[date]]:
        """
        Parst eine Zeile als Transaktion basierend auf X-Koordinaten.

        Args:
            line_words: Wörter in dieser Zeile (sortiert nach X)
            metadata: Metadaten
            y_coord: Y-Koordinate (für Logging)
            last_known_date: Letztes bekanntes Datum (für Zeilen ohne Datum)

        Returns:
            Tuple (Transaction oder None, neues Datum oder None)
        """
        # 1. Extrahiere Datum (X=60-90) - falls vorhanden
        datum_str = self._extract_field_by_x(line_words, self.COL_DATUM_X, self.date_pattern)
        datum_parsed = None
        new_date = None

        if datum_str:
            datum_parsed = self._parse_date(datum_str)
            if datum_parsed:
                new_date = datum_parsed  # Merke neues Datum
                logger.debug(f"Y={y_coord}: Neues Datum gefunden: {datum_parsed}")

        # Wenn kein Datum in dieser Zeile, verwende last_known_date
        if not datum_parsed:
            datum_parsed = last_known_date

        # 2. Extrahiere Text/Beschreibung (X=110-250)
        text_words = self._extract_words_in_range(line_words, self.COL_TEXT_X)
        text = ' '.join([w['text'] for w in text_words]) if text_words else ""

        # Filter Header-Zeilen, Kontostand, IBAN-Zeilen, Total-Zeilen
        if self._is_non_transaction_line(text, line_words):
            return None, new_date

        # 3. Extrahiere Gutschrift (X=290-370) - gesplittet handhaben
        gutschrift_words = self._extract_words_in_range(line_words, self.COL_GUTSCHRIFT_X)
        gutschrift = self._parse_split_amount(gutschrift_words) if gutschrift_words else None

        # 4. Extrahiere Lastschrift (X=380-430) - gesplittet handhaben
        lastschrift_words = self._extract_words_in_range(line_words, self.COL_LASTSCHRIFT_X)
        lastschrift = self._parse_split_amount(lastschrift_words) if lastschrift_words else None

        # 5. Filter Total-Zeilen: Zeilen mit sowohl Gutschrift ALS AUCH Lastschrift
        # (normale Transaktionen haben nur einen der beiden Beträge)
        if gutschrift and lastschrift:
            logger.debug(f"Y={y_coord}: Total-Zeile erkannt (beide Beträge vorhanden) - übersprungen")
            return None, new_date

        # 6. Prüfe, ob mindestens ein Betrag vorhanden ist
        if not gutschrift and not lastschrift:
            logger.debug(f"Y={y_coord}: Kein Betrag gefunden")
            return None, new_date

        # 7. Wenn kein Datum verfügbar (weder aktuell noch last_known), überspringe
        if not datum_parsed:
            logger.warning(f"Y={y_coord}: Transaktion ohne Datum - übersprungen")
            return None, new_date

        # 8. Extrahiere Saldo (X=510-560)
        saldo_words = self._extract_words_in_range(line_words, self.COL_SALDO_X)
        saldo = self._parse_split_amount(saldo_words) if saldo_words else None

        # 9. Erstelle Transaction
        logger.debug(
            f"Y={y_coord}: Transaktion - Datum={datum_parsed}, "
            f"G={gutschrift}, L={lastschrift}, Text={text[:30]}"
        )

        transaction = Transaction(
            datum=datum_parsed,
            text=text.strip(),
            gutschrift=gutschrift,
            lastschrift=lastschrift,
            saldo=saldo,
            source_file=metadata.filename,
            iban=metadata.iban
        )

        return transaction, new_date

    def _get_continuation_text(self, line_words: List[Dict]):
        """
        Prüft, ob eine Zeile eine Text-Fortsetzung ist (kein Datum, kein Betrag).

        Args:
            line_words: Wörter in der Zeile

        Returns:
            - False: Nächste Transaktion gefunden (hat Datum oder Betrag)
            - None: Leere Zeile (kein Text in Text-Spalte)
            - str: Text der Fortsetzungszeile
        """
        # Prüfe, ob Zeile ein Datum hat (dann ist es neue Transaktion)
        has_date = any(
            60 <= w['x0'] <= 90 and self.date_pattern.search(w['text'])
            for w in line_words
        )
        if has_date:
            return False  # Neue Transaktion → sofort stoppen

        # Prüfe, ob Zeile einen Betrag hat (Gutschrift oder Lastschrift)
        has_amount = any(
            (290 <= w['x0'] <= 370 or 380 <= w['x0'] <= 430) and self.amount_pattern.search(w['text'])
            for w in line_words
        )
        if has_amount:
            return False  # Neue Transaktion → sofort stoppen

        # Extrahiere Text aus der Text-Spalte (X=110-250)
        text_words = self._extract_words_in_range(line_words, self.COL_TEXT_X)
        if not text_words:
            # Keine Text-Wörter = leere Zeile
            return None

        text = ' '.join([w['text'] for w in text_words]).strip()

        # Leerer Text = leere Zeile
        if not text:
            return None

        return text

    def _is_non_transaction_line(self, text: str, line_words: List[Dict]) -> bool:
        """
        Prüft, ob eine Zeile keine Transaktion ist.

        Filtert:
        - Kontostand-Zeilen
        - IBAN-Header (z.B. "87-373669-1")
        - Total-Zeilen
        - Seitenköpfe mit Datum im Lastschrift-Bereich
        """
        text_lower = text.lower()

        # Filter Kontostand
        if 'kontostand' in text_lower:
            return True

        # Filter IBAN-Header (enthält IBAN-ähnliche Muster)
        if re.match(r'^\d{2}-\d{6}-\d$', text):
            return True

        # Filter Total-Zeilen
        if text_lower.startswith('total'):
            return True

        # Filter Header-Zeilen (z.B. "Datum Text Gutschrift")
        if 'gutschrift' in text_lower and 'lastschrift' in text_lower:
            return True

        # Filter leere Text-Zeilen mit Datum im Lastschrift-Bereich
        # (Das passiert bei Seitenumbrüchen)
        if not text or len(text.strip()) == 0:
            # Prüfe ob im Lastschrift-Bereich ein Datum steht (Seitenkopf)
            for word in line_words:
                if 380 <= word['x0'] <= 430:
                    if self.date_pattern.search(word['text']):
                        return True

        return False

    def _extract_field_by_x(
        self,
        line_words: List[Dict],
        x_range: tuple,
        pattern: re.Pattern = None
    ) -> Optional[str]:
        """
        Extrahiert ein Feld aus einer Zeile basierend auf X-Bereich.

        Args:
            line_words: Wörter in der Zeile
            x_range: (x_min, x_max) Tuple
            pattern: Optional regex pattern für Validierung

        Returns:
            Erstes passendes Wort oder None
        """
        x_min, x_max = x_range

        for word in line_words:
            if x_min <= word['x0'] <= x_max:
                if pattern is None or pattern.search(word['text']):
                    return word['text']

        return None

    def _extract_words_in_range(
        self,
        line_words: List[Dict],
        x_range: tuple
    ) -> List[Dict]:
        """
        Extrahiert alle Wörter in einem X-Bereich.

        Args:
            line_words: Wörter in der Zeile
            x_range: (x_min, x_max) Tuple

        Returns:
            Liste von Wörtern im Bereich
        """
        x_min, x_max = x_range
        return [w for w in line_words if x_min <= w['x0'] <= x_max]

    def _parse_split_amount(self, words: List[Dict]) -> Optional[Decimal]:
        """
        Parst Betrag, der über mehrere Wörter verteilt sein kann.

        Beispiele:
        - "6" und "474.57" → 6'474.57
        - "1" und "056.60" → 1'056.60
        - "29.95" → 29.95
        """
        if not words:
            return None

        # Wenn nur ein Wort, direkt parsen
        if len(words) == 1:
            return self._parse_amount(words[0]['text'])

        # Wenn mehrere Wörter, versuche zu kombinieren
        # Erstes Wort könnte Tausender sein (1-3 Ziffern)
        if len(words) >= 2:
            first = words[0]['text'].strip()
            second = words[1]['text'].strip()

            # Prüfe, ob erstes nur Ziffern ist (Tausender-Teil)
            if first.isdigit() and len(first) <= 3:
                # Prüfe ob zweites ein Betrag ist (z.B. "056.60" oder "474.57")
                if '.' in second or second.replace('.', '').isdigit():
                    combined = f"{first}'{second}"
                    result = self._parse_amount(combined)
                    if result:
                        logger.debug(f"Gesplitteter Betrag: '{first}' + '{second}' → {result}")
                        return result

        # Wenn mehr als 2 Wörter, versuche alle zu kombinieren
        if len(words) > 2:
            # Versuche alle als ein Betrag zu parsen
            all_text = ''.join([w['text'] for w in words])
            result = self._parse_amount(all_text)
            if result:
                return result

        # Fallback: Alle mit Leerzeichen zusammen
        combined = ' '.join([w['text'] for w in words])
        return self._parse_amount(combined)

    def _parse_date(self, date_str: str) -> Optional[date]:
        """Parst Datum im Format DD.MM.YY."""
        if not date_str:
            return None

        try:
            return datetime.strptime(date_str, "%d.%m.%y").date()
        except ValueError:
            return None

    def _parse_amount(self, amount_str: str) -> Optional[Decimal]:
        """
        Parst Geldbetrag.

        Formate: 1'500.00, 1 500.00, 1500.00
        """
        if not amount_str:
            return None

        try:
            # Entferne Tausender-Trennzeichen
            cleaned = amount_str.replace("'", "").replace(" ", "")

            # Prüfe, ob es wie ein Betrag aussieht
            if not self.amount_pattern.search(amount_str):
                return None

            return Decimal(cleaned)
        except Exception:
            return None
