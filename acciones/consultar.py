import msvcrt
import os
import time

from acciones.db_check import CURSOS_PATH, conectar

POR_PAGINA = 5


def _tabla(cabeceras, filas):
    """Devuelve el texto de una tabla en ASCII al estilo del cliente de MySQL."""
    anchos = [max(len(str(celda)) for celda in columna) for columna in zip(cabeceras, *filas)]
    separador = "+" + "+".join("-" * (ancho + 2) for ancho in anchos) + "+"

    def linea(celdas):
        return "|" + "|".join(" {} ".format(str(celda).ljust(ancho)) for celda, ancho in zip(celdas, anchos)) + "|"

    return "\n".join([separador, linea(cabeceras), separador] + [linea(fila) for fila in filas] + [separador])


def _elegir(cabeceras, filas, pregunta):
    """Muestra la tabla de 5 en 5 (flechas para cambiar de pagina) y devuelve la fila elegida.
    El usuario escribe el numero de la primera columna (sin el punto final)."""
    paginas = (len(filas) - 1) // POR_PAGINA + 1
    pagina = 0
    escrito = ""
    aviso = ""
    while True:
        os.system("cls")
        print("\033[3J\033[H", end="")  # borra tambien lo que quede en el historial de la terminal
        inicio = pagina * POR_PAGINA
        print(_tabla(cabeceras, filas[inicio:inicio + POR_PAGINA]))
        if paginas > 1:
            print("Página {}/{} (usa las flechas para cambiar de página)".format(pagina + 1, paginas))
        print("0. Volver sin elegir (o pulsa Esc)")
        if aviso:
            print(aviso)
            aviso = ""
        print("{}{}".format(pregunta, escrito), end="", flush=True)

        tecla = msvcrt.getwch()
        flecha = ""
        if tecla in ("\x00", "\xe0"):
            flecha = msvcrt.getwch()
        elif tecla == "\x1b":
            time.sleep(0.05)  # deja llegar el resto de la secuencia si es una flecha y no un Esc
            if not msvcrt.kbhit():
                print()
                return None  # Esc solo: volver sin elegir nada
            # algunas terminales envian las flechas como secuencias ANSI: ESC [ A/B/C/D
            if msvcrt.getwch() in ("[", "O") and msvcrt.kbhit():
                flecha = {"A": "H", "B": "P", "C": "M", "D": "K"}.get(msvcrt.getwch(), "")
        if flecha:
            if flecha in ("K", "H"):
                pagina = max(pagina - 1, 0)
            elif flecha in ("M", "P"):
                pagina = min(pagina + 1, paginas - 1)
        elif tecla == "\r":
            if escrito == "0":
                print()
                return None
            for fila in filas:
                if str(fila[0]).rstrip(".") == escrito:
                    print()
                    return fila
            aviso = "No hay ninguna opción con el número {}".format(escrito) if escrito else "Escribe un número y pulsa Enter"
            escrito = ""
        elif tecla == "\b":
            escrito = escrito[:-1]
        elif tecla == "\x03":
            raise KeyboardInterrupt
        elif tecla.isdigit():
            escrito += tecla


def _pedir_opcion(pregunta, opciones):
    while True:
        opcion = input(pregunta).strip()
        if opcion in opciones:
            return opcion
        print("Esa opción no existe. Escribe uno de estos números: {}".format(", ".join(opciones)))


def _asignaturas(ruta):
    """Asignaturas (nombre -> horas del curso) del curso actual (ruta None) o de un curso anterior."""
    with conectar(ruta) as con:
        return dict(con.execute("SELECT nombre, horas FROM asignaturas ORDER BY rowid").fetchall())


def _horas_faltadas(ruta, asignatura=None):
    """Total de horas faltadas en una asignatura, o en total si asignatura es None."""
    with conectar(ruta) as con:
        if asignatura is None:
            fila = con.execute("SELECT COALESCE(SUM(horas), 0) FROM faltas").fetchone()
        else:
            fila = con.execute(
                "SELECT COALESCE(SUM(horas), 0) FROM faltas WHERE asignatura = ?",
                (asignatura,),
            ).fetchone()
    return fila[0]


def _leer_porcentaje(ruta):
    with conectar(ruta) as con:
        fila = con.execute("SELECT valor FROM config WHERE clave = 'porcentaje_maximo'").fetchone()
    return int(fila[0]) if fila else None


def _aviso_limite(ruta, nombre, faltas, total):
    limite = _leer_porcentaje(ruta)
    if limite is not None and faltas * 100 > limite * total:
        print("¡ALERTA! {}: {:.1f}% de faltas; has superado el límite del {}%.".format(nombre, faltas / total * 100, limite))


def _elegir_curso():
    """Deja elegir uno de los cursos guardados al terminar el año escolar (el mas reciente primero).
    Devuelve (nombre, ruta) o None."""
    cursos = sorted(CURSOS_PATH.glob("*.db"), reverse=True) if CURSOS_PATH.exists() else []
    if not cursos:
        print("Todavía no hay cursos anteriores. Se guardan al terminar el año escolar (opción 5 del menú).")
        input("Pulsa Enter para continuar")
        return None
    filas = [("{}.".format(i), ruta.stem) for i, ruta in enumerate(cursos, start=1)]
    fila = _elegir(["N.", "Curso"], filas, "¿Qué curso quieres consultar? Escribe su número y pulsa Enter: ")
    if fila is None:
        return None
    return fila[1], cursos[int(fila[0].rstrip(".")) - 1]


def consultar():
    os.system("cls")
    opcion = _pedir_opcion("1. Ver el total de horas faltadas\n2. Ver una asignatura\n3. Ver un curso anterior\n"
                           "0. Volver al menú\nElige una opción: ", ("1", "2", "3", "0"))
    if opcion == "0":
        return

    ruta = None  # None = curso actual
    if opcion == "3":
        elegido = _elegir_curso()
        if elegido is None:
            return
        nombre_curso, ruta = elegido
        os.system("cls")
        print("Curso {} (solo consulta, no se puede modificar)".format(nombre_curso))
        opcion = _pedir_opcion("1. Ver el total de horas faltadas\n2. Ver una asignatura\n0. Volver al menú\n"
                               "Elige una opción: ", ("1", "2", "0"))
        if opcion == "0":
            return

    todas = _asignaturas(ruta)
    if opcion == "1":
        print("Faltas totales: {}/{} horas".format(_horas_faltadas(ruta), sum(todas.values())))
        for nombre, total in todas.items():
            _aviso_limite(ruta, nombre, _horas_faltadas(ruta, nombre), total)
    else:
        filas = [("{}.".format(i), nombre) for i, nombre in enumerate(todas, start=1)]
        fila = _elegir(["N.", "Asignatura"], filas,
                       "¿Qué asignatura quieres consultar? Escribe su número y pulsa Enter: ")
        if fila is None:
            return
        nombre = fila[1]
        faltas = _horas_faltadas(ruta, nombre)
        total = todas[nombre]
        print("{}: {}/{} horas faltadas".format(nombre, faltas, total))
        limite = _leer_porcentaje(ruta)
        if ruta is None and limite is not None and faltas * 100 <= limite * total:
            # horas enteras que aun se pueden faltar sin pasar del limite (solo tiene sentido en el curso actual)
            print("Puedes faltar {} h más sin pasar del {}%".format(total * limite // 100 - faltas, limite))
        _aviso_limite(ruta, nombre, faltas, total)

    input("Pulsa Enter para continuar")
