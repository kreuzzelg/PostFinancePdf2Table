"""
Scanner für PDF-Dateien im Input-Verzeichnis
"""
from pathlib import Path
from typing import List
from utils.logger import logger


class FileScanner:
    """
    Scannt das Input-Verzeichnis nach PostFinance PDF-Dateien.
    """

    def __init__(self, input_dir: str | Path):
        """
        Initialisiert den FileScanner.

        Args:
            input_dir: Pfad zum Input-Verzeichnis
        """
        self.input_dir = Path(input_dir)

    def validate_directory(self) -> bool:
        """
        Überprüft, ob das Verzeichnis existiert und lesbar ist.

        Returns:
            True, wenn Verzeichnis gültig ist

        Raises:
            FileNotFoundError: Wenn Verzeichnis nicht existiert
            NotADirectoryError: Wenn Pfad kein Verzeichnis ist
            PermissionError: Wenn Verzeichnis nicht lesbar ist
        """
        if not self.input_dir.exists():
            raise FileNotFoundError(
                f"Input-Verzeichnis nicht gefunden: {self.input_dir}"
            )

        if not self.input_dir.is_dir():
            raise NotADirectoryError(
                f"Pfad ist kein Verzeichnis: {self.input_dir}"
            )

        # Prüfe Leseberechtigung
        if not self.input_dir.stat().st_mode & 0o400:
            raise PermissionError(
                f"Keine Leseberechtigung für Verzeichnis: {self.input_dir}"
            )

        return True

    def scan_pdf_files(self) -> List[Path]:
        """
        Scannt das Input-Verzeichnis nach PDF-Dateien.

        Returns:
            Liste von Pfaden zu PDF-Dateien, sortiert nach Dateinamen

        Raises:
            FileNotFoundError: Wenn Input-Verzeichnis nicht existiert
        """
        self.validate_directory()

        # Finde alle PDF-Dateien
        pdf_files = list(self.input_dir.glob("*.pdf"))

        if not pdf_files:
            logger.warning(f"Keine PDF-Dateien gefunden in: {self.input_dir}")
            return []

        # Sortiere nach Dateinamen
        pdf_files.sort()

        logger.info(f"{len(pdf_files)} PDF-Datei(en) gefunden in: {self.input_dir}")

        return pdf_files

    def get_file_count(self) -> int:
        """
        Gibt die Anzahl der PDF-Dateien im Verzeichnis zurück.

        Returns:
            Anzahl der PDF-Dateien
        """
        return len(list(self.input_dir.glob("*.pdf")))

    def filter_by_pattern(self, pattern: str = "REP_P_*.pdf") -> List[Path]:
        """
        Filtert PDF-Dateien nach einem bestimmten Muster.

        Args:
            pattern: Glob-Pattern (default: PostFinance-Format)

        Returns:
            Liste von Pfaden, die dem Muster entsprechen
        """
        self.validate_directory()

        pdf_files = list(self.input_dir.glob(pattern))
        pdf_files.sort()

        logger.debug(f"{len(pdf_files)} Datei(en) entsprechen Pattern '{pattern}'")

        return pdf_files
