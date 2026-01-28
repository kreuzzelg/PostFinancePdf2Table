"""
PostFinance PDF Handler - Hauptprogramm

Konvertiert PostFinance PDF-Kontoauszüge in Excel-Tabellen.
"""
import sys
from pathlib import Path
from typing import List

# Füge src-Verzeichnis zum Python-Pfad hinzu
sys.path.insert(0, str(Path(__file__).parent))

from utils.logger import logger
from utils.config import config
from input.file_scanner import FileScanner
from input.filename_parser import FilenameParser, FilenameParseError
from processing.coordinate_based_extractor import CoordinateBasedExtractor
from processing.data_transformer import DataTransformer
from output.excel_writer import ExcelWriter, ExcelWriteError
from models.transaction import Transaction


class DataExtractionError(Exception):
    """Fehler bei der Datenextraktion"""
    pass


class PostFinancePdfHandler:
    """
    Hauptklasse für die Verarbeitung von PostFinance PDF-Kontoauszügen.
    """

    def __init__(self, input_dir: str = None, output_dir: str = None):
        """
        Initialisiert den Handler.

        Args:
            input_dir: Input-Verzeichnis (default: aus config)
            output_dir: Output-Verzeichnis (default: aus config)
        """
        self.input_dir = Path(input_dir) if input_dir else config.input_dir
        self.output_dir = Path(output_dir) if output_dir else config.output_dir

        # Komponenten
        self.scanner = FileScanner(self.input_dir)
        self.filename_parser = FilenameParser()
        self.data_extractor = CoordinateBasedExtractor()
        self.data_transformer = DataTransformer()
        self.excel_writer = ExcelWriter(self.output_dir)

        # Statistiken
        self.stats = {
            'total_files': 0,
            'processed_files': 0,
            'failed_files': 0,
            'total_transactions': 0,
            'ibans': set()
        }

    def run(self):
        """
        Führt die komplette Verarbeitungs-Pipeline aus.
        """
        logger.info("=" * 70)
        logger.info("PostFinance PDF Handler gestartet")
        logger.info("=" * 70)
        logger.info(f"Input:  {self.input_dir}")
        logger.info(f"Output: {self.output_dir}")
        logger.info("")

        try:
            # 1. Validiere Konfiguration
            config.validate()

            # 2. Scanne PDF-Dateien
            pdf_files = self._scan_files()

            if not pdf_files:
                logger.warning("Keine PDF-Dateien gefunden. Programm beendet.")
                return

            # 3. Verarbeite alle PDFs
            all_transactions = self._process_all_pdfs(pdf_files)

            if not all_transactions:
                logger.warning("Keine Transaktionen extrahiert. Programm beendet.")
                return

            # 4. Gruppiere und sortiere
            grouped_transactions = self._transform_data(all_transactions)

            # 5. Erstelle Excel-Dateien
            self._write_excel_files(grouped_transactions)

            # 6. Erstelle Zusammenfassung
            self._write_summary(grouped_transactions)

            # 7. Zeige Statistiken
            self._print_statistics()

            logger.info("=" * 70)
            logger.info("Verarbeitung erfolgreich abgeschlossen!")
            logger.info("=" * 70)

        except FileNotFoundError as e:
            logger.error(f"Datei/Verzeichnis nicht gefunden: {e}")
            sys.exit(1)

        except Exception as e:
            logger.error(f"Unerwarteter Fehler: {e}", exc_info=True)
            sys.exit(1)

    def _scan_files(self) -> List[Path]:
        """
        Scannt das Input-Verzeichnis nach PDF-Dateien.

        Returns:
            Liste von PDF-Pfaden
        """
        logger.info("Schritt 1: Scanne Input-Verzeichnis...")

        pdf_files = self.scanner.scan_pdf_files()
        self.stats['total_files'] = len(pdf_files)

        logger.info(f"✓ {len(pdf_files)} PDF-Datei(en) gefunden\n")

        return pdf_files

    def _process_all_pdfs(self, pdf_files: List[Path]) -> List[Transaction]:
        """
        Verarbeitet alle PDF-Dateien.

        Args:
            pdf_files: Liste von PDF-Pfaden

        Returns:
            Liste aller Transaktionen
        """
        logger.info("Schritt 2: Verarbeite PDF-Dateien...")

        all_transactions = []

        for idx, pdf_path in enumerate(pdf_files, start=1):
            logger.info(f"[{idx}/{len(pdf_files)}] {pdf_path.name}")

            try:
                # Parse Dateinamen
                metadata = self.filename_parser.parse(pdf_path)
                self.stats['ibans'].add(metadata.iban)

                logger.info(
                    f"  IBAN: {metadata.iban}, "
                    f"Auszugsmonat: {metadata.statement_month.strftime('%B %Y')}"
                )

                # Extrahiere Transaktionen direkt aus PDF (koordinatenbasiert)
                transactions = self.data_extractor.extract_transactions(str(pdf_path), metadata)

                if transactions:
                    all_transactions.extend(transactions)
                    self.stats['processed_files'] += 1
                    self.stats['total_transactions'] += len(transactions)
                    logger.info(f"  ✓ {len(transactions)} Transaktion(en) extrahiert")
                else:
                    logger.warning(f"  ⚠ Keine Transaktionen extrahiert")
                    self.stats['failed_files'] += 1

            except FilenameParseError as e:
                logger.error(f"  ✗ Fehler beim Parsen des Dateinamens: {e}")
                self.stats['failed_files'] += 1

            except DataExtractionError as e:
                logger.error(f"  ✗ Fehler bei der Datenextraktion: {e}")
                self.stats['failed_files'] += 1

            except Exception as e:
                logger.error(f"  ✗ Unerwarteter Fehler: {e}")
                self.stats['failed_files'] += 1

        logger.info(f"\n✓ {self.stats['total_transactions']} Transaktionen extrahiert\n")

        return all_transactions

    def _transform_data(self, transactions: List[Transaction]) -> dict:
        """
        Gruppiert und sortiert Transaktionen.

        Args:
            transactions: Liste aller Transaktionen

        Returns:
            Nach IBAN gruppierte und sortierte Transaktionen
        """
        logger.info("Schritt 3: Gruppiere und sortiere Daten...")

        # Validiere Transaktionen
        transactions = self.data_transformer.validate_transactions(transactions)

        # Entferne Duplikate
        transactions = self.data_transformer.merge_duplicates(transactions)

        # Gruppiere nach IBAN
        grouped = self.data_transformer.group_by_iban(transactions)

        # Sortiere jede Gruppe chronologisch
        for iban in grouped:
            grouped[iban] = self.data_transformer.sort_by_date(grouped[iban])

        logger.info(f"✓ {len(grouped)} IBAN(s) gefunden und sortiert\n")

        return grouped

    def _write_excel_files(self, grouped_transactions: dict):
        """
        Erstellt Excel-Dateien für jede IBAN.

        Args:
            grouped_transactions: Nach IBAN gruppierte Transaktionen
        """
        logger.info("Schritt 4: Erstelle Excel-Dateien...")

        for idx, (iban, transactions) in enumerate(grouped_transactions.items(), start=1):
            try:
                output_path = self.excel_writer.write_transactions(iban, transactions)

                if output_path:
                    logger.info(
                        f"  [{idx}/{len(grouped_transactions)}] ✓ {output_path.name} "
                        f"({len(transactions)} Transaktionen)"
                    )

            except ExcelWriteError as e:
                logger.error(f"  ✗ Fehler beim Schreiben der Excel-Datei für {iban}: {e}")

        logger.info("")

    def _write_summary(self, grouped_transactions: dict):
        """
        Erstellt eine Zusammenfassungs-Datei.

        Args:
            grouped_transactions: Nach IBAN gruppierte Transaktionen
        """
        logger.info("Schritt 5: Erstelle Zusammenfassung...")

        # Berechne Statistiken pro IBAN
        statistics = {}
        for iban, transactions in grouped_transactions.items():
            statistics[iban] = self.data_transformer.get_statistics(transactions)

        # Schreibe Summary-Excel
        summary_path = self.excel_writer.write_summary(grouped_transactions, statistics)

        if summary_path:
            logger.info(f"✓ Zusammenfassung: {summary_path.name}\n")

    def _print_statistics(self):
        """
        Gibt eine Zusammenfassung der Verarbeitung aus.
        """
        logger.info("=" * 70)
        logger.info("STATISTIKEN")
        logger.info("=" * 70)
        logger.info(f"PDF-Dateien gefunden:       {self.stats['total_files']}")
        logger.info(f"Erfolgreich verarbeitet:    {self.stats['processed_files']}")
        logger.info(f"Fehlgeschlagen:             {self.stats['failed_files']}")
        logger.info(f"Transaktionen extrahiert:   {self.stats['total_transactions']}")
        logger.info(f"Eindeutige IBANs:           {len(self.stats['ibans'])}")
        logger.info(f"Excel-Dateien erstellt:     {len(self.stats['ibans'])}")
        logger.info("=" * 70)


def main():
    """
    Entry Point des Programms.
    """
    # Optionale Kommandozeilenargumente
    input_dir = None
    output_dir = None

    if len(sys.argv) > 1:
        input_dir = sys.argv[1]

    if len(sys.argv) > 2:
        output_dir = sys.argv[2]

    # Starte Handler
    handler = PostFinancePdfHandler(input_dir, output_dir)
    handler.run()


if __name__ == "__main__":
    main()
