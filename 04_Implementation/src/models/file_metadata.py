"""
Datenmodell für PDF-Datei-Metadaten
"""
from dataclasses import dataclass
from datetime import datetime, date
from pathlib import Path


@dataclass
class FileMetadata:
    """
    Metadaten einer PostFinance PDF-Datei.

    Attributes:
        filename: Name der PDF-Datei
        filepath: Vollständiger Pfad zur Datei
        iban: Extrahierte IBAN-Nummer (z.B. CH3109000000873736691)
        timestamp: Zeitstempel aus Dateiname (wann Auszug erstellt wurde)
        statement_month: Der Monat, für den der Auszug gilt (Vormonat des Zeitstempels)
    """
    filename: str
    filepath: Path
    iban: str
    timestamp: datetime
    statement_month: date

    def __repr__(self) -> str:
        return (
            f"FileMetadata(filename='{self.filename}', "
            f"iban='{self.iban}', "
            f"statement_month={self.statement_month.strftime('%Y-%m')})"
        )
