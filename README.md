# informado-clasificador

Clasificador de notas en temas para [Informado](https://github.com/nicoceijas/informado): toma las notas que junta el recolector y arma los temas, las historias de la semana, lo de hoy y los avisos que lee la app.

Es el agrupador que corría dentro de Informado (`informado/agrupar.py` y `historias.py`), mudado el 3/12/2026 **sin cambiar el comportamiento**. El formato que pasa de una pieza a otra está en [`docs/formato.md`](docs/formato.md).

## Cómo se usa

```
pip install -r requirements.txt
python -m clasificador --notas RUTA/datos/notas --config RUTA/config --salida RUTA/datos/temas
```

`--ahora 2026-12-03T12:55:00+00:00` fija la hora de la corrida, para repetir una corrida ya publicada.

## Plan

1. **Formato entre piezas** — hecho: `docs/formato.md`.
2. **Mudanza sin cambios** — en curso.
   - Código copiado con los mínimos cambios para recibir las carpetas de afuera (`clasificador/config.py`, `clasificador/__main__.py`).
   - Pruebas del agrupador mudadas (`tests/`). La configuración de las pruebas es una copia (`config_pruebas/`); la real sigue en Informado.
   - **Verificación en sombra** (`verificar.py`, workflow «Verificación en sombra»): corre el agrupador de Informado y este sobre las mismas notas, con la misma hora y la misma semilla, y compara byte a byte. Resultado en `verificacion/ultima.json`.
   - Falta, con aprobación de Nico: que Informado deje de correr su agrupador y corra este (`pip install` desde este repositorio en `recolectar.yml`), y borrar el código viejo de Informado.
3. **Clasificador nuevo en paralelo** — después: comparar por significado (embeddings) y usar el modelo de lenguaje solo en los casos dudosos, contra el actual y sobre la misma semana.

## Algo que apareció en la mudanza

El agrupador actual no da siempre lo mismo con las mismas notas: algunos rótulos de historias cambian según la semilla de Python (empates que se desempatan por el orden de un conjunto). En una prueba con los datos del 3/12, 49 de 424 historias cambiaron de rótulo entre dos corridas iguales. Por eso la verificación fija la semilla. Arreglarlo cambia comportamiento, así que queda propuesto a Nico.
