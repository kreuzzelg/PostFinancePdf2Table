"""
Parser für PostFinance PDF-Dateinamen
"""
import re
from datetime import datetime, date
from dateutil.relativedelta import relativedelta
from pathlib import Path
from typing import Optional

from models.file_metadata import FileMetadata
from utils.logger import logger


class FilenameParseError(Exception):
    """Fehler beim Parsen des Dateinamens"""
    pass


class FilenameParser:
    """
    Parser für PostFinance Kontoauszug-Dateinamen.

    Format: REP_P_CH{IBAN}_{ID}_0_{TIMESTAMP}.pdf
    Beispiel: REP_P_CH3109000000873736691_1108294718_0_2025030103532488.pdf
    """

    # Regex-Pattern für PostFinance Dateinamen
    FILENAME_PATTERN = re.compile(
        r"REP_P_(CH\d+)_(\d+)_0_(\d{16})\.pdf"
    )

    def parse(self, filepath: str | Path) -> FileMetadata:
        """
        Parst einen Dateinamen und extrahiert alle Metadaten.

        Args:
            filepath: Pfad oder Dateiname der PDF-Datei

        Returns:
            FileMetadata-Objekt mit extrahierten Informationen

        Raises:
            FilenameParseError: Wenn Dateiname nicht dem erwarteten Format entspricht
        """
        filepath = Path(filepath)
        filename = filepath.name

        # IBAN extrahieren
        iban = self.extract_iban(filename)

        # Zeitstempel extrahieren
        timestamp = self.extract_timestamp(filename)

        # Auszugsmonat berechnen (Vormonat des Zeitstempels)
        statement_month = self.get_statement_month(timestamp)

        logger.debug(
            f"Geparst: {filename} -> IBAN={iban}, "
            f"Auszugsmonat={statement_month.strftime('%Y-%m')}"
        )

        return FileMetadata(
            filename=filename,
            filepath=filepath,
            iban=iban,
            timestamp=timestamp,
            statement_month=statement_month
        )

    def extract_iban(self, filename: str) -> str:
        """
        Extrahiert die IBAN aus dem Dateinamen (3. Segment, nach Unterstrich getrennt).

        Args:
            filename: Name der PDF-Datei

        Returns:
            IBAN als String (z.B. "CH3109000000873736691")

        Raises:
            FilenameParseError: Wenn IBAN nicht extrahiert werden kann
        """
        match = self.FILENAME_PATTERN.match(filename)

        if not match:
            raise FilenameParseError(
                f"Dateiname entspricht nicht dem erwarteten Format: {filename}\n"
                f"Erwartet: REP_P_CH{{IBAN}}_{{ID}}_0_{{TIMESTAMP}}.pdf"
            )

        iban = match.group(1)  # Erste Capture Group: CH + Ziffern
        return iban

    def extract_timestamp(self, filename: str) -> datetime:
        """
        Extrahiert und parst den Zeitstempel aus dem Dateinamen (letztes Segment vor .pdf).

        Args:
            filename: Name der PDF-Datei

        Returns:
            Zeitstempel als datetime-Objekt

        Raises:
            FilenameParseError: Wenn Zeitstempel nicht extrahiert oder geparst werden kann
        """
        match = self.FILENAME_PATTERN.match(filename)

        if not match:
            raise FilenameParseError(
                f"Dateiname entspricht nicht dem erwarteten Format: {filename}"
            )

        timestamp_str = match.group(3)  # Dritte Capture Group: 16-stelliger Zeitstempel

        # Format: YYYYMMDDHHMMSSmm (Jahr, Monat, Tag, Stunde, Minute, Sekunde, Millisekunden)
        try:
            timestamp = datetime.strptime(timestamp_str, "%Y%m%d%H%M%S%f")
        except ValueError as e:
            raise FilenameParseError(
                f"Zeitstempel konnte nicht geparst werden: {timestamp_str}\n{e}"
            )

        return timestamp

    def get_statement_month(self, timestamp: datetime) -> date:
        """
        Berechnet den Auszugsmonat basierend auf dem Zeitstempel.

        Regel: Der Zeitstempel gibt an, wann der Auszug erstellt wurde.
        Der Auszug gilt für den VORMONAT.

        Beispiele:
            - Zeitstempel 202501... (Januar 2025) -> Auszug für Dezember 2024
            - Zeitstempel 202602... (Februar 2026) -> Auszug für Januar 2026

        Args:
            timestamp: Zeitstempel der Auszugserstellung

        Returns:
            Erster Tag des Auszugsmonats
        """
        # Vormonat berechnen
        statement_month = timestamp.date().replace(day=1) - relativedelta(months=1)

        return statement_month

    def validate_filename(self, filename: str) -> bool:
        """
        Prüft, ob ein Dateiname dem erwarteten Format entspricht.

        Args:
            filename: Name der PDF-Datei

        Returns:
            True, wenn Format korrekt ist, sonst False
        """
        return bool(self.FILENAME_PATTERN.match(filename))

    def extract_all_metadata(self, filename: str) -> Optional[dict]:
        """
        Extrahiert alle verfügbaren Metadaten als Dictionary.

        Args:
            filename: Name der PDF-Datei

        Returns:
            Dictionary mit allen Metadaten oder None bei Fehler
        """
        try:
            match = self.FILENAME_PATTERN.match(filename)
            if not match:
                return None

            iban = match.group(1)
            file_id = match.group(2)
            timestamp_str = match.group(3)
            timestamp = datetime.strptime(timestamp_str, "%Y%m%d%H%M%S%f")
            statement_month = self.get_statement_month(timestamp)

            return {
                'iban': iban,
                'file_id': file_id,
                'timestamp': timestamp,
                'statement_month': statement_month,
                'filename': filename
            }
        except Exception as e:
            logger.error(f"Fehler beim Extrahieren von Metadaten: {e}")
            return None
