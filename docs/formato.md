# Formato entre las piezas de Informado

Versión 1 · 3/12/2026. Describe lo que pasa hoy de una pieza a otra. Cualquier cambio en estos formatos se acuerda antes con Nico, porque rompe a quien lee.

```
recolector ──notas──▶ clasificador ──temas──▶ titulador ──títulos──▶ app
(informado)          (informado-clasificador)  (informado-titulos)    (informado/app)
     ▲                       │                                          ▲
     └──── configuración ────┘ (config/ en informado)                   │
                             └──────────────── temas ───────────────────┘
```

| Pieza | Repositorio | Lee | Escribe |
| --- | --- | --- | --- |
| Recolector | `informado` (`informado/recolectar.py`) | RSS, sitemaps y portadas de 9 diarios; `config/fuentes.yaml`, `config/temas.yaml` | `datos/notas/AAAA-MM-DD.json` |
| Clasificador | `informado-clasificador` | `datos/notas/`, `config/` | `datos/temas/actual.json`, `datos/temas/notas_semana.json` |
| Titulador (prueba) | `informado-titulos` | `datos/temas/actual.json` | todavía no publica (formato propuesto abajo) |
| App | `informado` (`app/`) | `actual.json`, `notas_semana.json`, `indicadores.json`, `alertas_smn.json`, `tiempo.json` | nada (solo el teléfono del usuario) |

## 1. Notas (recolector → clasificador)

Un archivo por día de publicación en `datos/notas/`, con las últimas 3 semanas. Cada archivo es un objeto `{id_nota: nota}`. Campos de cada nota:

| Campo | Tipo | Qué es |
| --- | --- | --- |
| `id` | texto | 12 caracteres, estable para la misma nota |
| `diario` | texto | clave del diario en `config/fuentes.yaml` (`clarin`, `lanacion`, …) |
| `url` | texto | enlace a la nota |
| `titulo`, `bajada` | texto | tal como los publica el diario (bajada recortada) |
| `fecha` | ISO 8601 con zona | publicación |
| `seccion` | texto | sección según el diario (puede venir vacía) |
| `tema` | texto | sección de Informado que asignó el recolector (`politica`, `economia`, `futbol`, …, `otros`) |
| `palabras_clave` | lista | del sitemap, si las hay |
| `edicion_impresa` | sí/no | salió en la edición impresa |
| `home_mejor_pos` | número o nulo | mejor posición en la portada (1 = principal) |
| `fuentes`, `titulo_de`, `visto_primero`, `visto_ultimo` | | de dónde y cuándo se la vio |

Nunca se guarda el cuerpo de la nota.

## 2. Configuración (Informado → clasificador)

Sigue en `config/` del repositorio de Informado, porque ahí la edita la tarea de errores. El clasificador la recibe como carpeta (`--config`). Usa:

- `fuentes.yaml`: `diarios` (nombre, portada, patrón de id en la URL), `servicio_sin_tema`, listas de clima (`clima_tema_principal`, `clima_exterior`, `clima_argentina`).
- `temas.yaml`: `temas` (nombre de cada sección) y `futbol_equipos`.

Las listas que están en el código (`TITULOS_SERVICIO`, `AFECTA`, `OTRA_CORTE`, `NO_ROTULO`, …) viajaron con el código y, desde que Informado use el clasificador nuevo, se editan en este repositorio.

## 3. Temas (clasificador → app y titulador)

`datos/temas/actual.json`. Claves de primer nivel:

| Clave | Qué es |
| --- | --- |
| `generado` | hora de la corrida (ISO) |
| `temas` | grupos de notas que cuentan lo mismo (ver abajo) |
| `historias` | temas de 7 días unidos por sección: lo que la app muestra como «tema» |
| `semana` | `propuestos` (ids de historias, por impacto), `propuestos_cuota` (variedad), `afuera`, `afuera_cuota`, `propuestos_temas`, `desde`, `hasta`, `criterio` |
| `hoy` | `fecha`, `temas` e `historias` de hoy, ordenados |
| `afecta`, `tu_dia` | avisos de «Antes de salir» y «Lo que viene» (`paros`), dólar y clima |
| `secciones`, `diarios` | nombres para mostrar |
| `parametros`, `estadisticas` | con qué parámetros se corrió y cuánto dio |

Tema (`temas[]`): `id`, `titulo` (titular representativo), `terminos`, `seccion`, `seccion_nombre`, `puntaje`, `convergencia`, `jerarquia`, `diarios`, `n_notas`, `n_tapas_home`, `dias` (notas por día), `en_seguimiento`, `activo_hoy`, `puntaje_hoy`, `ultima`, `notas` (cada una: `id`, `diario`, `titulo`, `bajada`, `url`, `fecha`, `edicion_impresa`, `home_mejor_pos`).

Historia (`historias[]`): `id`, `temas` (ids), `seccion`, `seccion_nombre`, `titulo` (rótulo automático de 3 palabras), `ultimo` (último titular), `n_diarios`, `n_notas`, `n_dias`, `desde`, `dias`, `hoy`, `convergencia`, `jerarquia`, `tapas`, `puntaje`, `puesto`, `feed` (por día, con eventos: `tema`, `titulo`, `fecha`, `notas`).

`datos/temas/notas_semana.json`: lista para la búsqueda, cada nota como `{i: id, d: diario, t: título, u: url, f: fecha (16 caracteres), s: sección}`.

## 4. Títulos (titulador → app) · propuesta, todavía no se publica

`titulos.json`, que la app leería además de `actual.json`. Si falta o un tema no está, la app usa el `titulo` de la historia, como hoy.

```json
{
  "generado": "2026-12-03T13:00:00+00:00",
  "temas_de": "2026-12-03T12:55:00+00:00",
  "modelo": "qwen3.5-4b",
  "titulos": {
    "<id de historia>": {"titulo": "Murió Warren Buffett a los 96 años",
                          "hecho_central": "Murió Warren Buffett", "control_ok": true}
  }
}
```

`temas_de` es el `generado` del `actual.json` que se tituló: si no coincide con el que tiene la app, igual sirve para las historias cuyo id siga existiendo.
