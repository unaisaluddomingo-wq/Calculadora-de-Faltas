"""Conexion con la base de datos (SQLite). Si no existe se crea. Las consultas de cada accion estan en el fichero
de la propia accion, que usa conectar() para acceder a la base de datos."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "database.db"
# Al terminar el año escolar la base de datos se mueve aqui con el nombre del curso (por ejemplo 2025-2026.db)
CURSOS_PATH = DB_PATH.parent / "cursos"


@contextmanager
def conectar(ruta=None):
    """Abre una conexion a la base de datos: guarda los cambios al salir del with y siempre cierra la conexion.
    Con ruta abre la base de datos de un curso anterior en solo lectura, para que no se pueda modificar."""
    if ruta is None:
        con = sqlite3.connect(DB_PATH)
    else:
        con = sqlite3.connect("{}?mode=ro".format(Path(ruta).resolve().as_uri()), uri=True)
    try:
        with con:
            yield con
    finally:
        con.close()


def comprobar_db():
    """Crea la base de datos y la tabla si no existen. Si ya existen, no toca nada."""
    with conectar() as con:
        con.execute(
            """CREATE TABLE IF NOT EXISTS faltas (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   asignatura TEXT NOT NULL,
                   fecha TEXT NOT NULL,
                   justificada INTEGER NOT NULL CHECK (justificada IN (0, 1)),
                   horas INTEGER NOT NULL CHECK (horas > 0)
               )"""
        )
        con.execute(
            """CREATE TABLE IF NOT EXISTS config (
                   clave TEXT PRIMARY KEY,
                   valor TEXT NOT NULL
               )"""
        )
        con.execute(
            """CREATE TABLE IF NOT EXISTS asignaturas (
                   nombre TEXT PRIMARY KEY COLLATE NOCASE,
                   horas INTEGER NOT NULL CHECK (horas > 0)
               )"""
        )
