"""
Konfiguration für PostFinance PDF Handler
"""
from pathlib import Path
from typing import Optional


class Config:
    """Zentrale Konfigurationsklasse"""

    def __init__(self, base_dir: Optional[Path] = None):
        """
        Initialisiert die Konfiguration.

        Args:
            base_dir: Basis-Verzeichnis des Projekts (default: auto-detect)
        """
        if base_dir is None:
            # Auto-detect: Gehe von 04_Implementation/src/utils/ nach oben
            self.base_dir = Path(__file__).parent.parent.parent.parent
        else:
            self.base_dir = Path(base_dir)

        # Input/Output Verzeichnisse
        self.input_dir = self.base_dir / "10_InputKontoAuszug"
        self.output_dir = self.base_dir / "11_OutputTabelle"

        # Sicherstellen, dass Output-Verzeichnis existiert
        self.output_dir.mkdir(exist_ok=True)

    def validate(self) -> bool:
        """
        Validiert, ob die Konfiguration korrekt ist.

        Returns:
            True, wenn Input-Verzeichnis existiert
        """
        if not self.input_dir.exists():
            raise FileNotFoundError(
                f"Input-Verzeichnis nicht gefunden: {self.input_dir}"
            )

        if not self.input_dir.is_dir():
            raise NotADirectoryError(
                f"Input-Pfad ist kein Verzeichnis: {self.input_dir}"
            )

        return True

    def __repr__(self) -> str:
        return (
            f"Config(base_dir={self.base_dir}, "
            f"input_dir={self.input_dir}, "
            f"output_dir={self.output_dir})"
        )


# Globale Konfigurationsinstanz
config = Config()
