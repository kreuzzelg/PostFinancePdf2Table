"""
Data Extractor für PostFinance Transaktionsdaten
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


class DataExtractor:
    """
    Extrahiert und transformiert Transaktionsdaten aus PDF-Tabellen.
    """

    def __init__(self):
        """Initialisiert den DataExtractor."""
        pass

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

        Raises:
            DataExtractionError: Bei Verarbeitungsfehlern
        """
        transactions = []

        for table in tables:
            try:
                # Verarbeite jede Tabellenzeile
                for idx, row in table.iterrows():
                    transaction = self.extract_transaction(row, metadata)

                    if transaction:
                        transactions.append(transaction)

            except Exception as e:
                logger.error(f"Fehler bei Tabellenverarbeitung: {e}")
                raise DataExtractionError(f"Fehler bei der Extraktion: {e}") from e

        logger.info(
            f"{metadata.filename}: {len(transactions)} Transaktion(en) extrahiert"
        )

        return transactions

    def extract_transaction(
        self,
        row: pd.Series,
        metadata: FileMetadata
    ) -> Optional[Transaction]:
        """
        Extrahiert eine einzelne Transaktion aus einer Tabellenzeile.

        Args:
            row: DataFrame-Zeile
            metadata: Metadaten der Datei

        Returns:
            Transaction-Objekt oder None (wenn Kontostand-Zeile)
        """
        # Kontostand-Zeilen überspringen
        if self.is_balance_row(row):
            logger.debug("Kontostand-Zeile übersprungen")
            return None

        try:
            # Extrahiere Felder (flexible Spaltennamen)
            datum = self.parse_date(self._get_column_value(row, ['Datum', 'Date']))
            text = self.consolidate_text(self._get_column_value(row, ['Text', 'Beschreibung', 'Description']))
            gutschrift = self.parse_amount(self._get_column_value(row, ['Gutschrift', 'Credit']))
            lastschrift = self.parse_amount(self._get_column_value(row, ['Lastschrift', 'Debit']))
            saldo = self.parse_amount(self._get_column_value(row, ['Saldo', 'Balance']))

            # Validierung: Datum muss vorhanden sein
            if not datum:
                logger.debug("Zeile ohne Datum übersprungen")
                return None

            # Validierung: Mindestens Gutschrift oder Lastschrift muss vorhanden sein
            if not gutschrift and not lastschrift:
                logger.debug("Zeile ohne Gutschrift/Lastschrift übersprungen")
                return None

            return Transaction(
                datum=datum,
                text=text or "",
                gutschrift=gutschrift,
                lastschrift=lastschrift,
                saldo=saldo,
                source_file=metadata.filename,
                iban=metadata.iban
            )

        except Exception as e:
            logger.warning(f"Fehler beim Extrahieren der Transaktion: {e}")
            return None

    def _get_column_value(self, row: pd.Series, possible_names: List[str]) -> Optional[str]:
        """
        Holt einen Wert aus einer Spalte mit verschiedenen möglichen Namen.

        Args:
            row: DataFrame-Zeile
            possible_names: Liste möglicher Spaltennamen

        Returns:
            Wert oder None
        """
        for name in possible_names:
            if name in row.index and pd.notna(row[name]):
                value = str(row[name]).strip()
                if value and value.lower() not in ['none', 'nan', '']:
                    return value
        return None

    def is_balance_row(self, row: pd.Series) -> bool:
        """
        Prüft, ob eine Zeile eine Kontostand-Zeile ist.

        Kontostand-Zeilen haben:
        - Keinen Gutschrift-Wert
        - Keinen Lastschrift-Wert
        - Nur Saldo

        Args:
            row: DataFrame-Zeile

        Returns:
            True, wenn es sich um eine Kontostand-Zeile handelt
        """
        gutschrift = self._get_column_value(row, ['Gutschrift', 'Credit'])
        lastschrift = self._get_column_value(row, ['Lastschrift', 'Debit'])

        # Wenn weder Gutschrift noch Lastschrift vorhanden -> Kontostand
        return not gutschrift and not lastschrift

    def consolidate_text(self, text: Optional[str]) -> str:
        """
        Konsolidiert mehrzeiligen Text zu einer Zeile.

        Leerzeilen dienen als Trennzeichen zwischen Transaktionen.

        Args:
            text: Mehrzeiliger Text aus PDF

        Returns:
            Konsolidierter Text in einer Zeile
        """
        if not text:
            return ""

        # Teile bei Newlines
        lines = text.split('\n')

        # Konsolidiere bis zur ersten Leerzeile
        result = []
        for line in lines:
            stripped = line.strip()
            if not stripped:  # Leerzeile = Ende der Transaktion
                break
            result.append(stripped)

        # Füge mit Leerzeichen zusammen
        return ' '.join(result)

    def parse_date(self, date_str: Optional[str]) -> Optional[date]:
        """
        Parst ein Datum aus verschiedenen Formaten.

        Unterstützte Formate:
        - DD.MM.YYYY
        - DD/MM/YYYY
        - YYYY-MM-DD

        Args:
            date_str: Datums-String

        Returns:
            date-Objekt oder None bei Fehler
        """
        if not date_str:
            return None

        # Bereinige den String
        date_str = date_str.strip()

        # Mögliche Formate
        formats = [
            "%d.%m.%Y",    # 25.12.2024
            "%d/%m/%Y",    # 25/12/2024
            "%Y-%m-%d",    # 2024-12-25
            "%d.%m.%y",    # 25.12.24
            "%d/%m/%y",    # 25/12/24
        ]

        for fmt in formats:
            try:
                parsed = datetime.strptime(date_str, fmt)
                return parsed.date()
            except ValueError:
                continue

        logger.warning(f"Datum konnte nicht geparst werden: {date_str}")
        return None

    def parse_amount(self, amount_str: Optional[str]) -> Optional[Decimal]:
        """
        Parst einen Geldbetrag aus verschiedenen Formaten.

        Unterstützte Formate:
        - 1'500.00 (Schweizer Format mit Apostroph)
        - 1,500.00 (US Format)
        - 1500.00 (Ohne Tausender-Trennzeichen)
        - 1'500,00 (Deutsches Format)

        Args:
            amount_str: Betrags-String

        Returns:
            Decimal-Objekt oder None
        """
        if not amount_str:
            return None

        # Bereinige den String
        amount_str = amount_str.strip()

        if not amount_str or amount_str == '-':
            return None

        try:
            # Entferne Währungssymbole
            amount_str = re.sub(r'[CHF\s€$]', '', amount_str)

            # Erkenne Format
            # Schweizer Format: 1'500.00 oder 1'500,00
            if "'" in amount_str:
                # Entferne Apostroph
                amount_str = amount_str.replace("'", "")

            # Wenn Komma als Dezimaltrennzeichen (1.500,00 oder 1500,00)
            if ',' in amount_str and '.' in amount_str:
                # Punkt ist Tausender, Komma ist Dezimal
                amount_str = amount_str.replace('.', '').replace(',', '.')
            elif ',' in amount_str:
                # Nur Komma vorhanden -> könnte Dezimaltrennzeichen sein
                # Prüfe, ob es als Dezimal gemeint ist (z.B. 1500,50)
                parts = amount_str.split(',')
                if len(parts) == 2 and len(parts[1]) == 2:
                    # Wahrscheinlich Dezimaltrennzeichen
                    amount_str = amount_str.replace(',', '.')
                else:
                    # Tausendertrennzeichen
                    amount_str = amount_str.replace(',', '')

            # Konvertiere zu Decimal
            return Decimal(amount_str)

        except (InvalidOperation, ValueError) as e:
            logger.warning(f"Betrag konnte nicht geparst werden: {amount_str} ({e})")
            return None

    def filter_invalid_rows(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Filtert ungültige Zeilen aus einem DataFrame.

        Args:
            df: Input DataFrame

        Returns:
            Bereinigtes DataFrame
        """
        # Entferne komplett leere Zeilen
        df = df.dropna(how='all')

        # Entferne Zeilen ohne Datum
        if 'Datum' in df.columns:
            df = df[df['Datum'].notna()]

        return df
