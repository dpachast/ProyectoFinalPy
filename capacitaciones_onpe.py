"""
Proyecto: Registro de Capacitaciones ONPE
Curso: Analisis de Algoritmos y Estrategias de Programacion
Descripcion: Sistema de consola para registrar participantes, capacitaciones
             y asignar cupos mediante un algoritmo voraz con prioridad.
Autor: Completar con nombres del equipo
"""

import json
import os
from datetime import datetime

ARCHIVO_DATOS = "datos_onpe.json"

ROLES_VALIDOS = {
    "1": "Miembro de mesa",
    "2": "Personero",
    "3": "Coordinador local",
    "4": "Elector",
    "5": "Fuerzas Armadas",
    "6": "Soporte tecnico electoral"
}

PUNTAJE_ROL = {
    "Miembro de mesa": 50,
    "Coordinador local": 45,
    "Soporte tecnico electoral": 40,
    "Personero": 35,
    "Fuerzas Armadas": 30,
    "Elector": 20
}

MODALIDADES_VALIDAS = ["PRESENCIAL", "VIRTUAL"]
DISPONIBILIDADES_VALIDAS = ["PRESENCIAL", "VIRTUAL", "AMBAS"]


def crear_estructura_base():
    """Crea la estructura principal de almacenamiento."""
    return {
        "participantes": [],
        "capacitaciones": [],
        "asignaciones": []
    }


def cargar_datos():
    """Carga los datos desde un archivo JSON. Si no existe, crea estructura vacia."""
    if not os.path.exists(ARCHIVO_DATOS):
        return crear_estructura_base()

    try:
        with open(ARCHIVO_DATOS, "r", encoding="utf-8") as archivo:
            return json.load(archivo)
    except (json.JSONDecodeError, FileNotFoundError):
        print("No se pudo leer el archivo de datos. Se iniciara con datos vacios.")
        return crear_estructura_base()


def guardar_datos(datos):
    """Guarda los datos actuales en archivo JSON."""
    with open(ARCHIVO_DATOS, "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, indent=4, ensure_ascii=False)


def validar_dni(dni):
    """Valida que el DNI tenga exactamente 8 digitos."""
    return dni.isdigit() and len(dni) == 8


def existe_participante(datos, dni):
    """Verifica si un participante ya existe por DNI."""
    for participante in datos["participantes"]:
        if participante["dni"] == dni:
            return True
    return False


def existe_capacitacion(datos, codigo):
    """Verifica si una capacitacion ya existe por codigo."""
    for capacitacion in datos["capacitaciones"]:
        if capacitacion["codigo"] == codigo:
            return True
    return False


def buscar_participante_por_dni(datos, dni):
    """Busca y devuelve un participante por DNI."""
    for participante in datos["participantes"]:
        if participante["dni"] == dni:
            return participante
    return None


def buscar_capacitacion_por_codigo(datos, codigo):
    """Busca y devuelve una capacitacion por codigo."""
    for capacitacion in datos["capacitaciones"]:
        if capacitacion["codigo"] == codigo:
            return capacitacion
    return None


def leer_opcion(mensaje, opciones_validas):
    """Lee una opcion desde teclado hasta que pertenezca a la lista permitida."""
    while True:
        opcion = input(mensaje).strip().upper()
        if opcion in opciones_validas:
            return opcion
        print("Opcion invalida. Intente nuevamente.")


def leer_fecha(mensaje):
    """Lee una fecha con formato dd/mm/aaaa y la devuelve como cadena valida."""
    while True:
        fecha = input(mensaje).strip()
        try:
            datetime.strptime(fecha, "%d/%m/%Y")
            return fecha
        except ValueError:
            print("Fecha invalida. Use el formato dd/mm/aaaa.")


def registrar_participante(datos):
    """Registra un participante nuevo."""
    print("\n=== REGISTRO DE PARTICIPANTE ===")
    dni = input("DNI: ").strip()

    if not validar_dni(dni):
        print("DNI invalido. Debe tener 8 digitos.")
        return

    if existe_participante(datos, dni):
        print("El participante ya esta registrado.")
        return

    nombres = input("Nombres y apellidos: ").strip().title()
    region = input("Region: ").strip().title()
    provincia = input("Provincia: ").strip().title()
    distrito = input("Distrito: ").strip().title()

    print("\nSeleccione rol electoral:")
    for clave, valor in ROLES_VALIDOS.items():
        print(f"{clave}. {valor}")

    opcion_rol = leer_opcion("Opcion: ", list(ROLES_VALIDOS.keys()))
    rol = ROLES_VALIDOS[opcion_rol]

    disponibilidad = leer_opcion(
        "Disponibilidad (PRESENCIAL/VIRTUAL/AMBAS): ",
        DISPONIBILIDADES_VALIDAS
    )

    experiencia = leer_opcion("Tiene experiencia electoral previa? (SI/NO): ", ["SI", "NO"])
    zona_rural = leer_opcion("Pertenece a zona rural o alejada? (SI/NO): ", ["SI", "NO"])

    participante = {
        "dni": dni,
        "nombres": nombres,
        "region": region,
        "provincia": provincia,
        "distrito": distrito,
        "rol": rol,
        "disponibilidad": disponibilidad,
        "experiencia_previa": experiencia == "SI",
        "zona_rural": zona_rural == "SI",
        "capacitado": False,
        "prioridad": 0
    }

    participante["prioridad"] = calcular_prioridad(participante)
    datos["participantes"].append(participante)
    guardar_datos(datos)
    print("Participante registrado correctamente.")


def registrar_capacitacion(datos):
    """Registra una capacitacion nueva."""
    print("\n=== REGISTRO DE CAPACITACION ===")
    codigo = input("Codigo de capacitacion: ").strip().upper()

    if existe_capacitacion(datos, codigo):
        print("La capacitacion ya existe.")
        return

    nombre = input("Nombre de capacitacion: ").strip().title()
    modalidad = leer_opcion("Modalidad (PRESENCIAL/VIRTUAL): ", MODALIDADES_VALIDAS)
    region = input("Region de atencion: ").strip().title()
    sede = input("Sede o aula virtual: ").strip().title()
    fecha = leer_fecha("Fecha (dd/mm/aaaa): ")

    while True:
        try:
            cupos = int(input("Cantidad de cupos: "))
            if cupos > 0:
                break
            print("Los cupos deben ser mayores que cero.")
        except ValueError:
            print("Ingrese un numero entero valido.")

    capacitacion = {
        "codigo": codigo,
        "nombre": nombre,
        "modalidad": modalidad,
        "region": region,
        "sede": sede,
        "fecha": fecha,
        "cupos": cupos,
        "inscritos": []
    }

    datos["capacitaciones"].append(capacitacion)
    guardar_datos(datos)
    print("Capacitacion registrada correctamente.")


def calcular_prioridad(participante):
    """
    Calcula la prioridad de atencion.
    Mayor puntaje significa mayor urgencia de capacitacion.
    """
    puntaje = PUNTAJE_ROL.get(participante["rol"], 10)

    if not participante["capacitado"]:
        puntaje += 25

    if not participante["experiencia_previa"]:
        puntaje += 15

    if participante["zona_rural"]:
        puntaje += 10

    if participante["disponibilidad"] == "PRESENCIAL":
        puntaje += 5

    return puntaje


def fecha_a_datetime(fecha_texto):
    """Convierte fecha dd/mm/aaaa a objeto datetime para comparar."""
    return datetime.strptime(fecha_texto, "%d/%m/%Y")


def es_compatible(participante, capacitacion):
    """Evalua si un participante puede ser asignado a una capacitacion."""
    if len(capacitacion["inscritos"]) >= capacitacion["cupos"]:
        return False

    if participante["dni"] in capacitacion["inscritos"]:
        return False

    if participante["capacitado"]:
        return False

    if capacitacion["modalidad"] == "VIRTUAL":
        return participante["disponibilidad"] in ["VIRTUAL", "AMBAS"]

    if capacitacion["modalidad"] == "PRESENCIAL":
        misma_region = participante["region"].upper() == capacitacion["region"].upper()
        disponibilidad = participante["disponibilidad"] in ["PRESENCIAL", "AMBAS"]
        return misma_region and disponibilidad

    return False


def merge_sort_por_prioridad(lista):
    """
    Ordena participantes de mayor a menor prioridad usando merge sort.
    Se usa para preparar la lista que procesara el algoritmo voraz.
    """
    if len(lista) <= 1:
        return lista

    mitad = len(lista) // 2
    izquierda = merge_sort_por_prioridad(lista[:mitad])
    derecha = merge_sort_por_prioridad(lista[mitad:])

    return mezclar_por_prioridad(izquierda, derecha)


def mezclar_por_prioridad(izquierda, derecha):
    """Mezcla dos listas ordenadas por prioridad descendente."""
    resultado = []
    i = 0
    j = 0

    while i < len(izquierda) and j < len(derecha):
        if izquierda[i]["prioridad"] >= derecha[j]["prioridad"]:
            resultado.append(izquierda[i])
            i += 1
        else:
            resultado.append(derecha[j])
            j += 1

    while i < len(izquierda):
        resultado.append(izquierda[i])
        i += 1

    while j < len(derecha):
        resultado.append(derecha[j])
        j += 1

    return resultado


def obtener_capacitaciones_ordenadas(capacitaciones):
    """Ordena capacitaciones por fecha ascendente."""
    return sorted(capacitaciones, key=lambda c: fecha_a_datetime(c["fecha"]))


def asignacion_voraz(datos):
    """
    Asigna participantes pendientes a capacitaciones disponibles.
    Estrategia: atender primero al participante con mayor prioridad y ubicarlo
    en la capacitacion compatible mas cercana en fecha.
    """
    print("\n=== ASIGNACION VORAZ DE CAPACITACIONES ===")

    if not datos["participantes"] or not datos["capacitaciones"]:
        print("Debe registrar participantes y capacitaciones antes de asignar.")
        return

    pendientes = []
    for participante in datos["participantes"]:
        participante["prioridad"] = calcular_prioridad(participante)
        if not participante["capacitado"]:
            pendientes.append(participante)

    participantes_ordenados = merge_sort_por_prioridad(pendientes)
    capacitaciones_ordenadas = obtener_capacitaciones_ordenadas(datos["capacitaciones"])

    datos["asignaciones"] = []
    nuevas_asignaciones = 0

    for participante in participantes_ordenados:
        capacitacion_elegida = None

        for capacitacion in capacitaciones_ordenadas:
            if es_compatible(participante, capacitacion):
                capacitacion_elegida = capacitacion
                break

        if capacitacion_elegida is not None:
            capacitacion_elegida["inscritos"].append(participante["dni"])
            participante["capacitado"] = True

            asignacion = {
                "dni": participante["dni"],
                "participante": participante["nombres"],
                "codigo_capacitacion": capacitacion_elegida["codigo"],
                "capacitacion": capacitacion_elegida["nombre"],
                "fecha": capacitacion_elegida["fecha"],
                "modalidad": capacitacion_elegida["modalidad"],
                "prioridad": participante["prioridad"]
            }

            datos["asignaciones"].append(asignacion)
            nuevas_asignaciones += 1

    guardar_datos(datos)
    print(f"Asignacion finalizada. Nuevas asignaciones realizadas: {nuevas_asignaciones}")


def listar_participantes(datos):
    """Lista participantes registrados."""
    print("\n=== LISTA DE PARTICIPANTES ===")

    if not datos["participantes"]:
        print("No hay participantes registrados.")
        return

    participantes = merge_sort_por_prioridad(datos["participantes"])

    for p in participantes:
        estado = "CAPACITADO" if p["capacitado"] else "PENDIENTE"
        print(f"DNI: {p['dni']} | {p['nombres']} | Rol: {p['rol']} | Region: {p['region']} | Prioridad: {p['prioridad']} | Estado: {estado}")


def listar_capacitaciones(datos):
    """Lista capacitaciones registradas."""
    print("\n=== LISTA DE CAPACITACIONES ===")

    if not datos["capacitaciones"]:
        print("No hay capacitaciones registradas.")
        return

    capacitaciones = obtener_capacitaciones_ordenadas(datos["capacitaciones"])

    for c in capacitaciones:
        disponibles = c["cupos"] - len(c["inscritos"])
        print(f"Codigo: {c['codigo']} | {c['nombre']} | {c['modalidad']} | Region: {c['region']} | Fecha: {c['fecha']} | Cupos libres: {disponibles}/{c['cupos']}")


def buscar_participante(datos):
    """Busca participante por DNI y muestra su estado."""
    print("\n=== BUSCAR PARTICIPANTE ===")
    dni = input("Ingrese DNI: ").strip()
    participante = buscar_participante_por_dni(datos, dni)

    if participante is None:
        print("Participante no encontrado.")
        return

    print(f"DNI: {participante['dni']}")
    print(f"Nombres: {participante['nombres']}")
    print(f"Rol: {participante['rol']}")
    print(f"Region: {participante['region']}")
    print(f"Prioridad: {participante['prioridad']}")
    print(f"Estado: {'CAPACITADO' if participante['capacitado'] else 'PENDIENTE'}")

    for asignacion in datos["asignaciones"]:
        if asignacion["dni"] == dni:
            print(f"Capacitacion asignada: {asignacion['capacitacion']} - {asignacion['fecha']} - {asignacion['modalidad']}")


def generar_reporte(datos):
    """Genera un reporte resumen de registros, cupos y asignaciones."""
    print("\n=== REPORTE GENERAL ===")

    total_participantes = len(datos["participantes"])
    total_capacitaciones = len(datos["capacitaciones"])
    total_asignados = len(datos["asignaciones"])
    total_pendientes = 0

    for participante in datos["participantes"]:
        if not participante["capacitado"]:
            total_pendientes += 1

    cupos_totales = 0
    cupos_ocupados = 0

    for capacitacion in datos["capacitaciones"]:
        cupos_totales += capacitacion["cupos"]
        cupos_ocupados += len(capacitacion["inscritos"])

    print(f"Participantes registrados: {total_participantes}")
    print(f"Capacitaciones registradas: {total_capacitaciones}")
    print(f"Asignaciones realizadas: {total_asignados}")
    print(f"Participantes pendientes: {total_pendientes}")
    print(f"Cupos totales: {cupos_totales}")
    print(f"Cupos ocupados: {cupos_ocupados}")
    print(f"Cupos disponibles: {cupos_totales - cupos_ocupados}")


def cargar_datos_demo(datos):
    """Carga datos de prueba para evaluar el funcionamiento del sistema."""
    if datos["participantes"] or datos["capacitaciones"]:
        print("Ya existen datos registrados. No se cargaran datos demo para evitar duplicados.")
        return

    datos["capacitaciones"] = [
        {
            "codigo": "CAP001",
            "nombre": "Capacitacion Para Miembros De Mesa",
            "modalidad": "PRESENCIAL",
            "region": "Cajamarca",
            "sede": "Oficina Descentralizada Cajamarca",
            "fecha": "10/06/2026",
            "cupos": 2,
            "inscritos": []
        },
        {
            "codigo": "CAP002",
            "nombre": "Capacitacion Virtual Para Personeros",
            "modalidad": "VIRTUAL",
            "region": "Nacional",
            "sede": "Aula Virtual ONPE",
            "fecha": "08/06/2026",
            "cupos": 3,
            "inscritos": []
        },
        {
            "codigo": "CAP003",
            "nombre": "Capacitacion Para Coordinadores Locales",
            "modalidad": "PRESENCIAL",
            "region": "Cajamarca",
            "sede": "Centro Civico Cajamarca",
            "fecha": "12/06/2026",
            "cupos": 2,
            "inscritos": []
        }
    ]

    participantes_demo = [
        ["70124589", "Ana Torres Rojas", "Cajamarca", "Cajamarca", "Cajamarca", "Miembro de mesa", "PRESENCIAL", False, True],
        ["71894562", "Carlos Medina Salas", "Cajamarca", "Jaen", "Jaen", "Coordinador local", "AMBAS", True, False],
        ["73698541", "Lucia Vargas Paredes", "Lima", "Lima", "Comas", "Personero", "VIRTUAL", False, False],
        ["74253698", "Miguel Quispe Huaman", "Cajamarca", "Chota", "Chota", "Elector", "AMBAS", False, True],
        ["75963214", "Rosa Chavez Leon", "Cajamarca", "Cajamarca", "Banos Del Inca", "Soporte tecnico electoral", "PRESENCIAL", False, False]
    ]

    for item in participantes_demo:
        participante = {
            "dni": item[0],
            "nombres": item[1],
            "region": item[2],
            "provincia": item[3],
            "distrito": item[4],
            "rol": item[5],
            "disponibilidad": item[6],
            "experiencia_previa": item[7],
            "zona_rural": item[8],
            "capacitado": False,
            "prioridad": 0
        }
        participante["prioridad"] = calcular_prioridad(participante)
        datos["participantes"].append(participante)

    guardar_datos(datos)
    print("Datos demo cargados correctamente.")


def limpiar_datos(datos):
    confirmacion = leer_opcion("Seguro que desea borrar todos los datos? (SI/NO): ", ["SI", "NO"])
    if confirmacion == "SI":
        datos.update(crear_estructura_base())
        guardar_datos(datos)
        print("Datos eliminados correctamente.")
    else:
        print("Operacion cancelada.")


def mostrar_menu():
    print("\n========================================")
    print(" SISTEMA DE REGISTRO DE CAPACITACIONES ONPE")
    print("========================================")
    print("1. Registrar participante")
    print("2. Registrar capacitacion")
    print("3. Listar participantes")
    print("4. Listar capacitaciones")
    print("5. Buscar participante por DNI")
    print("6. Ejecutar asignacion voraz")
    print("7. Generar reporte general")
    print("8. Cargar datos demo")
    print("9. Limpiar datos")
    print("0. Salir")


def main():
    datos = cargar_datos()

    while True:
        mostrar_menu()
        opcion = input("Seleccione una opcion: ").strip()

        if opcion == "1":
            registrar_participante(datos)
        elif opcion == "2":
            registrar_capacitacion(datos)
        elif opcion == "3":
            listar_participantes(datos)
        elif opcion == "4":
            listar_capacitaciones(datos)
        elif opcion == "5":
            buscar_participante(datos)
        elif opcion == "6":
            asignacion_voraz(datos)
        elif opcion == "7":
            generar_reporte(datos)
        elif opcion == "8":
            cargar_datos_demo(datos)
        elif opcion == "9":
            limpiar_datos(datos)
        elif opcion == "0":
            print("Sistema finalizado.")
            break
        else:
            print("Opcion invalida. Intente nuevamente.")


if __name__ == "__main__":
    main()
