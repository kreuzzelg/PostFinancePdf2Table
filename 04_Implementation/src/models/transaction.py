"""
Datenmodell für Transaktionen
"""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Optional


@dataclass
class Transaction:
    """
    Eine einzelne Banktransaktion aus einem Kontoauszug.

    Attributes:
        datum: Transaktionsdatum
        text: Beschreibung der Transaktion (mehrzeilig konsolidiert)
        gutschrift: Eingehender Betrag (Credit), None wenn nicht vorhanden
        lastschrift: Ausgehender Betrag (Debit), None wenn nicht vorhanden
        saldo: Kontostand nach dieser Transaktion, None wenn nicht angegeben
        source_file: Ursprüngliche PDF-Datei
        iban: Zugehörige IBAN
    """
    datum: date
    text: str
    gutschrift: Optional[Decimal]
    lastschrift: Optional[Decimal]
    saldo: Optional[Decimal]
    source_file: str
    iban: str

    def __repr__(self) -> str:
        amount = self.gutschrift if self.gutschrift else -self.lastschrift if self.lastschrift else 0
        return (
            f"Transaction(datum={self.datum}, "
            f"text='{self.text[:30]}...', "
            f"amount={amount})"
        )

    @property
    def is_credit(self) -> bool:
        """Ist dies eine Gutschrift (eingehende Zahlung)?"""
        return self.gutschrift is not None and self.gutschrift > 0

    @property
    def is_debit(self) -> bool:
        """Ist dies eine Lastschrift (ausgehende Zahlung)?"""
        return self.lastschrift is not None and self.lastschrift > 0

    @property
    def amount(self) -> Decimal:
        """
        Betrag der Transaktion (positiv für Gutschrift, negativ für Lastschrift).
        """
        if self.is_credit:
            return self.gutschrift
        elif self.is_debit:
            return -self.lastschrift
        return Decimal(0)
