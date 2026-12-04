"""Clasificador de Informado: le asigna a cada nota su sección de Informado (el campo `tema`).

Segunda pieza de informado-procesamiento (estructura aprobada por Nico el 4/12). Hace lo que hoy hace
el recolector de Informado al reclasificar la ventana de notas, y nada más:

1. Decide la sección del diario de cada nota (la de la URL o, si el clasificador no la conoce, la del
   feed RSS en el que apareció).
2. Decide si la nota se descarta (opción A, elegida por Nico el 4/12): secciones excluidas, títulos
   excluidos, coberturas «EN VIVO» y notas automáticas de partidos. Hoy el recolector las borra; acá
   se marcan como descartadas con su motivo.
3. Le asigna la sección de Informado (`tema`) y el motivo (`clasificar.py`, copiado sin cambios de
   informado/clasificar.py).

Por ahora corre en sombra: se compara nota por nota con lo que guardó el recolector.
"""
