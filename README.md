# Calculadora de Faltas

Un programa para llevar la cuenta de tus faltas de asistencia en un ciclo formativo y saber, en cada asignatura, cuántas horas te quedan antes de pasarte del límite.

En muchos centros solo puedes faltar un porcentaje de las horas de cada asignatura (por ejemplo, el 20 %). Si te pasas, la suspendes. Como cada asignatura tiene sus propias horas, 7 horas de falta pueden no ser nada en una asignatura de 132 horas y suspenderte una de 33. El programa lo calcula por ti.

![La app: horas faltadas en cada asignatura](docs/app.jpg)

## Qué puedes hacer

- Apuntar una falta: asignatura, día, horas y si está justificada.
- Ver cuántas horas has faltado en total o en una asignatura, y cuántas te quedan.
- Corregir o borrar una falta.
- Crear, renombrar y borrar asignaturas, o cambiar sus horas.
- Recibir un aviso al abrir el programa si alguna asignatura se acerca al límite.
- Terminar el año escolar: el curso se guarda y el programa empieza de cero. Los cursos anteriores se pueden consultar, pero no modificar.

La primera vez que lo abras te pedirá el porcentaje máximo de faltas de tu centro y tus asignaturas con sus horas de todo el curso.

## Cómo usarlo

Necesitas **Windows** y **Python 3.9 o superior**. No hay que instalar nada más.

```
git clone https://github.com/unaisaluddomingo-wq/Calculadora-de-Faltas.git
cd Calculadora-de-Faltas
```

Hay dos versiones que comparten los mismos datos, así que puedes usar la que prefieras:

| Versión | Cómo se abre | Cómo es |
|---|---|---|
| Ventana | `python app.py` | Se abre en una ventana propia (con Microsoft Edge, o con tu navegador si no lo tienes). Para salir, cierra la ventana. |
| Terminal | `python main.py` | Menús con números y tablas. Ábrela desde una terminal de verdad (CMD, PowerShell o Windows Terminal): en la consola de algunos editores las flechas no funcionan. |

En la terminal, las listas se ven de 5 en 5: cambia de página con las flechas, escribe el número que quieras y pulsa Enter. `0` o Esc vuelven atrás sin elegir nada. Las fechas se escriben como DD/MM/AAAA, y si la falta es de hoy basta con pulsar Enter.

## Dónde se guardan los datos

- `database.db`: el curso actual.
- `cursos/`: los cursos terminados, uno por archivo (por ejemplo `cursos/2025-2026.db`).

Los dos están en el `.gitignore`, así que tus faltas no se suben nunca a GitHub. Si quieres empezar de cero sin guardar nada, cierra el programa y borra `database.db`.

## Cómo está hecho

Python con la librería estándar (`sqlite3`, `http.server`, `msvcrt`) y nada más.

- `main.py`, `sistema/` y `acciones/`: la versión de terminal. Cada acción del menú tiene su propio archivo en `acciones/`.
- `app.py` e `interfaz/`: la versión de ventana. Un servidor local que solo acepta conexiones del propio ordenador y una página web (`interfaz/web/index.html`).
- `acciones/db_check.py`: crea la base de datos y abre la conexión.
