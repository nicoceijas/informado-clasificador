"""Compara el JSON que publicó informado-procesamiento con el que todavía genera Informado.

Sirve mientras las dos cosas conviven (etapa en sombra). Las dos salen de la misma recolección,
pero no exactamente a la misma hora: Informado usa la hora de su corrida y procesamiento usa la
hora de fin de la recolección. Por eso no se compara byte a byte sino por partes: qué temas e
historias hay, qué notas tiene cada uno, la semana, hoy y los avisos.

Uso: python comparar_sombra.py CARPETA_PUBLICADA RUTA_A_INFORMADO SALIDA.json
"""
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path


def cargar(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def main():
    pub, inf, salida = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    nuevo = cargar(pub / "actual.json")
    viejo = cargar(inf / "datos/temas/actual.json")
    origen = cargar(pub / "origen.json")

    inicio = datetime.fromisoformat(origen["recoleccion_inicio"])
    gen_viejo = datetime.fromisoformat(viejo["generado"])
    misma = inicio <= gen_viejo <= datetime.fromisoformat(origen["recoleccion_fin"]) + timedelta(minutes=15)

    def notas_por(items, clave="notas"):
        return {x["id"]: sorted(n["id"] if isinstance(n, dict) else n for n in x.get(clave, [])) for x in items}

    tn, tv = notas_por(nuevo["temas"]), notas_por(viejo["temas"])
    hn = {h["id"]: (sorted(h["temas"]), h["titulo"]) for h in nuevo["historias"]}
    hv = {h["id"]: (sorted(h["temas"]), h["titulo"]) for h in viejo["historias"]}
    informe = {
        "comparado": origen["procesado"],
        "misma_recoleccion": misma,
        "generado_procesamiento": nuevo["generado"],
        "generado_informado": viejo["generado"],
        "temas": {"procesamiento": len(tn), "informado": len(tv),
                  "con_las_mismas_notas": sum(1 for i in tn if tv.get(i) == tn[i])},
        "historias": {"procesamiento": len(hn), "informado": len(hv),
                      "iguales": sum(1 for i in hn if hv.get(i) == hn[i])},
        "semana_igual": nuevo["semana"]["propuestos"] == viejo["semana"]["propuestos"],
        "hoy_igual": nuevo["hoy"]["historias"] == viejo["hoy"]["historias"],
        "avisos_iguales": nuevo["afecta"] == viejo["afecta"] and nuevo["tu_dia"] == viejo["tu_dia"],
    }
    informe["todo_igual"] = (misma and informe["temas"]["con_las_mismas_notas"] == len(tn) == len(tv)
                             and informe["historias"]["iguales"] == len(hn) == len(hv)
                             and informe["semana_igual"] and informe["hoy_igual"] and informe["avisos_iguales"])
    salida.write_text(json.dumps(informe, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(informe, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
