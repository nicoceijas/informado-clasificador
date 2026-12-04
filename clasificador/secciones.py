"""Sección del diario y descartes de cada nota.

Copia exacta de lo que hace el recolector de Informado (informado/recolectar.py, `seccion_de_url`,
`titulo_excluido` y la reclasificación de la ventana), para que el clasificador pueda hacerlo por su
cuenta, sin que el recolector conozca las secciones.
"""
import re
from urllib.parse import urlparse

from .clasificar import Clasificador
from .texto import normalizar


def seccion_de_url(url):
    partes = [p for p in urlparse(url).path.split("/") if p]
    if not partes:
        return ""
    s = partes[0].lower()
    # Tramos que no son sección: años (Página/12) o el slug de la nota (Ámbito, Popular).
    if re.fullmatch(r"\d{4}", s) or (len(partes) == 1) or (len(s) > 30 and re.search(r"\d", s)):
        return ""
    return s


def feed_rss(nota):
    """Nombre del primer feed RSS en el que apareció la nota (sin el feed «ultimo»), o ''."""
    return next((e.split("rss:", 1)[1] for e in nota.get("fuentes", [])
                 if "/rss:" in e and not e.endswith("rss:ultimo")), "")


class Reglas:
    """Todo lo que hace falta para clasificar una nota: secciones, exclusiones y tema por defecto."""

    def __init__(self, cfg_fuentes, cfg_temas):
        self.clasif = Clasificador(cfg_temas)
        self.diarios = cfg_fuentes.get("diarios", {})
        comunes = set(cfg_fuentes.get("excluir_secciones_comunes", []))
        self.excl_por_diario = {k: comunes | set(d.get("excluir_secciones", [])) for k, d in self.diarios.items()}
        self.excl_titulos = [normalizar(t) for t in cfg_fuentes.get("excluir_titulos", [])]
        self.excl_patrones = [re.compile(p) for p in cfg_fuentes.get("excluir_titulos_patrones", [])]
        self.excl_vivo = [re.compile(p, re.I) for p in cfg_fuentes.get("excluir_titulos_vivo", [])]

    def titulo_excluido(self, titulo):
        t = normalizar(titulo)
        for x in self.excl_titulos:
            if x in t:
                return f"titulo:{x}"
        for p in self.excl_patrones:
            if p.search(t):
                return f"patron:{p.pattern[:40]}"
        for p in self.excl_vivo:
            if p.search(titulo):
                return f"en_vivo:{p.pattern[:40]}"
        return None

    def seccion(self, nota):
        """Sección del diario: la de la URL o, si el clasificador no la conoce, la del feed."""
        excl = self.excl_por_diario.get(nota.get("diario"), set())
        sec = seccion_de_url(nota.get("url", ""))
        feed = feed_rss(nota)
        if feed and not self.clasif.conoce(sec) and sec not in excl:
            sec = feed.replace("_", "-")
        return sec

    def clasificar(self, nota):
        """{"seccion", "tema", "motivo"} o {"descartada": motivo}."""
        sec = self.seccion(nota)
        if sec in self.excl_por_diario.get(nota.get("diario"), set()):
            return {"descartada": f"seccion:{sec}"}
        excluido = self.titulo_excluido(nota.get("titulo", ""))
        if excluido:
            return {"descartada": excluido}
        tema, motivo = self.clasif.clasificar({**nota, "seccion": sec},
                                              self.diarios.get(nota.get("diario"), {}).get("tema_por_defecto"))
        return {"seccion": sec, "tema": tema, "motivo": motivo}
