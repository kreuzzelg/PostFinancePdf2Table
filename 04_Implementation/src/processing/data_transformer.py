"""
Data Transformer für Transaktionen
"""
from collections import defaultdict
from typing import List, Dict
from models.transaction import Transaction
from utils.logger import logger


class DataTransformer:
    """
    Transformiert und organisiert Transaktionsdaten.
    """

    def group_by_iban(
        self,
        transactions: List[Transaction]
    ) -> Dict[str, List[Transaction]]:
        """
        Gruppiert Transaktionen nach IBAN.

        Args:
            transactions: Liste aller Transaktionen

        Returns:
            Dictionary {IBAN: [Transaction, ...]}
        """
        grouped = defaultdict(list)

        for transaction in transactions:
            grouped[transaction.iban].append(transaction)

        logger.info(
            f"Transaktionen nach {len(grouped)} IBAN(s) gruppiert"
        )

        # Konvertiere defaultdict zu normalem dict
        return dict(grouped)

    def sort_by_date(
        self,
        transactions: List[Transaction]
    ) -> List[Transaction]:
        """
        Sortiert Transaktionen chronologisch nach Datum.

        Args:
            transactions: Liste von Transaktionen

        Returns:
            Sortierte Liste (älteste zuerst)
        """
        sorted_transactions = sorted(
            transactions,
            key=lambda t: t.datum
        )

        logger.debug(
            f"{len(sorted_transactions)} Transaktion(en) nach Datum sortiert"
        )

        return sorted_transactions

    def merge_duplicates(
        self,
        transactions: List[Transaction]
    ) -> List[Transaction]:
        """
        Entfernt oder merged doppelte Transaktionen.

        Zwei Transaktionen gelten als Duplikate, wenn sie:
        - Gleiches Datum haben
        - Gleichen Text haben
        - Gleichen Betrag haben (Gutschrift oder Lastschrift)

        Args:
            transactions: Liste von Transaktionen

        Returns:
            Liste ohne Duplikate
        """
        unique = []
        seen = set()

        for t in transactions:
            # Erstelle eindeutigen Key
            key = (
                t.datum,
                t.text,
                t.gutschrift,
                t.lastschrift
            )

            if key not in seen:
                seen.add(key)
                unique.append(t)
            else:
                logger.debug(f"Duplikat gefunden und übersprungen: {t.datum} - {t.text[:30]}")

        if len(unique) < len(transactions):
            logger.info(
                f"{len(transactions) - len(unique)} Duplikat(e) entfernt"
            )

        return unique

    def filter_by_date_range(
        self,
        transactions: List[Transaction],
        start_date=None,
        end_date=None
    ) -> List[Transaction]:
        """
        Filtert Transaktionen nach Datumsbereich.

        Args:
            transactions: Liste von Transaktionen
            start_date: Startdatum (inklusive)
            end_date: Enddatum (inklusive)

        Returns:
            Gefilterte Liste
        """
        filtered = transactions

        if start_date:
            filtered = [t for t in filtered if t.datum >= start_date]
            logger.debug(f"Filtere Transaktionen ab {start_date}")

        if end_date:
            filtered = [t for t in filtered if t.datum <= end_date]
            logger.debug(f"Filtere Transaktionen bis {end_date}")

        logger.info(
            f"{len(filtered)} von {len(transactions)} Transaktion(en) "
            f"im Datumsbereich"
        )

        return filtered

    def get_statistics(
        self,
        transactions: List[Transaction]
    ) -> Dict[str, any]:
        """
        Berechnet Statistiken über Transaktionen.

        Args:
            transactions: Liste von Transaktionen

        Returns:
            Dictionary mit Statistiken
        """
        if not transactions:
            return {
                'count': 0,
                'total_credit': 0,
                'total_debit': 0,
                'balance_change': 0
            }

        total_credit = sum(
            t.gutschrift for t in transactions if t.gutschrift
        )

        total_debit = sum(
            t.lastschrift for t in transactions if t.lastschrift
        )

        balance_change = total_credit - total_debit

        # Datumsbereich
        dates = [t.datum for t in transactions]
        start_date = min(dates)
        end_date = max(dates)

        stats = {
            'count': len(transactions),
            'total_credit': float(total_credit),
            'total_debit': float(total_debit),
            'balance_change': float(balance_change),
            'start_date': start_date,
            'end_date': end_date,
            'date_range_days': (end_date - start_date).days
        }

        logger.debug(f"Statistiken: {stats}")

        return stats

    def validate_transactions(
        self,
        transactions: List[Transaction]
    ) -> List[Transaction]:
        """
        Validiert Transaktionen und entfernt ungültige.

        Args:
            transactions: Liste von Transaktionen

        Returns:
            Liste gültiger Transaktionen
        """
        valid = []

        for t in transactions:
            # Prüfe, ob Transaktion gültig ist
            if not t.datum:
                logger.warning(f"Ungültige Transaktion (kein Datum): {t}")
                continue

            if not t.gutschrift and not t.lastschrift:
                logger.warning(f"Ungültige Transaktion (kein Betrag): {t}")
                continue

            valid.append(t)

        if len(valid) < len(transactions):
            logger.warning(
                f"{len(transactions) - len(valid)} ungültige Transaktion(en) entfernt"
            )

        return valid

    def merge_multi_page_transactions(
        self,
        transactions: List[Transaction]
    ) -> List[Transaction]:
        """
        Behandelt Transaktionen, die über mehrere Seiten gehen.

        Falls eine Transaktion mit gleichem Datum und ähnlichem Text
        mehrfach auftaucht, behält die mit vollständigen Informationen.

        Args:
            transactions: Liste von Transaktionen

        Returns:
            Liste mit gemergten Transaktionen
        """
        # Für diese erste Version: Keine spezielle Behandlung
        # Da PostFinance PDFs normalerweise vollständige Zeilen haben
        # Wenn nötig, kann dies später erweitert werden

        logger.debug("Multi-Page Merge: Nicht implementiert (nicht benötigt)")

        return transactions
