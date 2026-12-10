"""Datos del curso desde la interfaz grafica: el porcentaje maximo de faltas, la configuracion inicial (porcentaje y
primeras asignaturas), terminar el año escolar (guardar la base de datos en la carpeta cursos) y consultar los cursos
guardados, que se abren en solo lectura."""
import os
from datetime import date

from acciones.db_check import CURSOS_PATH, DB_PATH, conectar

MAX_HORAS = 800


def _entero(valor, minimo, maximo, mensaje):
    if isinstance(valor, bool) or not isinstance(valor, (int, str)):
        raise ValueError(mensaje)
    texto = str(valor).strip()
    if not texto.isdecimal() or not minimo <= int(texto) <= maximo:
        raise ValueError(mensaje)
    return int(texto)


def _porcentaje(valor):
    return _entero(valor, 1, 100, "El porcentaje tiene que ser un numero entre 1 y 100")


def leer_limite():
    """Porcentaje maximo de horas que se puede faltar en cada asignatura, o None si aun no se ha elegido."""
    with conectar() as con:
        fila = con.execute("SELECT valor FROM config WHERE clave = 'porcentaje_maximo'").fetchone()
    return int(fila[0]) if fila else None


def cambiar_limite(datos):
    porcentaje = _porcentaje(datos.get("porcentaje"))
    with conectar() as con:
        con.execute("INSERT OR REPLACE INTO config (clave, valor) VALUES ('porcentaje_maximo', ?)", (str(porcentaje),))


def configurar(datos):
    """Primer inicio: guarda el porcentaje y las asignaturas que ha escrito el usuario (al menos una)."""
    porcentaje = _porcentaje(datos.get("porcentaje"))
    lista = datos.get("asignaturas")
    if not isinstance(lista, list) or not lista:
        raise ValueError("Añade al menos una asignatura")

    with conectar() as con:
        vistos = [fila[0].lower() for fila in con.execute("SELECT nombre FROM asignaturas").fetchall()]
    nuevas = []
    for asignatura in lista:
        if not isinstance(asignatura, dict):
            raise ValueError("Datos de asignatura incorrectos")
        nombre = asignatura.get("nombre").strip() if isinstance(asignatura.get("nombre"), str) else ""
        if not 1 <= len(nombre) <= 60:
            raise ValueError("El nombre debe tener entre 1 y 60 caracteres")
        if nombre.lower() in vistos:
            raise ValueError("Ya existe una asignatura llamada {}".format(nombre))
        vistos.append(nombre.lower())
        horas = _entero(asignatura.get("horas"), 1, MAX_HORAS,
                        "Las horas tienen que ser un numero entre 1 y {}".format(MAX_HORAS))
        nuevas.append((nombre, horas))

    with conectar() as con:
        con.execute("INSERT OR REPLACE INTO config (clave, valor) VALUES ('porcentaje_maximo', ?)", (str(porcentaje),))
        con.executemany("INSERT INTO asignaturas (nombre, horas) VALUES (?, ?)", nuevas)


def nombre_curso():
    """Curso escolar al que pertenecen los datos (por ejemplo 2025-2026), segun la fecha de la primera falta o la de
    hoy si no hay faltas. El curso empieza en septiembre."""
    with conectar() as con:
        fila = con.execute("SELECT MIN(fecha) FROM faltas").fetchone()
    dia = date.fromisoformat(fila[0]) if fila and fila[0] else date.today()
    inicio = dia.year if dia.month >= 9 else dia.year - 1
    return "{}-{}".format(inicio, inicio + 1)


def terminar_año():
    """Mueve la base de datos a la carpeta cursos con el nombre del curso, sin sobrescribir otro curso guardado.
    Al volver a abrir la app empieza la configuracion desde cero. Devuelve el nombre con el que se ha guardado."""
    if not DB_PATH.exists():
        return None
    nombre = nombre_curso()
    CURSOS_PATH.mkdir(exist_ok=True)
    destino = CURSOS_PATH / "{}.db".format(nombre)
    copia = 2
    while destino.exists():
        destino = CURSOS_PATH / "{} ({}).db".format(nombre, copia)
        copia += 1
    os.replace(DB_PATH, destino)
    return destino.stem


def cursos_anteriores():
    """Nombres de los cursos guardados, el mas reciente primero."""
    if not CURSOS_PATH.exists():
        return []
    return [ruta.stem for ruta in sorted(CURSOS_PATH.glob("*.db"), reverse=True)]


def leer_curso_anterior(nombre):
    """Limite, asignaturas y faltas de un curso guardado. Solo acepta nombres de la lista (nunca una ruta cualquiera)."""
    if nombre not in cursos_anteriores():
        raise ValueError("Ese curso no existe")
    with conectar(CURSOS_PATH / "{}.db".format(nombre)) as con:
        fila = con.execute("SELECT valor FROM config WHERE clave = 'porcentaje_maximo'").fetchone()
        asignaturas = con.execute("SELECT nombre, horas FROM asignaturas ORDER BY rowid").fetchall()
        faltas = con.execute("SELECT asignatura, horas, justificada FROM faltas").fetchall()
    return {"nombre": nombre, "limite": int(fila[0]) if fila else None,
            "asignaturas": [{"nombre": n, "horas": h} for n, h in asignaturas],
            "faltas": [{"asignatura": a, "horas": h, "justificada": j} for a, h, j in faltas]}
