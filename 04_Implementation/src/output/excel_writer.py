"""
Excel Writer für PostFinance Transaktionen
"""
from pathlib import Path
from typing import List
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter

from models.transaction import Transaction
from utils.logger import logger


class ExcelWriteError(Exception):
    """Fehler beim Schreiben der Excel-Datei"""
    pass


class ExcelWriter:
    """
    Erstellt Excel-Dateien aus Transaktionsdaten.
    """

    def __init__(self, output_dir: str | Path):
        """
        Initialisiert den ExcelWriter.

        Args:
            output_dir: Pfad zum Output-Verzeichnis
        """
        self.output_dir = Path(output_dir)

        # Stelle sicher, dass Output-Verzeichnis existiert
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def write_transactions(
        self,
        iban: str,
        transactions: List[Transaction]
    ) -> Path:
        """
        Schreibt Transaktionen in eine Excel-Datei.

        Args:
            iban: IBAN für den Dateinamen
            transactions: Liste von Transaktionen

        Returns:
            Pfad zur erstellten Excel-Datei

        Raises:
            ExcelWriteError: Bei Schreibfehlern
        """
        if not transactions:
            logger.warning(f"Keine Transaktionen für IBAN {iban}")
            return None

        try:
            # Erstelle Workbook
            wb = Workbook()
            ws = wb.active
            ws.title = "Transaktionen"

            # Schreibe Header
            self._add_header(ws)

            # Schreibe Daten
            self._add_data(ws, transactions)

            # Formatiere Spalten
            self._format_columns(ws)

            # Dateiname
            filename = self._generate_filename(iban)
            output_path = self.output_dir / filename

            # Speichern
            wb.save(output_path)

            logger.info(
                f"Excel-Datei erstellt: {filename} "
                f"({len(transactions)} Transaktionen)"
            )

            return output_path

        except Exception as e:
            raise ExcelWriteError(
                f"Fehler beim Schreiben der Excel-Datei für IBAN {iban}: {e}"
            ) from e

    def _add_header(self, ws):
        """
        Fügt die Kopfzeile zur Excel-Tabelle hinzu.

        Args:
            ws: Worksheet-Objekt
        """
        headers = ["Datum", "Text", "Gutschrift", "Lastschrift", "Saldo"]

        # Schreibe Header
        for col, header in enumerate(headers, start=1):
            cell = ws.cell(row=1, column=col)
            cell.value = header
            cell.font = Font(bold=True, size=11)
            cell.fill = PatternFill(
                start_color="D9E1F2",
                end_color="D9E1F2",
                fill_type="solid"
            )
            cell.alignment = Alignment(horizontal="center", vertical="center")

    def _add_data(self, ws, transactions: List[Transaction]):
        """
        Fügt Transaktionsdaten zur Excel-Tabelle hinzu.

        Args:
            ws: Worksheet-Objekt
            transactions: Liste von Transaktionen
        """
        for row_idx, transaction in enumerate(transactions, start=2):
            # Datum
            ws.cell(row=row_idx, column=1).value = transaction.datum.strftime("%d.%m.%Y")

            # Text
            ws.cell(row=row_idx, column=2).value = transaction.text

            # Gutschrift
            if transaction.gutschrift:
                cell = ws.cell(row=row_idx, column=3)
                cell.value = float(transaction.gutschrift)
                cell.number_format = "#,##0.00"

            # Lastschrift
            if transaction.lastschrift:
                cell = ws.cell(row=row_idx, column=4)
                cell.value = float(transaction.lastschrift)
                cell.number_format = "#,##0.00"

            # Saldo
            if transaction.saldo:
                cell = ws.cell(row=row_idx, column=5)
                cell.value = float(transaction.saldo)
                cell.number_format = "#,##0.00"

    def _format_columns(self, ws):
        """
        Formatiert Spaltenbreiten und Ausrichtung.

        Args:
            ws: Worksheet-Objekt
        """
        # Spaltenbreiten
        column_widths = {
            'A': 12,   # Datum
            'B': 60,   # Text
            'C': 15,   # Gutschrift
            'D': 15,   # Lastschrift
            'E': 15,   # Saldo
        }

        for col, width in column_widths.items():
            ws.column_dimensions[col].width = width

        # Ausrichtung für alle Datenzellen
        for row in ws.iter_rows(min_row=2):
            # Datum: links
            row[0].alignment = Alignment(horizontal="left")

            # Text: links
            row[1].alignment = Alignment(horizontal="left", wrap_text=True)

            # Beträge: rechts
            for cell in row[2:]:
                cell.alignment = Alignment(horizontal="right")

        # Freeze erste Zeile (Header)
        ws.freeze_panes = "A2"

    def _generate_filename(self, iban: str) -> str:
        """
        Generiert einen Dateinamen für die Excel-Datei.

        Args:
            iban: IBAN-Nummer

        Returns:
            Dateiname (z.B. "Kontoauszug_CH3109000000873736691.xlsx")
        """
        return f"Kontoauszug_{iban}.xlsx"

    def write_summary(
        self,
        grouped_transactions: dict,
        statistics: dict
    ) -> Path:
        """
        Erstellt eine Zusammenfassungs-Excel-Datei mit Statistiken.

        Args:
            grouped_transactions: Nach IBAN gruppierte Transaktionen
            statistics: Statistiken pro IBAN

        Returns:
            Pfad zur Summary-Datei
        """
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = "Zusammenfassung"

            # Header
            headers = [
                "IBAN",
                "Anzahl Transaktionen",
                "Gutschriften Total",
                "Lastschriften Total",
                "Saldo-Änderung",
                "Von Datum",
                "Bis Datum"
            ]

            for col, header in enumerate(headers, start=1):
                cell = ws.cell(row=1, column=col)
                cell.value = header
                cell.font = Font(bold=True)
                cell.fill = PatternFill(
                    start_color="D9E1F2",
                    end_color="D9E1F2",
                    fill_type="solid"
                )

            # Daten
            row_idx = 2
            for iban, stats in statistics.items():
                ws.cell(row=row_idx, column=1).value = iban
                ws.cell(row=row_idx, column=2).value = stats['count']
                ws.cell(row=row_idx, column=3).value = stats['total_credit']
                ws.cell(row=row_idx, column=4).value = stats['total_debit']
                ws.cell(row=row_idx, column=5).value = stats['balance_change']
                ws.cell(row=row_idx, column=6).value = stats['start_date'].strftime("%d.%m.%Y")
                ws.cell(row=row_idx, column=7).value = stats['end_date'].strftime("%d.%m.%Y")
                row_idx += 1

            # Spaltenbreiten
            for col in range(1, 8):
                ws.column_dimensions[get_column_letter(col)].width = 20

            # Speichern
            summary_path = self.output_dir / "Zusammenfassung.xlsx"
            wb.save(summary_path)

            logger.info(f"Zusammenfassung erstellt: {summary_path}")

            return summary_path

        except Exception as e:
            logger.error(f"Fehler beim Erstellen der Zusammenfassung: {e}")
            return None
