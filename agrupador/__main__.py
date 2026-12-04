"""Corre el agrupador: notas con sección → temas, historias y avisos.

Uso:
  python -m agrupador --notas RUTA/datos/notas --config RUTA/config --salida RUTA/datos/temas [--ahora ISO]

--ahora fija la hora de la corrida (por ejemplo, la de un actual.json ya publicado) para poder
repetir una corrida y compararla. Sin --ahora usa la hora actual, como en producción.
"""
import argparse
import os
from datetime import datetime
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(prog="python -m agrupador")
    ap.add_argument("--notas", required=True, help="carpeta con los archivos diarios de notas (datos/notas)")
    ap.add_argument("--config", required=True, help="carpeta con fuentes.yaml y temas.yaml")
    ap.add_argument("--salida", required=True, help="carpeta donde escribir actual.json y notas_semana.json")
    ap.add_argument("--ahora", help="hora fija de la corrida, en formato ISO con zona horaria")
    a = ap.parse_args()

    # La configuración se lee al importar los módulos: hay que fijarla antes.
    os.environ["INFORMADO_CONFIG"] = str(Path(a.config).resolve())
    from agrupador import agrupar

    agrupar.NOTAS = Path(a.notas).resolve()
    agrupar.SALIDA = Path(a.salida).resolve()
    agrupar.main(datetime.fromisoformat(a.ahora) if a.ahora else None)


if __name__ == "__main__":
    main()
