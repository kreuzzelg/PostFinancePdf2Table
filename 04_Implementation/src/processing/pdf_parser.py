"""
PDF-Parser für PostFinance Kontoauszüge
"""
import pdfplumber
import pandas as pd
from pathlib import Path
from typing import List, Optional
from utils.logger import logger


class PDFParseError(Exception):
    """Fehler beim Parsen der PDF-Datei"""
    pass


class PDFParser:
    """
    Parser für PostFinance PDF-Kontoauszüge.
    Extrahiert Tabellendaten mit pdfplumber.
    """

    def __init__(self, pdf_path: str | Path):
        """
        Initialisiert den PDFParser.

        Args:
            pdf_path: Pfad zur PDF-Datei
        """
        self.pdf_path = Path(pdf_path)

        if not self.pdf_path.exists():
            raise FileNotFoundError(f"PDF-Datei nicht gefunden: {self.pdf_path}")

        if not self.pdf_path.suffix.lower() == '.pdf':
            raise ValueError(f"Datei ist keine PDF: {self.pdf_path}")

    def extract_tables(self) -> List[pd.DataFrame]:
        """
        Extrahiert alle Tabellen aus der PDF-Datei.

        Returns:
            Liste von pandas DataFrames (eine pro Seite)

        Raises:
            PDFParseError: Wenn PDF nicht gelesen werden kann
        """
        tables = []

        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                logger.debug(f"Öffne PDF: {self.pdf_path.name} ({len(pdf.pages)} Seiten)")

                for page_num, page in enumerate(pdf.pages, start=1):
                    # Extrahiere Tabelle von der Seite mit text-basierter Strategie
                    # PostFinance PDFs verwenden keine sichtbaren Linien für Tabellen
                    table_settings = {
                        'vertical_strategy': 'text',
                        'horizontal_strategy': 'text',
                        'intersection_tolerance': 3
                    }
                    table = page.extract_table(table_settings=table_settings)

                    if table:
                        # Konvertiere zu DataFrame
                        df = self._table_to_dataframe(table, page_num)

                        if df is not None and not df.empty:
                            tables.append(df)
                            logger.debug(
                                f"Seite {page_num}: {len(df)} Zeile(n) extrahiert"
                            )
                    else:
                        logger.debug(f"Seite {page_num}: Keine Tabelle gefunden")

        except Exception as e:
            raise PDFParseError(
                f"Fehler beim Parsen von {self.pdf_path.name}: {e}"
            ) from e

        if not tables:
            logger.warning(f"Keine Tabellen gefunden in: {self.pdf_path.name}")

        logger.info(
            f"{self.pdf_path.name}: {len(tables)} Tabelle(n) extrahiert"
        )

        return tables

    def _table_to_dataframe(
        self,
        table: List[List[str]],
        page_num: int
    ) -> Optional[pd.DataFrame]:
        """
        Konvertiert eine extrahierte Tabelle zu einem DataFrame.

        Args:
            table: Rohe Tabellendaten von pdfplumber
            page_num: Seitennummer (für Logging)

        Returns:
            DataFrame oder None bei Fehler
        """
        if not table or len(table) < 2:
            logger.debug(f"Seite {page_num}: Tabelle zu klein oder leer")
            return None

        try:
            # Erste Zeile als Header verwenden
            headers = table[0]
            data = table[1:]

            # Erstelle DataFrame
            df = pd.DataFrame(data, columns=headers)

            # Entferne komplett leere Zeilen
            df = df.dropna(how='all')

            # Füge Seiten- und Zeilennummer als Metadaten hinzu
            df['_page_num'] = page_num
            df['_row_num'] = range(len(df))

            return df

        except Exception as e:
            logger.error(f"Fehler beim Konvertieren der Tabelle (Seite {page_num}): {e}")
            return None

    def get_page_count(self) -> int:
        """
        Gibt die Anzahl der Seiten in der PDF zurück.

        Returns:
            Anzahl der Seiten
        """
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                return len(pdf.pages)
        except Exception as e:
            logger.error(f"Fehler beim Lesen der Seitenzahl: {e}")
            return 0

    def extract_text(self, page_num: Optional[int] = None) -> str:
        """
        Extrahiert reinen Text aus der PDF (für Debugging).

        Args:
            page_num: Spezifische Seite (None = alle Seiten)

        Returns:
            Extrahierter Text
        """
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                if page_num is not None:
                    if 0 < page_num <= len(pdf.pages):
                        return pdf.pages[page_num - 1].extract_text() or ""
                    else:
                        logger.warning(f"Ungültige Seitennummer: {page_num}")
                        return ""
                else:
                    # Alle Seiten
                    texts = []
                    for page in pdf.pages:
                        text = page.extract_text()
                        if text:
                            texts.append(text)
                    return "\n\n".join(texts)

        except Exception as e:
            logger.error(f"Fehler beim Extrahieren von Text: {e}")
            return ""

    def has_tables(self) -> bool:
        """
        Prüft, ob die PDF Tabellen enthält.

        Returns:
            True, wenn mindestens eine Tabelle gefunden wurde
        """
        try:
            tables = self.extract_tables()
            return len(tables) > 0
        except Exception:
            return False
