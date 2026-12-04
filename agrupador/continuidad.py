"""Identificadores estables entre corridas (4/12, pedido de Nico).

El id de un tema sale de la nota de id más chico (sha1 del mínimo), y el de una historia es el del
tema que empezó primero. Con eso, la misma historia cambiaba de id cuando entraba una nota con id
más chico, cuando la nota que daba el id salía de la ventana de 7 días o cuando se sumaba a la
historia un tema más viejo. Medido el 4/12 en 11 corridas: entre 0 y 8 historias por corrida (29 en
total, 15 de ellas visibles en la app) y 19 temas.

Arreglo: cada corrida recibe los ids de la corrida anterior con sus notas (ids_anterior.json) y
hereda el id cuando un tema es «el mismo» que uno anterior: comparten al menos la mitad de las notas
de los dos lados. Como los temas no comparten notas, cada tema nuevo puede heredar de un solo tema
anterior; si dos candidatos empatan, decide un orden fijo (más notas en común, después los ids).
La historia mantiene su id si la anterior era la misma (mismo criterio, con todas sus notas) y ese id
sigue siendo el de uno de sus temas: la app supone que el id de una historia es el de uno de sus
temas (`semana.propuestos` se busca en `historia.temas`).

Sin corrida anterior, todo queda como antes. El resultado depende solo de las notas y de
ids_anterior.json, así que la verificación puede repetirlo.
"""
import hashlib


def ids_de(actual):
    """De un actual.json publicado, lo que necesita la corrida siguiente: notas de cada tema y temas de cada historia."""
    return {
        "generado": actual.get("generado"),
        "temas": {t["id"]: sorted(n["id"] for n in t["notas"]) for t in actual.get("temas", [])},
        "historias": {h["id"]: list(h["temas"]) for h in actual.get("historias", [])},
    }


def _emparejar(nuevos, anteriores):
    """nuevos y anteriores: {clave: set de notas}. Devuelve {clave nueva: clave anterior}.

    Se empareja si comparten al menos la mitad de las notas de los dos lados. Cada clave se usa una vez.
    """
    duenio = {}
    for k, notas in anteriores.items():
        for n in notas:
            duenio.setdefault(n, k)
    candidatos = []
    for k, notas in nuevos.items():
        cuenta = {}
        for n in notas:
            if n in duenio:
                cuenta[duenio[n]] = cuenta.get(duenio[n], 0) + 1
        for ka, m in cuenta.items():
            if 2 * m >= len(notas) and 2 * m >= len(anteriores[ka]):
                candidatos.append((-m, k, ka))
    candidatos.sort()
    par, usados = {}, set()
    for _, k, ka in candidatos:
        if k not in par and ka not in usados:
            par[k] = ka
            usados.add(ka)
    return par


def ids_temas(temas, anterior):
    """Cambia el id de cada tema por el de la corrida anterior cuando es el mismo tema.

    Devuelve {id calculado: id final} (solo los que cambian). Modifica `temas` en el lugar.
    """
    if not anterior or not anterior.get("temas"):
        return {}
    previos = {k: set(v) for k, v in anterior["temas"].items()}
    actuales = {t["id"]: {n["id"] for n in t["notas"]} for t in temas}
    par = _emparejar(actuales, previos)
    usados = set(par.values())
    final = {}
    for t in temas:  # primero los que heredan, después el resto (orden fijo: el de la lista)
        if t["id"] in par:
            final[t["id"]] = par[t["id"]]
    for t in temas:
        if t["id"] in par:
            continue
        nuevo, k = t["id"], 0
        while nuevo in usados:  # el id calculado ya lo heredó otro tema: se busca uno libre
            k += 1
            nuevo = hashlib.sha1(f"{t['id']}:{k}".encode()).hexdigest()[:10]
        final[t["id"]] = nuevo
        usados.add(nuevo)
    cambios = {}
    for t in temas:
        if final[t["id"]] != t["id"]:
            cambios[t["id"]] = final[t["id"]]
            t["id"] = final[t["id"]]
    return cambios


def id_historia(miembros, ancla_id, previas):
    """Id de una historia: el de la anterior si es la misma y su id sigue entre los temas; si no, el del ancla.

    previas: {id historia anterior: set de notas}, o None.
    """
    if not previas:
        return ancla_id
    notas = {n["id"] for t in miembros for n in t["notas"]}
    ids = {t["id"] for t in miembros}
    candidatos = [hid for hid in ids if hid in previas]
    mejor = None
    for hid in sorted(candidatos):
        m = len(notas & previas[hid])
        if 2 * m >= len(notas) and 2 * m >= len(previas[hid]) and (mejor is None or m > mejor[0]):
            mejor = (m, hid)
    return mejor[1] if mejor else ancla_id


def notas_historias(anterior):
    """{id historia anterior: set de notas}, armado con las notas de sus temas."""
    if not anterior or not anterior.get("historias"):
        return None
    temas = anterior.get("temas", {})
    return {hid: {n for t in tids for n in temas.get(t, [])} for hid, tids in anterior["historias"].items()}
