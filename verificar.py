"""Verificación en sombra: ¿el agrupador mudado a informado-procesamiento da exactamente lo mismo que el agrupador de Informado?

Corre las dos versiones sobre las mismas notas y la misma configuración (las de una copia del
repositorio de Informado), con la misma hora fija y la misma semilla de Python, y compara byte a byte
actual.json y notas_semana.json.

La semilla hace falta porque el agrupador actual depende de ella: con semillas distintas cambian
algunos rótulos de historias (empates que se desempatan por el orden de un conjunto). Eso es del
agrupador de siempre, no de la mudanza; está anotado como pendiente.

Uso: python verificar.py RUTA_A_INFORMADO [--salida verificacion/ultima.json]
"""
import argparse
import filecmp
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

VIEJO = """
import datetime as dt, sys
from pathlib import Path
import informado.agrupar as A
fijo = dt.datetime.fromisoformat(sys.argv[1])
class Fijo(dt.datetime):
    @classmethod
    def now(cls, tz=None):
        return fijo.astimezone(tz) if tz else fijo
A.datetime = Fijo
A.SALIDA = Path(sys.argv[2])
A.main()
"""


def correr(cmd, env, cwd):
    r = subprocess.run(cmd, env=env, cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stdout + r.stderr)
        raise SystemExit(f"Falló: {' '.join(cmd[:4])}…")
    return r.stdout.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("informado")
    ap.add_argument("--salida", default="verificacion/ultima.json")
    a = ap.parse_args()
    inf = Path(a.informado).resolve()
    aqui = Path(__file__).resolve().parent

    publicado = json.loads((inf / "datos/temas/actual.json").read_text(encoding="utf-8"))
    ahora = publicado["generado"]
    commit = subprocess.run(["git", "-C", str(inf), "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True).stdout.strip()

    env = {**os.environ, "PYTHONHASHSEED": "0"}
    with tempfile.TemporaryDirectory() as tmp:
        viejo, nuevo = Path(tmp, "viejo"), Path(tmp, "nuevo")
        sal_viejo = correr([sys.executable, "-c", VIEJO, ahora, str(viejo)], {**env, "PYTHONPATH": str(inf)}, inf)
        sal_nuevo = correr([sys.executable, "-m", "agrupador", "--notas", str(inf / "datos/notas"),
                            "--config", str(inf / "config"), "--salida", str(nuevo), "--ahora", ahora],
                           {**env, "PYTHONPATH": str(aqui)}, aqui)
        iguales = {f: filecmp.cmp(viejo / f, nuevo / f, shallow=False) for f in ("actual.json", "notas_semana.json")}
        estad = json.loads((nuevo / "actual.json").read_text(encoding="utf-8"))["estadisticas"]

    informe = {
        "verificado": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "informado_commit": commit,
        "hora_de_la_corrida": ahora,
        "identico": all(iguales.values()),
        "archivos": iguales,
        "estadisticas": estad,
        "salida_viejo": sal_viejo,
        "salida_nuevo": sal_nuevo,
    }
    Path(a.salida).parent.mkdir(parents=True, exist_ok=True)
    Path(a.salida).write_text(json.dumps(informe, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(informe, ensure_ascii=False, indent=1))
    if not informe["identico"]:
        raise SystemExit("El agrupador mudado NO da lo mismo que el agrupador de Informado.")


if __name__ == "__main__":
    main()
