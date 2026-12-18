"""Interfaz de consola para el sistema de gestion de turnos de la clinica.

Guia Practica #01 - Estructura de Datos (UEA)
Ejecucion: python main.py
"""

import os
import sys

from gestor_clinica import GestorClinica
from models import (
    DIAS_SEMANA,
    ESTADO_OCUPADO,
    FRANJAS_HORARIAS,
    JORNADAS_FRANJA,
    TOTAL_DIAS,
    TOTAL_FRANJAS,
    Paciente,
)


def _habilitar_colores_ansi() -> bool:
    """Determina si la terminal soporta colores ANSI con fallback limpio."""
    if os.environ.get("NO_COLOR"):
        return False
    if os.name == "nt":
        # Activa secuencias ANSI en consola de Windows sin librerias externas
        os.system("")
    return sys.stdout.isatty()


USAR_COLOR: bool = _habilitar_colores_ansi()

# Codigos ANSI moderados (vacio si la consola no los soporta)
C_RESET: str = "\033[0m" if USAR_COLOR else ""
C_TITULO: str = "\033[1;36m" if USAR_COLOR else ""
C_OK: str = "\033[1;32m" if USAR_COLOR else ""
C_ERROR: str = "\033[1;31m" if USAR_COLOR else ""
C_AVISO: str = "\033[1;33m" if USAR_COLOR else ""
C_INFO: str = "\033[0;34m" if USAR_COLOR else ""

ANCHO_LINEA: int = 92
SEPARADOR: str = "=" * ANCHO_LINEA
SUBSEPARADOR: str = "-" * ANCHO_LINEA


def imprimir_titulo(texto: str) -> None:
    """Imprime un encabezado con separadores y color moderado."""
    print(f"\n{C_TITULO}{SEPARADOR}")
    print(f"  {texto}")
    print(f"{SEPARADOR}{C_RESET}")


def leer_entero_rango(mensaje: str, minimo: int, maximo: int) -> int:
    """Lee un entero dentro de un rango usando try-except y conversion explicita."""
    while True:
        entrada = input(mensaje).strip()
        try:
            # Conversion explicita de texto (str) a entero (int)
            valor = int(entrada)
        except ValueError:
            print(f"{C_ERROR}Error: ingrese un numero entero valido.{C_RESET}")
            continue

        if valor < minimo or valor > maximo:
            print(
                f"{C_ERROR}Error: el valor debe estar entre {minimo} y {maximo}.{C_RESET}"
            )
            continue
        return valor


def leer_float_positivo(mensaje: str) -> float:
    """Lee un numero real positivo usando try-except y conversion explicita."""
    while True:
        entrada = input(mensaje).strip().replace(",", ".")
        try:
            # Conversion explicita de texto (str) a numero real (float)
            valor = float(entrada)
        except ValueError:
            print(f"{C_ERROR}Error: ingrese un valor numerico valido.{C_RESET}")
            continue

        if valor <= 0.0:
            print(f"{C_ERROR}Error: el valor de la consulta debe ser mayor a 0.{C_RESET}")
            continue
        return valor


def leer_cedula() -> str:
    """Valida una cedula ecuatoriana de exactamente 10 digitos como str."""
    while True:
        cedula = input("Cedula (10 digitos numericos): ").strip()
        if len(cedula) == 10 and cedula.isdigit():
            return cedula
        print(
            f"{C_ERROR}Error: la cedula debe tener exactamente 10 digitos numericos "
            f"(se conservan ceros a la izquierda).{C_RESET}"
        )


def leer_texto_no_vacio(mensaje: str) -> str:
    """Solicita una cadena de texto no vacia."""
    while True:
        texto = input(mensaje).strip()
        if texto:
            return texto
        print(f"{C_ERROR}Error: este campo no puede quedar vacio.{C_RESET}")


def leer_booleano(mensaje: str) -> bool:
    """Convierte explicitamente una respuesta de texto ('S'/'N') a bool."""
    while True:
        respuesta = input(mensaje).strip().upper()
        if respuesta == "S":
            # Conversion explicita de texto ('S'/'N') a booleano (bool)
            return True
        if respuesta == "N":
            return False
        print(f"{C_ERROR}Error: responda unicamente con 'S' (Si) o 'N' (No).{C_RESET}")


def leer_codigo_jornada() -> str:
    """Valida el codigo de jornada como str de exactamente 1 caracter ('M' o 'T')."""
    while True:
        codigo = input("Codigo de jornada (M = Manana, T = Tarde): ").strip().upper()
        if len(codigo) == 1 and codigo in ("M", "T"):
            return codigo
        print(
            f"{C_ERROR}Error: ingrese exactamente un caracter valido ('M' o 'T').{C_RESET}"
        )


def mostrar_tabla_turnos(turnos: list) -> None:
    """Muestra una lista de registros de turno en formato tabular ordenado."""
    if not turnos:
        print(f"{C_AVISO}No hay turnos para mostrar.{C_RESET}")
        return

    print(SUBSEPARADOR)
    print(
        f"{'Nro':<5}{'Cedula':<13}{'Paciente':<22}{'Edad':<6}"
        f"{'Especialidad':<16}{'Dia':<11}{'Horario':<13}{'Jor':<4}{'Valor':>8}  {'Prio':<4}"
    )
    print(SUBSEPARADOR)

    for turno in turnos:
        nombre_corto = turno.paciente.nombres[:20]
        esp_corta = turno.especialidad[:14]
        prioridad = "Si" if turno.paciente.atencion_prioritaria else "No"
        print(
            f"{turno.numero_turno:<5}{turno.paciente.cedula:<13}{nombre_corto:<22}"
            f"{turno.paciente.edad:<6}{esp_corta:<16}{turno.nombre_dia:<11}"
            f"{turno.horario:<13}{turno.codigo_jornada:<4}"
            f"${turno.valor_consulta:>7.2f}  {prioridad:<4}"
        )
    print(SUBSEPARADOR)


def mostrar_opciones_dias() -> None:
    """Imprime la lista numerada de dias disponibles."""
    print(f"{C_INFO}Dias disponibles:{C_RESET}")
    for indice in range(TOTAL_DIAS):
        print(f"  {indice + 1}. {DIAS_SEMANA[indice]}")


def mostrar_opciones_franjas(gestor: GestorClinica, indice_dia: int) -> None:
    """Imprime las 4 franjas horarias de un dia indicando jornada y estado."""
    print(f"{C_INFO}Franjas horarias para {DIAS_SEMANA[indice_dia]}:{C_RESET}")
    for indice in range(TOTAL_FRANJAS):
        libre = gestor.esta_horario_disponible(indice_dia, indice)
        etiqueta = (
            f"{C_OK}[LIBRE]{C_RESET}" if libre else f"{C_ERROR}[OCUPADO]{C_RESET}"
        )
        print(
            f"  {indice + 1}. {FRANJAS_HORARIAS[indice]} "
            f"(Jornada {JORNADAS_FRANJA[indice]}) - {etiqueta}"
        )


def registrar_turno_ui(gestor: GestorClinica) -> None:
    """Flujo interactivo para validar y registrar un nuevo turno."""
    imprimir_titulo("1. REGISTRAR NUEVO TURNO")

    if gestor.esta_lleno:
        print(
            f"{C_ERROR}No es posible registrar mas turnos: capacidad maxima "
            f"({gestor.capacidad_maxima}) alcanzada.{C_RESET}"
        )
        return

    try:
        cedula = leer_cedula()
        nombres = leer_texto_no_vacio("Nombres completos del paciente: ")
        edad = leer_entero_rango("Edad del paciente (0 a 120): ", 0, 120)
        atencion_prioritaria = leer_booleano(
            "Requiere atencion prioritaria? (S/N): "
        )
        paciente = Paciente(
            cedula=cedula,
            nombres=nombres,
            edad=edad,
            atencion_prioritaria=atencion_prioritaria,
        )

        especialidad = leer_texto_no_vacio("Especialidad medica: ")
        valor_consulta = leer_float_positivo("Valor de la consulta ($): ")

        print()
        mostrar_opciones_dias()
        indice_dia = leer_entero_rango("Seleccione el dia (1 a 5): ", 1, TOTAL_DIAS) - 1

        print()
        mostrar_opciones_franjas(gestor, indice_dia)
        indice_franja = (
            leer_entero_rango("Seleccione la franja horaria (1 a 4): ", 1, TOTAL_FRANJAS)
            - 1
        )

        if not gestor.esta_horario_disponible(indice_dia, indice_franja):
            print(
                f"{C_ERROR}Turno rechazado: el horario seleccionado ya se encuentra "
                f"ocupado.{C_RESET}"
            )
            return

        codigo_jornada = leer_codigo_jornada()
        turno = gestor.registrar_turno(
            paciente=paciente,
            especialidad=especialidad,
            indice_dia=indice_dia,
            indice_franja=indice_franja,
            codigo_jornada=codigo_jornada,
            valor_consulta=valor_consulta,
        )
        print(
            f"\n{C_OK}Turno #{turno.numero_turno} registrado exitosamente para "
            f"{turno.paciente.nombres} el {turno.nombre_dia} ({turno.horario}).{C_RESET}"
        )
    except (ValueError, OverflowError) as error:
        print(f"{C_ERROR}No se pudo registrar el turno: {error}{C_RESET}")


def visualizar_turnos_ui(gestor: GestorClinica) -> None:
    """Muestra todos los turnos registrados en el vector fijo."""
    imprimir_titulo(
        f"2. TURNOS REGISTRADOS ({gestor.cantidad_turnos}/{gestor.capacidad_maxima})"
    )
    mostrar_tabla_turnos(gestor.obtener_turnos())


def consultar_turnos_ui(gestor: GestorClinica) -> None:
    """Submenu para consultar turnos por cedula, especialidad o dia."""
    imprimir_titulo("3. CONSULTAR TURNOS POR CRITERIO")
    if gestor.cantidad_turnos == 0:
        print(f"{C_AVISO}Aun no existen turnos registrados para consultar.{C_RESET}")
        return

    print("  1. Consultar por cedula")
    print("  2. Consultar por especialidad")
    print("  3. Consultar por dia")
    print("  4. Volver al menu principal")

    opcion = leer_entero_rango("Seleccione un criterio (1 a 4): ", 1, 4)

    if opcion == 1:
        cedula = leer_cedula()
        resultados = gestor.consultar_por_cedula(cedula)
        print(f"\n{C_INFO}Resultados para cedula '{cedula}':{C_RESET}")
        mostrar_tabla_turnos(resultados)
    elif opcion == 2:
        especialidad = leer_texto_no_vacio("Ingrese la especialidad a buscar: ")
        resultados = gestor.consultar_por_especialidad(especialidad)
        print(f"\n{C_INFO}Resultados para especialidad '{especialidad}':{C_RESET}")
        mostrar_tabla_turnos(resultados)
    elif opcion == 3:
        mostrar_opciones_dias()
        indice_dia = leer_entero_rango("Seleccione el dia (1 a 5): ", 1, TOTAL_DIAS) - 1
        resultados = gestor.consultar_por_dia(indice_dia)
        print(f"\n{C_INFO}Resultados para el dia {DIAS_SEMANA[indice_dia]}:{C_RESET}")
        mostrar_tabla_turnos(resultados)


def mostrar_reporte_ui(gestor: GestorClinica) -> None:
    """Imprime la matriz 2D de disponibilidad y las estadisticas del sistema."""
    imprimir_titulo("4. REPORTE DE RESUMEN Y MATRIZ DE DISPONIBILIDAD")

    matriz = gestor.obtener_matriz_disponibilidad()
    print(f"{C_INFO}Matriz 2D (5 dias x 4 franjas) -> [L] Libre | [O] Ocupado{C_RESET}\n")

    encabezado = f"{'Dia':<12}"
    for franja in FRANJAS_HORARIAS:
        encabezado += f"{franja:^15}"
    print(encabezado)
    print(SUBSEPARADOR)

    for fila in range(TOTAL_DIAS):
        linea = f"{DIAS_SEMANA[fila]:<12}"
        for columna in range(TOTAL_FRANJAS):
            celda = matriz[fila][columna]
            if celda == ESTADO_OCUPADO:
                texto_celda = f"{C_ERROR}[O]{C_RESET}"
                # Ajuste manual de relleno para que los codigos ANSI no rompan columnas
                relleno = " " * 6
                linea += f"{relleno}{texto_celda}{relleno}"
            else:
                texto_celda = f"{C_OK}[L]{C_RESET}"
                relleno = " " * 6
                linea += f"{relleno}{texto_celda}{relleno}"
        print(linea)

    print(SUBSEPARADOR)

    ocupados, libres, total_recaudado, promedio_consulta, prioritarios = (
        gestor.generar_estadisticas()
    )
    print(f"  Turnos ocupados:\t\t{ocupados}")
    print(f"  Turnos libres:\t\t{libres}")
    print(f"  Total recaudado:\t\t${total_recaudado:.2f}")
    print(f"  Promedio valor consulta:\t${promedio_consulta:.2f}")
    print(f"  Pacientes prioritarios:\t{prioritarios}")
    print(SUBSEPARADOR)


def mostrar_menu_principal(gestor: GestorClinica) -> None:
    """Presenta las opciones obligatorias del menu principal."""
    imprimir_titulo("SISTEMA DE GESTION DE TURNOS DE CLINICA (UEA - GUIA #01)")
    print(
        f"  Estado de capacidad: {gestor.cantidad_turnos}/{gestor.capacidad_maxima} "
        f"turnos registrados"
    )
    print(SUBSEPARADOR)
    print("  1. Registrar turno")
    print("  2. Visualizar todos los turnos registrados")
    print("  3. Consultar turnos por criterio (cedula / especialidad / dia)")
    print("  4. Mostrar reporte de resumen")
    print("  5. Salir")
    print(SUBSEPARADOR)


def main() -> None:
    """Punto de entrada principal de la aplicacion de consola."""
    gestor = GestorClinica()

    while True:
        mostrar_menu_principal(gestor)
        try:
            opcion = leer_entero_rango("Seleccione una opcion (1 a 5): ", 1, 5)
        except (KeyboardInterrupt, EOFError):
            print(f"\n{C_AVISO}Ejecucion interrumpida por el usuario. Saliendo...{C_RESET}")
            break

        if opcion == 1:
            registrar_turno_ui(gestor)
        elif opcion == 2:
            visualizar_turnos_ui(gestor)
        elif opcion == 3:
            consultar_turnos_ui(gestor)
        elif opcion == 4:
            mostrar_reporte_ui(gestor)
        elif opcion == 5:
            print(f"\n{C_OK}Gracias por usar el sistema. Hasta luego.{C_RESET}")
            break


if __name__ == "__main__":
    main()
