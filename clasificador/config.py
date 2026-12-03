"""Dónde está la configuración (fuentes.yaml y temas.yaml).

La configuración sigue viviendo en el repositorio de Informado, que es donde la edita la tarea de
errores. El clasificador la recibe como carpeta: `--config` en la línea de comandos o la variable
INFORMADO_CONFIG. Sin nada, busca `config/` en la carpeta desde donde se lo corre.
"""
import os
from pathlib import Path

CONFIG = Path(os.environ.get("INFORMADO_CONFIG", "config")).resolve()
