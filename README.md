# informado-procesamiento

Procesamiento de las notas de [Informado](https://github.com/nicoceijas/informado): lo que pasa entre que el recolector captura una nota y la app la muestra. Tiene (o va a tener) dos piezas independientes, cada una con su entrada y su salida:

| Pieza | Qué hace | Estado |
| --- | --- | --- |
| **Agrupador** (`agrupador/`) | Une las notas que cuentan lo mismo en **temas**, une los temas de la semana en **historias**, ordena por impacto y detecta los avisos de «Antes de salir» y «Lo que viene». | Mudado sin cambios desde Informado; corre en sombra y da idéntico. |
| **Clasificador** (`clasificador/`, todavía no está) | Le asigna a cada nota su **sección** de Informado (Política, Economía, Fútbol…, u «otros»). | Hoy vive dentro del recolector de Informado (`informado/clasificar.py`). Dónde va se decide en la conversación sobre la estructura general. |

El formato que pasa de una pieza a otra está en [`docs/formato.md`](docs/formato.md).

## Nombres

Para no mezclar (acordado con Nico el 4/12):

- **Agrupador actual:** el que corre dentro de Informado (`informado/agrupar.py` y `historias.py`) y alimenta la app.
- **Agrupador (copia):** el de este repositorio, idéntico al actual.
- **Clasificador:** la asignación de secciones a cada nota. No arma temas.
- **Agrupador nuevo:** el que se va a probar en paralelo para armar temas por significado.

Ojo: en los datos, cada nota guarda su sección en un campo que se llama `tema`. Es la sección, no el tema.

## Cómo se usa

```
pip install -r requirements.txt
python -m agrupador --notas RUTA/datos/notas --config RUTA/config --salida RUTA/datos/temas
```

`--ahora 2026-12-03T12:55:00+00:00` fija la hora de la corrida, para repetir una corrida ya publicada.

## Plan del agrupador

1. **Formato entre piezas** — hecho: `docs/formato.md`.
2. **Mudanza sin cambios** — hecho, en sombra.
   - Código copiado con los mínimos cambios para recibir las carpetas de afuera (`agrupador/config.py`, `agrupador/__main__.py`).
   - Pruebas mudadas (`tests/`). La configuración de las pruebas es una copia (`config_pruebas/`); la real sigue en Informado.
   - **Verificación en sombra** (`verificar.py`, workflow «Verificación en sombra», cada 6 horas): corre el agrupador actual y la copia sobre las mismas notas, con la misma hora y la misma semilla, y compara byte a byte. Resultado en `verificacion/ultima.json`.
   - Falta, con aprobación de Nico: que Informado deje de correr su agrupador y use este.
3. **Agrupador nuevo en paralelo** — después: comparar por significado (embeddings) y usar el modelo de lenguaje solo en los casos dudosos, contra el actual y sobre la misma semana.

Mientras Informado siga usando su agrupador, todo cambio a `informado/agrupar.py` o `historias.py` hay que repetirlo acá. Si no, la verificación da «distinto».

## Algo que apareció en la mudanza

El agrupador actual no da siempre lo mismo con las mismas notas: algunos rótulos de historias cambian según la semilla de Python (empates que se desempatan por el orden de un conjunto). Con los datos del 3/12, 49 de 424 historias cambiaron de rótulo entre dos corridas iguales. Por eso la verificación fija la semilla. Arreglarlo cambia comportamiento, así que queda propuesto a Nico. Tiene que ver con el requisito de títulos estables (`docs/formato.md`, sección 4).
