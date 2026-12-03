"""Las pruebas usan config_pruebas/, una copia de la configuración de Informado."""
import os
from pathlib import Path

os.environ.setdefault("INFORMADO_CONFIG", str(Path(__file__).resolve().parent.parent / "config_pruebas"))
