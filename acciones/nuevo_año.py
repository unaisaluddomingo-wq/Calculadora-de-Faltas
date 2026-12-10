import os
from datetime import date

from acciones.db_check import CURSOS_PATH, DB_PATH, conectar


def _nombre_curso():
    """Curso escolar al que pertenecen los datos (por ejemplo 2025-2026), segun la fecha de la primera falta o la de
    hoy si no hay faltas. El curso empieza en septiembre."""
    with conectar() as con:
        fila = con.execute("SELECT MIN(fecha) FROM faltas").fetchone()
    dia = date.fromisoformat(fila[0]) if fila and fila[0] else date.today()
    inicio = dia.year if dia.month >= 9 else dia.year - 1
    return "{}-{}".format(inicio, inicio + 1)


def _guardar_curso():
    """Mueve la base de datos a la carpeta cursos con el nombre del curso. Devuelve el nombre con el que se guarda."""
    nombre = _nombre_curso()
    CURSOS_PATH.mkdir(exist_ok=True)
    destino = CURSOS_PATH / "{}.db".format(nombre)
    copia = 2
    while destino.exists():  # si ya hay un curso con ese nombre no se sobrescribe
        destino = CURSOS_PATH / "{} ({}).db".format(nombre, copia)
        copia += 1
    os.replace(DB_PATH, destino)
    return destino.stem


def nuevo_año():

    #Termina el año escolar guardando la base de datos en la carpeta cursos. Devuelve True si se ha terminado, para que
    #el menu cierre el programa

    os.system("cls")
    print("¿Seguro que quieres terminar el año escolar?")
    print("Tus faltas, asignaturas y porcentaje se guardarán como el curso {} y el programa se cerrará.".format(
        _nombre_curso()))
    print("La próxima vez empezarás de cero. El curso guardado se puede ver en Consultar > Ver un curso anterior.")

    decision = ""
    while decision not in ("s", "n"):
        decision = input("¿Quieres terminar el año escolar? (S/N): ").strip().lower()
        if decision not in ("s", "n"):
            print("Responde S (sí) o N (no)")

    if decision == "n":
        print("No se ha cambiado nada")
        input("Pulsa Enter para continuar")
        return False

    nombre = _guardar_curso() if DB_PATH.exists() else None

    os.system("cls")
    if nombre:
        print("El curso se ha guardado como {}. Puedes verlo en Consultar > Ver un curso anterior.".format(nombre))
    print("La próxima vez que abras el programa empezarás de cero, eligiendo el porcentaje y tus asignaturas.")
    print("¡Mucha suerte en tu nuevo año escolar!")
    input("Pulsa Enter para salir")
    return True
