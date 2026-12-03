"""Consultas a la base de datos a partir del texto que escribe el usuario.

En ambas variantes el valor del usuario viaja como PARÁMETRO, separado de la
instrucción SQL; el motor nunca lo interpreta como código.
"""
from .models import Pelicula


def buscar_orm(termino):
    """Variante recomendada: ORM de Django.

    `titulo__icontains=termino` genera `... LIKE %s ESCAPE '\\'` y envía el valor
    como parámetro al driver; Django escapa además los comodines % y _.
    """
    return Pelicula.objects.filter(titulo__icontains=termino)


def _escapar_comodines_like(valor):
    """Los parámetros evitan la inyección, pero % y _ siguen siendo comodines
    de LIKE. Se escapan para que se busquen como texto literal."""
    return valor.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def buscar_sql_parametrizado(termino):
    """Misma búsqueda con SQL explícito y consulta parametrizada.

    La instrucción lleva el marcador `%s` y el valor se pasa aparte en la lista
    de parámetros. NUNCA se concatena ni se formatea `termino` dentro del SQL.
    (El nombre de la tabla sale de los metadatos del modelo, no del usuario.)
    """
    patron = f"%{_escapar_comodines_like(termino)}%"
    sql = (
        f"SELECT * FROM {Pelicula._meta.db_table} "
        "WHERE titulo LIKE %s ESCAPE '\\' "
        "ORDER BY titulo"
    )
    return list(Pelicula.objects.raw(sql, [patron]))
