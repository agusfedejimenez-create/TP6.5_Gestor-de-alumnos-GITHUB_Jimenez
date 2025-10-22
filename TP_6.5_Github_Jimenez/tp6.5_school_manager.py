#1) Hacer un programa que gestiones datos para una escuela. El programa tiene que ser capaz de: a) Llevar un registro de todos los datos de alumnos de la escuela (Nombre, Apellido,fecha de nacimiento, DNI, Nombre de Tutor, registro de todas las notas, cantidad de faltas, cantidad de amonestaciones recibidas. b) Mostrar los datos de cada alumno. c) Modificar los datos de los alumnos. d) Agregar alumnos. e) Expulsar alumnos. f) Dar Persistencia a los Datos del programa mediante la implementación Archivos
"""
tp6.5_school_manager.py
TP6.5 - Gestor de alumnos con persistencia en JSON.
Campos de alumno:
- Nombre
- Apellido
- FechaNacimiento (dd/mm/yyyy)
- DNI (clave única, string)
- Tutor
- Notas (lista de floats)
- Faltas (int)
- Amonestaciones (int)
"""

import json
import os
from datetime import datetime

DATA_FILE = "students.json"


# ---------- Persistencia ----------
def load_data(filename=DATA_FILE):
    """Carga datos desde filename (JSON). Devuelve dict con 'Alumnos' -> lista."""
    if not os.path.exists(filename):
        return {"Alumnos": []}
    with open(filename, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
            if "Alumnos" not in data:
                # Si el archivo tiene una lista directa, lo acomodamos
                if isinstance(data, list):
                    return {"Alumnos": data}
                return {"Alumnos": []}
            return data
        except json.JSONDecodeError:
            return {"Alumnos": []}


def save_data(data, filename=DATA_FILE):
    """Guarda el dict data en filename en formato JSON con indent."""
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# ---------- Utilidades ----------
def find_student_by_dni(data, dni):
    """Devuelve (índice, alumno) o (None, None) si no existe."""
    for i, alumno in enumerate(data.get("Alumnos", [])):
        if str(alumno.get("DNI")) == str(dni):
            return i, alumno
    return None, None


def pretty_print_alumno(alumno):
    notas = alumno.get("Notas", [])
    notas_str = ", ".join(f"{n:.2f}" for n in notas) if notas else "sin notas"
    s = (
        f"Nombre: {alumno.get('Nombre')} {alumno.get('Apellido')}\n"
        f"Fecha Nac: {alumno.get('FechaNacimiento')}\n"
        f"DNI: {alumno.get('DNI')}\n"
        f"Tutor: {alumno.get('Tutor')}\n"
        f"Notas: {notas_str}\n"
        f"Faltas: {alumno.get('Faltas', 0)}\n"
        f"Amonestaciones: {alumno.get('Amonestaciones', 0)}\n"
    )
    return s


# ---------- Operaciones ----------
def add_student(data, alumno):
    """Agrega alumno si no existe DNI. Devuelve True si OK, False si repetido."""
    _, existing = find_student_by_dni(data, alumno.get("DNI"))
    if existing:
        return False
    data["Alumnos"].append(alumno)
    return True


def remove_student(data, dni):
    """Elimina alumno por DNI. Devuelve True si eliminado, False si no encontrado."""
    idx, _ = find_student_by_dni(data, dni)
    if idx is None:
        return False
    data["Alumnos"].pop(idx)
    return True


def update_student_field(data, dni, field, new_value):
    """Actualiza campo field del alumno con DNI. Devuelve True si OK."""
    _, alumno = find_student_by_dni(data, dni)
    if alumno is None:
        return False
    alumno[field] = new_value
    return True


def add_grade(data, dni, grade):
    idx, alumno = find_student_by_dni(data, dni)
    if alumno is None:
        return False
    notas = alumno.get("Notas", [])
    notas.append(float(grade))
    alumno["Notas"] = notas
    return True


# ---------- Interfaz consola ----------
def input_nonempty(prompt):
    while True:
        v = input(prompt).strip()
        if v:
            return v
        print("No puede quedar vacío. Intenta de nuevo.")


def menu():
    print("\n=== TP6.5 - GESTOR DE ALUMNOS ===")
    print("1) Mostrar todos los alumnos")
    print("2) Mostrar alumno por DNI")
    print("3) Agregar alumno")
    print("4) Modificar alumno")
    print("5) Agregar nota a alumno")
    print("6) Expulsar alumno (eliminar)")
    print("7) Guardar datos")
    print("8) Cargar datos desde archivo")
    print("9) Salir")
    return input("Elija una opción (1-9): ").strip()


def create_alumno_interactively():
    print("\n--- Nuevo Alumno ---")
    nombre = input_nonempty("Nombre: ")
    apellido = input_nonempty("Apellido: ")
    fecha = input_nonempty("Fecha nacimiento (dd/mm/yyyy): ")
    try:
        datetime.strptime(fecha, "%d/%m/%Y")
    except ValueError:
        print("Advertencia: formato de fecha no válido. Se guarda como texto.")
    dni = input_nonempty("DNI: ")
    tutor = input_nonempty("Tutor (nombre y apellido): ")
    notas = []
    while True:
        raw = input("Ingrese una nota (o enter para terminar): ").strip()
        if not raw:
            break
        try:
            n = float(raw)
            notas.append(n)
        except ValueError:
            print("Nota inválida, intente de nuevo.")
    try:
        faltas = int(input("Faltas (entero, default 0): ").strip() or "0")
    except ValueError:
        faltas = 0
    try:
        amon = int(input("Amonestaciones (entero, default 0): ").strip() or "0")
    except ValueError:
        amon = 0

    alumno = {
        "Nombre": nombre,
        "Apellido": apellido,
        "FechaNacimiento": fecha,
        "DNI": str(dni),
        "Tutor": tutor,
        "Notas": notas,
        "Faltas": faltas,
        "Amonestaciones": amon,
    }
    return alumno


def modify_alumno_interactively(data):
    dni = input_nonempty("DNI del alumno a modificar: ")
    _, alumno = find_student_by_dni(data, dni)
    if alumno is None:
        print("Alumno no encontrado.")
        return
    print("Alumno encontrado:")
    print(pretty_print_alumno(alumno))
    print("Campos editables: Nombre, Apellido, FechaNacimiento, Tutor, Faltas, Amonestaciones")
    campo = input_nonempty("Ingrese campo a modificar: ")
    if campo not in ("Nombre", "Apellido", "FechaNacimiento", "Tutor", "Faltas", "Amonestaciones"):
        print("Campo no editable o inválido.")
        return
    nuevo = input_nonempty("Nuevo valor: ")
    if campo in ("Faltas", "Amonestaciones"):
        try:
            nuevo = int(nuevo)
        except ValueError:
            print("Valor numérico requerido. Operación cancelada.")
            return
    update_student_field(data, dni, campo, nuevo)
    print("Actualizado correctamente.")


def main_loop():
    data = load_data()
    print(f"Datos cargados. {len(data.get('Alumnos', []))} alumnos en memoria.")
    while True:
        choice = menu()
        if choice == "1":
            alumnos = data.get("Alumnos", [])
            if not alumnos:
                print("No hay alumnos cargados.")
            else:
                for i, a in enumerate(alumnos, 1):
                    print(f"\n--- Alumno #{i} ---")
                    print(pretty_print_alumno(a))
        elif choice == "2":
            dni = input_nonempty("Ingrese DNI: ")
            _, alumno = find_student_by_dni(data, dni)
            if alumno is None:
                print("No encontrado.")
            else:
                print(pretty_print_alumno(alumno))
        elif choice == "3":
            alumno = create_alumno_interactively()
            ok = add_student(data, alumno)
            if ok:
                print("Alumno agregado correctamente.")
            else:
                print("ERROR: Ya existe un alumno con ese DNI.")
        elif choice == "4":
            modify_alumno_interactively(data)
        elif choice == "5":
            dni = input_nonempty("DNI del alumno: ")
            raw = input_nonempty("Ingrese nota (número): ")
            try:
                nota = float(raw)
            except ValueError:
                print("Nota inválida.")
            else:
                if add_grade(data, dni, nota):
                    print("Nota agregada.")
                else:
                    print("Alumno no encontrado.")
        elif choice == "6":
            dni = input_nonempty("DNI del alumno a expulsar: ")
            ok = remove_student(data, dni)
            if ok:
                print("Alumno expulsado (eliminado).")
            else:
                print("Alumno no encontrado.")
        elif choice == "7":
            save_data(data)
            print("Datos guardados en archivo.")
        elif choice == "8":
            data = load_data()
            print("Datos recargados desde archivo.")
        elif choice == "9":
            guardar = input("Desea guardar cambios antes de salir? (s/n): ").strip().lower()
            if guardar == "s":
                save_data(data)
                print("Guardado. Saliendo.")
            else:
                print("Saliendo sin guardar.")
            break
        else:
            print("Opción inválida. Intente de nuevo.")


if __name__ == "_main_":
    main_loop()