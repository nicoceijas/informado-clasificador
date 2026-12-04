"""Ids estables entre corridas (agrupador/continuidad.py, 4/12)."""
from agrupador.continuidad import id_historia, ids_de, ids_temas, notas_historias


def tema(tid, notas, fecha="2026-12-01T10:00:00+00:00"):
    return {"id": tid, "notas": [{"id": n, "fecha": fecha} for n in notas]}


def test_sin_anterior_no_cambia_nada():
    temas = [tema("a", ["1", "2"])]
    assert ids_temas(temas, None) == {}
    assert temas[0]["id"] == "a"
    assert id_historia(temas, "a", None) == "a"


def test_hereda_el_id_si_es_el_mismo_tema():
    anterior = {"temas": {"viejo": ["1", "2", "3"], "otro": ["7", "8"]}, "historias": {}}
    # Entró una nota de id más chico («0»): el id calculado cambió, pero es el mismo tema.
    temas = [tema("nuevo", ["0", "1", "2", "3"]), tema("x", ["9", "10"])]
    cambios = ids_temas(temas, anterior)
    assert cambios == {"nuevo": "viejo"}
    assert [t["id"] for t in temas] == ["viejo", "x"]


def test_no_hereda_si_comparte_menos_de_la_mitad():
    anterior = {"temas": {"viejo": ["1", "2", "3", "4", "5", "6"]}, "historias": {}}
    temas = [tema("nuevo", ["1", "2"])]  # 2 de 6 notas del anterior: no es el mismo tema
    assert ids_temas(temas, anterior) == {}


def test_id_calculado_ocupado_por_otro_tema():
    # El tema «b» heredó el id «a»; el tema que calculó «a» no puede quedarse con ese id.
    anterior = {"temas": {"a": ["1", "2"]}, "historias": {}}
    temas = [tema("a", ["5", "6"]), tema("b", ["1", "2", "3"])]
    ids_temas(temas, anterior)
    ids = [t["id"] for t in temas]
    assert ids[1] == "a" and ids[0] != "a" and len(set(ids)) == 2


def test_historia_conserva_el_id_aunque_cambie_el_ancla():
    viejos = [tema("t1", ["1", "2", "3"], "2026-12-02T10:00:00+00:00")]
    actual = {"temas": [{"id": "t1", "notas": viejos[0]["notas"]}], "historias": [{"id": "t1", "temas": ["t1"]}]}
    previas = notas_historias(ids_de(actual))
    # Se sumó un tema más viejo (t0): antes la historia pasaba a llamarse t0.
    miembros = [tema("t0", ["9"], "2026-11-30T10:00:00+00:00"), tema("t1", ["1", "2", "3"], "2026-12-02T10:00:00+00:00")]
    assert id_historia(miembros, "t0", previas) == "t1"


def test_historia_nueva_usa_el_ancla():
    previas = {"t1": {"1", "2", "3"}}
    miembros = [tema("t5", ["7", "8"])]
    assert id_historia(miembros, "t5", previas) == "t5"
