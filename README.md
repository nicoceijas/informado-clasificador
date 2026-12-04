# informado-procesamiento

Procesamiento de las notas de [Informado](https://github.com/nicoceijas/informado): lo que pasa entre que el recolector captura una nota y la app la muestra. Tiene (o va a tener) dos piezas independientes, cada una con su entrada y su salida:

| Pieza | Qué hace | Estado |
| --- | --- | --- |
| **Agrupador** (`agrupador/`) | Une las notas que cuentan lo mismo en **temas**, une los temas de la semana en **historias**, ordena por impacto y detecta los avisos de «Antes de salir» y «Lo que viene». | **En producción desde el 4/12:** Informado lo instala desde la rama `main` en cada recolección. |
| **Clasificador** (`clasificador/`, todavía no está) | Le asigna a cada nota su **sección** de Informado (Política, Economía, Fútbol…, u «otros»). | Hoy vive dentro del recolector de Informado (`informado/clasificar.py`). Dónde va se decide en la conversación sobre la estructura general. |

El formato que pasa de una pieza a otra está en [`docs/formato.md`](docs/formato.md).

## Nombres

Para no mezclar (acordado con Nico el 4/12):

- **Agrupador:** el de este repositorio. Hasta el 4/12 corría dentro de Informado (`informado/agrupar.py` y `historias.py`); ese código ya se borró.
- **Clasificador:** la asignación de secciones a cada nota. No arma temas.
- **Agrupador nuevo:** el que se va a probar en paralelo para armar temas por significado.

Ojo: en los datos, cada nota guarda su sección en un campo que se llama `tema`. Es la sección, no el tema.

## Cómo se usa

Informado lo instala así en cada corrida (`recolectar.yml`): `pip install "informado-procesamiento @ git+https://github.com/nicoceijas/informado-procesamiento@main"`. Todo lo que se sube a `main` entra en la corrida siguiente, así que antes de subir hay que correr las pruebas.

A mano:

```
pip install -r requirements.txt
python -m agrupador --notas RUTA/datos/notas --config RUTA/config --salida RUTA/datos/temas
```

`--ahora 2026-12-03T12:55:00+00:00` fija la hora de la corrida, para repetir una corrida ya publicada.

## Plan del agrupador

1. **Formato entre piezas** — hecho: `docs/formato.md`.
2. **Mudanza sin cambios** — hecho. Se copió con los mínimos cambios para recibir las carpetas de afuera (`agrupador/config.py`, `agrupador/__main__.py`), con sus pruebas (`tests/`; la configuración de las pruebas es una copia, `config_pruebas/`, y la real sigue en Informado). Corrió en sombra del 3/12 al 4/12 y dio idéntico byte a byte; el 4/12 Informado pasó a usarlo y se borró el código viejo.
3. **Agrupador nuevo en paralelo** — después: comparar por significado (embeddings) y usar el modelo de lenguaje solo en los casos dudosos, contra el actual y sobre la misma semana.

## Procesamiento independiente (en sombra desde el 4/12)

Nico pidió que Informado no ejecute el agrupador sino que consuma solo un JSON ya armado. Para eso, este repositorio procesa por su cuenta:

- `procesar.py` toma la última recolección de Informado (notas y configuración), corre el agrupador con la hora de fin de la recolección, valida el resultado y deja `actual.json`, `notas_semana.json` y `origen.json` (de qué recolección salió).
- El workflow «Procesar y publicar el JSON» lo corre y publica esos archivos en la rama **`publicado`** (un solo commit, que se reemplaza en cada publicación). Si la validación falla, no publica: queda el último JSON bueno.
- Mientras Informado siga generando su propio JSON, `comparar_sombra.py` compara los dos en cada corrida (`comparacion_sombra.json` en la rama `publicado`). Primera comparación (recolección del 4/12, 13:28 UTC): 490 temas y 413 historias iguales, y también la semana, hoy y los avisos.
- Falta: decidir cómo se avisan los repositorios (por ahora, este mira cada 30 minutos si hay una recolección nueva) y que Informado deje de correr el agrupador para solo leer la rama `publicado`.

## Verificación

El workflow «Verificación» (`verificar.py`) corre cada 2 horas: vuelve a correr el agrupador sobre las notas de la última corrida de Informado, con la misma hora, y compara byte a byte con lo que publicó. El resultado queda en `verificacion/ultima.json`:

- **idéntico:** la app muestra exactamente lo que da el código;
- **esperando:** el agrupador cambió después de la última corrida de Informado; se compara en la siguiente;
- **distinto:** algo no coincide; el workflow falla a la vista.

## Rótulos estables (arreglado el 4/12)

Hasta el 4/12, el agrupador no daba siempre lo mismo con las mismas notas: unas 35 de 415 historias cambiaban de rótulo entre dos corridas iguales, porque los empates se desempataban por el orden de un conjunto, que depende de la semilla de Python. Ahora las palabras candidatas se recorren en el orden del título y un empate lo gana la que aparece primero. Con 4 semillas distintas, `actual.json` sale idéntico. Los temas, las historias y sus ids no cambiaron; solo esos rótulos. Era una condición para el requisito de títulos estables (`docs/formato.md`, sección 4).

La primera verificación contra lo publicado encontró otro caso: los términos de cada tema (`terminos`, que la app no muestra) se ordenaban con `np.argsort`, que desempata distinto según el procesador de la máquina. Ahora el orden es estable. Desde entonces, lo que publica Informado y lo que da la verificación en otra máquina salen idénticos.
