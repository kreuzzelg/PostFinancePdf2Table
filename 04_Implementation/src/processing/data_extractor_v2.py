"""
Data Extractor V2 für PostFinance Transaktionsdaten
Spaltenbasierte Extraktion gemäß Analyse
"""
import re
import pandas as pd
from datetime import datetime, date
from decimal import Decimal, InvalidOperation
from typing import List, Optional

from models.transaction import Transaction
from models.file_metadata import FileMetadata
from utils.logger import logger


class DataExtractionError(Exception):
    """Fehler bei der Datenextraktion"""
    pass


class DataExtractorV2:
    """
    Extrahiert Transaktionsdaten basierend auf Spalten-Positionen.

    PostFinance PDF Struktur:
        Spalte [1]: Datum (DD.MM.YY)
        Spalte [3]: Text (Beschreibung)
        Spalte [5]: Gutschrift (eingehende Zahlungen)
        Spalte [7]: Lastschrift (ausgehende Zahlungen)
        Spalte [8]: Valuta (Wertstellungsdatum)
        Spalte [9-10]: Saldo (kann über 2 Spalten verteilt sein)
    """

    # Spalten-Positionen (0-basiert im DataFrame)
    COL_DATUM = 1
    COL_TEXT = 3
    COL_GUTSCHRIFT = 5
    COL_LASTSCHRIFT = 7
    COL_VALUTA = 8
    COL_SALDO_1 = 9
    COL_SALDO_2 = 10

    def __init__(self):
        """Initialisiert den DataExtractor."""
        self.date_pattern = re.compile(r'\d{2}\.\d{2}\.\d{2}')
        self.amount_pattern = re.compile(r"[\d\s']+\.\d{2}")

    def extract_transactions(
        self,
        tables: List[pd.DataFrame],
        metadata: FileMetadata
    ) -> List[Transaction]:
        """
        Extrahiert Transaktionen aus PDF-Tabellen.

        Args:
            tables: Liste von DataFrames (aus PDFParser)
            metadata: Metadaten der PDF-Datei

        Returns:
            Liste von Transaction-Objekten
        """
        transactions = []

        for table_idx, table in enumerate(tables):
            try:
                logger.debug(f"Verarbeite Tabelle {table_idx + 1}, Zeilen: {len(table)}")

                # Verarbeite jede Tabellenzeile
                for row_idx, row in table.iterrows():
                    transaction = self.extract_transaction_from_row(row, metadata, row_idx)

                    if transaction:
                        transactions.append(transaction)
                        logger.debug(
                            f"Transaktion extrahiert: {transaction.datum} - "
                            f"{'Gutschrift' if transaction.gutschrift else 'Lastschrift'} "
                            f"{transaction.gutschrift or transaction.lastschrift}"
                        )

            except Exception as e:
                logger.error(f"Fehler bei Tabellenverarbeitung: {e}")
                # Nicht abbrechen, weitermachen
                continue

        logger.info(
            f"{metadata.filename}: {len(transactions)} Transaktion(en) extrahiert"
        )

        return transactions

    def extract_transaction_from_row(
        self,
        row: pd.Series,
        metadata: FileMetadata,
        row_idx: int
    ) -> Optional[Transaction]:
        """
        Extrahiert eine Transaktion aus einer Zeile basierend auf Spalten-Position.

        Args:
            row: DataFrame-Zeile (aus pdfplumber Tabelle)
            metadata: Metadaten der Datei
            row_idx: Zeilen-Index (für Logging)

        Returns:
            Transaction-Objekt oder None
        """
        # 1. Prüfe, ob Zeile genug Spalten hat
        if len(row) < 8:
            logger.debug(f"Zeile {row_idx}: Zu wenige Spalten ({len(row)})")
            return None

        # 2. Prüfe auf Header-Zeile (überspringen)
        if self._is_header_row(row):
            logger.debug(f"Zeile {row_idx}: Header-Zeile übersprungen")
            return None

        # 3. Extrahiere Datum (Spalte 1)
        datum = self._parse_date_from_column(row, self.COL_DATUM)

        # Wenn kein Datum in Spalte 1, könnte es eine Fortsetzungszeile sein
        if not datum:
            logger.debug(f"Zeile {row_idx}: Kein Datum gefunden (Fortsetzungszeile?)")
            return None

        # 4. Extrahiere Text (Spalte 3)
        text = self._get_cell_value(row, self.COL_TEXT)

        # 5. Extrahiere Gutschrift (Spalte 5)
        gutschrift_str = self._get_cell_value(row, self.COL_GUTSCHRIFT)
        gutschrift = self._parse_amount_safe(gutschrift_str)

        # 6. Extrahiere Lastschrift (Spalte 7)
        lastschrift_str = self._get_cell_value(row, self.COL_LASTSCHRIFT)
        lastschrift = self._parse_amount_safe(lastschrift_str)

        # 7. Prüfe, ob es eine Kontostand-Zeile ist (filtern!)
        if self._is_balance_row(text, gutschrift, lastschrift):
            logger.debug(f"Zeile {row_idx}: Kontostand-Zeile übersprungen")
            return None

        # 8. Validierung: Mindestens Gutschrift ODER Lastschrift muss vorhanden sein
        if not gutschrift and not lastschrift:
            logger.debug(
                f"Zeile {row_idx}: Keine Gutschrift/Lastschrift "
                f"(Spalte 5: '{gutschrift_str}', Spalte 7: '{lastschrift_str}')"
            )
            return None

        # 9. Extrahiere Saldo (Spalte 9-10, kann gesplittet sein)
        saldo = self._parse_split_saldo(row)

        # 10. Extrahiere Valuta (optional, Spalte 8)
        valuta_str = self._get_cell_value(row, self.COL_VALUTA)
        # Valuta wird aktuell nicht im Transaction-Model gespeichert

        # 11. Erstelle Transaction-Objekt
        return Transaction(
            datum=datum,
            text=text or "",
            gutschrift=gutschrift,
            lastschrift=lastschrift,
            saldo=saldo,
            source_file=metadata.filename,
            iban=metadata.iban
        )

    def _is_header_row(self, row: pd.Series) -> bool:
        """
        Prüft, ob eine Zeile die Header-Zeile ist.

        Header enthält: "Datum", "Text", "Gutschrift", "Lastschrift", "Saldo"
        """
        row_text = ' '.join([str(cell).lower() for cell in row if cell and str(cell).strip()])

        keywords = ['gutschrift', 'lastschrift', 'datum text']
        return any(kw in row_text for kw in keywords)

    def _is_balance_row(
        self,
        text: Optional[str],
        gutschrift: Optional[Decimal],
        lastschrift: Optional[Decimal]
    ) -> bool:
        """
        Prüft, ob eine Zeile eine Kontostand-Zeile ist.

        Kontostand-Zeilen haben:
        - Keyword "Kontostand" im Text
        - ODER: Weder Gutschrift noch Lastschrift
        """
        # Keyword-Check
        if text and 'kontostand' in text.lower():
            return True

        # Kein Betrag vorhanden
        if not gutschrift and not lastschrift:
            return True

        return False

    def _get_cell_value(self, row: pd.Series, col_index: int) -> Optional[str]:
        """
        Holt Zellwert aus einer bestimmten Spalte.

        Args:
            row: DataFrame-Zeile
            col_index: Spalten-Index (0-basiert)

        Returns:
            Zellwert als String oder None
        """
        try:
            if col_index < len(row):
                value = row.iloc[col_index]
                if pd.notna(value) and str(value).strip():
                    return str(value).strip()
        except Exception as e:
            logger.debug(f"Fehler beim Lesen von Spalte {col_index}: {e}")

        return None

    def _parse_date_from_column(self, row: pd.Series, col_index: int) -> Optional[date]:
        """
        Parst Datum aus einer Spalte.

        Args:
            row: DataFrame-Zeile
            col_index: Spalten-Index

        Returns:
            date-Objekt oder None
        """
        date_str = self._get_cell_value(row, col_index)
        if not date_str:
            return None

        # Prüfe, ob String ein Datum im Format DD.MM.YY enthält
        if not self.date_pattern.search(date_str):
            return None

        return self._parse_date(date_str)

    def _parse_date(self, date_str: str) -> Optional[date]:
        """
        Parst ein Datum aus verschiedenen Formaten.

        Unterstützte Formate:
        - DD.MM.YY (z.B. 01.01.25)
        - DD.MM.YYYY
        """
        if not date_str:
            return None

        date_str = date_str.strip()

        formats = [
            "%d.%m.%y",    # 01.01.25
            "%d.%m.%Y",    # 01.01.2025
        ]

        for fmt in formats:
            try:
                parsed = datetime.strptime(date_str, fmt)
                return parsed.date()
            except ValueError:
                continue

        logger.debug(f"Datum konnte nicht geparst werden: '{date_str}'")
        return None

    def _parse_amount_safe(self, amount_str: Optional[str]) -> Optional[Decimal]:
        """
        Parst einen Betrag sicher (ohne Exception bei Fehlern).

        Args:
            amount_str: Betrags-String

        Returns:
            Decimal oder None
        """
        if not amount_str:
            return None

        try:
            return self._parse_amount(amount_str)
        except Exception as e:
            logger.debug(f"Betrag konnte nicht geparst werden: '{amount_str}' ({e})")
            return None

    def _parse_amount(self, amount_str: str) -> Optional[Decimal]:
        """
        Parst einen Geldbetrag.

        Unterstützte Formate:
        - 1'500.00 (Schweizer Format mit Apostroph)
        - 1 500.00 (mit Leerzeichen)
        - 1,500.00 (mit Komma)
        - 1500.00 (ohne Tausender-Trennzeichen)
        """
        if not amount_str:
            return None

        amount_str = amount_str.strip()

        # Prüfe, ob es wie ein Betrag aussieht
        if not self.amount_pattern.search(amount_str):
            return None

        try:
            # Entferne Währungssymbole
            amount_str = re.sub(r'[CHF\s€$]', '', amount_str)

            # Entferne Tausender-Trennzeichen (Apostroph, Leerzeichen, Komma)
            amount_str = amount_str.replace("'", "")
            amount_str = amount_str.replace(" ", "")

            # Wenn Komma vorhanden, prüfe ob Dezimal oder Tausender
            if ',' in amount_str and '.' in amount_str:
                # Punkt ist Tausender, Komma ist Dezimal: 1.500,00 → 1500.00
                amount_str = amount_str.replace('.', '').replace(',', '.')
            elif ',' in amount_str:
                # Nur Komma: Könnte Dezimaltrennzeichen sein
                parts = amount_str.split(',')
                if len(parts) == 2 and len(parts[1]) == 2:
                    # Wahrscheinlich Dezimal: 1500,50 → 1500.50
                    amount_str = amount_str.replace(',', '.')

            # Konvertiere zu Decimal
            return Decimal(amount_str)

        except (InvalidOperation, ValueError) as e:
            logger.debug(f"Betrag-Parsing fehlgeschlagen: '{amount_str}' ({e})")
            return None

    def _parse_split_saldo(self, row: pd.Series) -> Optional[Decimal]:
        """
        Parst Saldo, der über zwei Spalten verteilt sein kann.

        PostFinance splittet manchmal den Saldo:
        Spalte [9]: "7"
        Spalte [10]: "427.87"
        → Zusammen: 7'427.87

        Args:
            row: DataFrame-Zeile

        Returns:
            Saldo als Decimal oder None
        """
        part1 = self._get_cell_value(row, self.COL_SALDO_1)
        part2 = self._get_cell_value(row, self.COL_SALDO_2)

        # Beide Teile vorhanden → Kombinieren
        if part1 and part2:
            # Prüfe, ob part1 nur Ziffern ist (kein Datum)
            if part1.isdigit() and len(part1) <= 3:
                combined = f"{part1}'{part2}"
                logger.debug(f"Saldo gesplittet: '{part1}' + '{part2}' → '{combined}'")
                return self._parse_amount_safe(combined)

        # Nur Teil 2 vorhanden
        if part2:
            return self._parse_amount_safe(part2)

        # Nur Teil 1 vorhanden (unwahrscheinlich)
        if part1:
            return self._parse_amount_safe(part1)

        return None
