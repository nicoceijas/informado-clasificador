"""Clasifica las notas de una recolección y escribe secciones.json.

Uso: python -m clasificador --notas RUTA/datos/notas --config RUTA/config
         [--recoleccion RUTA/datos/ultima_recoleccion.json] --salida secciones.json

secciones.json (docs/formato.md, sección 7):
  {"generado", "recoleccion_fin", "notas": {dia: {id: {"seccion", "tema", "motivo"}}},
   "descartadas": {dia: {id: motivo}}, "estadisticas": {...}}
Va por día, como los archivos del recolector: una misma nota puede estar guardada en dos días.
"""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import yaml

from .secciones import Reglas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--notas", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--recoleccion")
    ap.add_argument("--salida", required=True)
    a = ap.parse_args()
    cfg = Path(a.config)
    reglas = Reglas(yaml.safe_load((cfg / "fuentes.yaml").read_text(encoding="utf-8")),
                    yaml.safe_load((cfg / "temas.yaml").read_text(encoding="utf-8")))
    clasificadas, descartadas, por_tema = {}, {}, {}
    n_clas = n_desc = 0
    for f in sorted(Path(a.notas).glob("*.json")):
        for nid, nota in json.loads(f.read_text(encoding="utf-8")).items():
            r = reglas.clasificar(nota)
            if "descartada" in r:
                descartadas.setdefault(f.stem, {})[nid] = r["descartada"]
                n_desc += 1
            else:
                clasificadas.setdefault(f.stem, {})[nid] = r
                por_tema[r["tema"]] = por_tema.get(r["tema"], 0) + 1
                n_clas += 1
    recoleccion = {}
    if a.recoleccion and Path(a.recoleccion).exists():
        recoleccion = json.loads(Path(a.recoleccion).read_text(encoding="utf-8"))
    salida = {"generado": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "recoleccion_fin": recoleccion.get("fin"),
              "notas": clasificadas, "descartadas": descartadas,
              "estadisticas": {"clasificadas": n_clas, "descartadas": n_desc,
                               "por_tema": dict(sorted(por_tema.items()))}}
    Path(a.salida).parent.mkdir(parents=True, exist_ok=True)
    Path(a.salida).write_text(json.dumps(salida, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(json.dumps(salida["estadisticas"], ensure_ascii=False))


if __name__ == "__main__":
    main()
