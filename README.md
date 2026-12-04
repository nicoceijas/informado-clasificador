# informado-procesamiento

Procesamiento de las notas de [Informado](https://github.com/nicoceijas/informado): lo que pasa entre que el recolector captura una nota y la app la muestra. Tiene (o va a tener) dos piezas independientes, cada una con su entrada y su salida:

| Pieza | Qué hace | Estado |
| --- | --- | --- |
| **Agrupador** (`agrupador/`) | Une las notas que cuentan lo mismo en **temas**, une los temas de la semana en **historias**, ordena por impacto y detecta los avisos de «Antes de salir» y «Lo que viene». | **En producción desde el 4/12:** corre acá y publica el JSON que consume Informado. |
| **Clasificador** (`clasificador/`) | Le asigna a cada nota su **sección** de Informado (Política, Economía, Fútbol…, u «otros») y marca las que se descartan (opción A, 4/12). | **En sombra desde el 4/12:** workflow «Clasificar (sombra)», después de cada «Procesar». Compara nota por nota con lo que guarda el recolector de Informado (`verificacion/clasificador.json`). Primera comparación: 10.321 de 10.321 notas idénticas. |

El formato que pasa de una pieza a otra está en [`docs/formato.md`](docs/formato.md).

## Nombres

Para no mezclar (acordado con Nico el 4/12):

- **Agrupador:** el de este repositorio. Hasta el 4/12 corría dentro de Informado (`informado/agrupar.py` y `historias.py`); ese código ya se borró.
- **Clasificador:** la asignación de secciones a cada nota. No arma temas.
- **Agrupador nuevo:** el que se va a probar en paralelo para armar temas por significado.

Ojo: en los datos, cada nota guarda su sección en un campo que se llama `tema`. Es la sección, no el tema.

## Cómo se usa

Todo lo que se sube a `main` entra en el procesamiento siguiente, así que antes de subir hay que correr las pruebas. A mano:

```
pip install -r requirements.txt
python -m agrupador --notas RUTA/datos/notas --config RUTA/config --salida RUTA/datos/temas
```

`--ahora 2026-12-03T12:55:00+00:00` fija la hora de la corrida, para repetir una corrida ya publicada.

## Plan del agrupador

1. **Formato entre piezas** — hecho: `docs/formato.md`.
2. **Mudanza sin cambios** — hecho. Se copió con los mínimos cambios para recibir las carpetas de afuera (`agrupador/config.py`, `agrupador/__main__.py`), con sus pruebas (`tests/`; la configuración de las pruebas es una copia, `config_pruebas/`, y la real sigue en Informado). Corrió en sombra del 3/12 al 4/12 y dio idéntico byte a byte; el 4/12 Informado pasó a usarlo y se borró el código viejo.
3. **Agrupador nuevo en paralelo** — después: comparar por significado (embeddings) y usar el modelo de lenguaje solo en los casos dudosos, contra el actual y sobre la misma semana.

## Cómo llega a la app (desde el 4/12)

Informado no ejecuta el agrupador: consume solo el JSON que se arma acá (pedido de Nico).

1. **Informado** recolecta las notas, las guarda y avisa a este repositorio.
2. **Acá**, el workflow «Procesar y publicar el JSON» (`procesar.py`) toma esa recolección, corre el agrupador con la hora de fin de la recolección, valida el resultado y publica `actual.json`, `notas_semana.json` y `origen.json` en la rama **`publicado`** (un solo commit, que se reemplaza en cada publicación). Si la validación falla, no publica.
3. **Acá mismo**, al publicar, avisa a Informado.
4. **Informado**, con su workflow «Publicar», trae ese JSON, lo revisa (`informado/consumir.py`), lo guarda en `datos/temas/` y publica la app. Si el JSON no sirve, la app sigue con el último bueno.

Los avisos usan la clave `INFORMADO_AVISOS`, un secreto en los dos repositorios que solo permite lanzar workflows. Si falta o vence, cada lado revisa cada 30 minutos si hay algo nuevo y la cadena sigue, más lenta.

Antes del cambio corrió en sombra (`comparar_sombra.py`, ya fuera de uso): con la recolección del 4/12 a las 13:28 UTC, temas, historias, semana, hoy y avisos salieron iguales a los que generaba Informado.

## Verificación

El workflow «Verificación» (`verificar.py`) corre cada 2 horas: vuelve a correr el agrupador sobre las notas de la última corrida de Informado, con la misma hora, y compara byte a byte con lo que publicó. El resultado queda en `verificacion/ultima.json`:

- **idéntico:** la app muestra exactamente lo que da el código;
- **esperando:** el agrupador cambió después de la última corrida de Informado; se compara en la siguiente;
- **distinto:** algo no coincide; el workflow falla a la vista.

## Rótulos estables (arreglado el 4/12)

Hasta el 4/12, el agrupador no daba siempre lo mismo con las mismas notas: unas 35 de 415 historias cambiaban de rótulo entre dos corridas iguales, porque los empates se desempataban por el orden de un conjunto, que depende de la semilla de Python. Ahora las palabras candidatas se recorren en el orden del título y un empate lo gana la que aparece primero. Con 4 semillas distintas, `actual.json` sale idéntico. Los temas, las historias y sus ids no cambiaron; solo esos rótulos. Era una condición para el requisito de títulos estables (`docs/formato.md`, sección 4).

La primera verificación contra lo publicado encontró otro caso: los términos de cada tema (`terminos`, que la app no muestra) se ordenaban con `np.argsort`, que desempata distinto según el procesador de la máquina. Ahora el orden es estable. Desde entonces, lo que publica Informado y lo que da la verificación en otra máquina salen idénticos.
