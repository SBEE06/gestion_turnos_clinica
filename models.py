"""Modelos de datos para el sistema de gestion de turnos de la clinica.

Guia Practica #01 - Estructura de Datos (UEA)
No utiliza diccionarios (dict) ni conjuntos (set).
"""

from dataclasses import dataclass

# Constantes de configuracion para estructuras de tamano fijo
CAPACIDAD_MAXIMA: int = 20  # int: tamano fijo del vector (5 dias x 4 franjas)
TOTAL_DIAS: int = 5         # int: filas de la matriz 2D
TOTAL_FRANJAS: int = 4      # int: columnas de la matriz 2D

# Catalogos inmutables mediante tuplas (sin dict ni set)
DIAS_SEMANA = ("Lunes", "Martes", "Miercoles", "Jueves", "Viernes")
FRANJAS_HORARIAS = ("08:00-09:00", "10:00-11:00", "14:00-15:00", "16:00-17:00")
JORNADAS_FRANJA = ("M", "M", "T", "T")  # str de 1 caracter por franja

# Codigos de estado de 1 caracter para la matriz de disponibilidad
ESTADO_LIBRE: str = "L"    # char: turno libre
ESTADO_OCUPADO: str = "O"  # char: turno ocupado


class Paciente:
    """Representa a un paciente con atributos privados y propiedades de acceso."""

    def __init__(
        self,
        cedula: str,
        nombres: str,
        edad: int,
        atencion_prioritaria: bool,
    ) -> None:
        # Validacion: cedula ecuatoriana de exactamente 10 digitos (tipo str)
        if not isinstance(cedula, str) or len(cedula) != 10 or not cedula.isdigit():
            raise ValueError("La cedula debe contener exactamente 10 digitos numericos.")

        # Validacion: nombres no vacios (tipo str)
        nombres_limpios = nombres.strip() if isinstance(nombres, str) else ""
        if not nombres_limpios:
            raise ValueError("Los nombres del paciente no pueden estar vacios.")

        # Validacion: edad valida entre 0 y 120 anos (tipo int)
        if isinstance(edad, bool) or not isinstance(edad, int) or edad < 0 or edad > 120:
            raise ValueError("La edad debe ser un numero entero entre 0 y 120.")

        # Validacion: indicador logico de atencion prioritaria (tipo bool)
        if not isinstance(atencion_prioritaria, bool):
            raise ValueError("El indicador de atencion prioritaria debe ser booleano.")

        # Atributos privados (encapsulamiento)
        self.__cedula: str = cedula
        self.__nombres: str = nombres_limpios
        self.__edad: int = edad
        self.__atencion_prioritaria: bool = atencion_prioritaria

    @property
    def cedula(self) -> str:
        """Retorna la cedula como texto para conservar ceros a la izquierda."""
        return self.__cedula

    @property
    def nombres(self) -> str:
        """Retorna los nombres completos del paciente."""
        return self.__nombres

    @property
    def edad(self) -> int:
        """Retorna la edad del paciente (int)."""
        return self.__edad

    @property
    def atencion_prioritaria(self) -> bool:
        """Retorna si el paciente requiere atencion prioritaria (bool)."""
        return self.__atencion_prioritaria

    def __str__(self) -> str:
        etiqueta_prioridad = "Si" if self.__atencion_prioritaria else "No"
        return (
            f"Cedula: {self.__cedula} | Nombre: {self.__nombres} | "
            f"Edad: {self.__edad} | Prioritaria: {etiqueta_prioridad}"
        )


# Estructura / Registro inmutable mediante dataclass(frozen=True)
@dataclass(frozen=True)
class RegistroTurno:
    """Registro inmutable de un turno medico asignado a un paciente."""

    numero_turno: int      # int: identificador secuencial
    paciente: Paciente     # Objeto de la clase Paciente
    especialidad: str      # str: texto de la especialidad medica
    indice_dia: int        # int: indice de fila en matriz 2D (0 a 4)
    indice_franja: int     # int: indice de columna en matriz 2D (0 a 3)
    codigo_jornada: str    # str de 1 caracter: 'M' (manana) o 'T' (tarde)
    valor_consulta: float  # float: costo real de la consulta mayor a 0

    def __post_init__(self) -> None:
        # Validacion: numero de turno positivo
        if isinstance(self.numero_turno, bool) or self.numero_turno <= 0:
            raise ValueError("El numero de turno debe ser mayor que 0.")

        # Validacion: especialidad no vacia
        if not isinstance(self.especialidad, str) or not self.especialidad.strip():
            raise ValueError("La especialidad no puede estar vacia.")

        # Validacion: indices de dia y franja dentro de rango de la matriz 5x4
        if not (0 <= self.indice_dia < TOTAL_DIAS):
            raise ValueError("El indice del dia esta fuera de rango (0 a 4).")
        if not (0 <= self.indice_franja < TOTAL_FRANJAS):
            raise ValueError("El indice de la franja horaria esta fuera de rango (0 a 3).")

        # Validacion: codigo de jornada de exactamente 1 caracter ('M' o 'T')
        if (
            not isinstance(self.codigo_jornada, str)
            or len(self.codigo_jornada) != 1
            or self.codigo_jornada not in ("M", "T")
        ):
            raise ValueError("El codigo de jornada debe ser un caracter: 'M' o 'T'.")

        # Validacion: valor de consulta mayor a 0
        if isinstance(self.valor_consulta, bool) or self.valor_consulta <= 0.0:
            raise ValueError("El valor de la consulta debe ser mayor a 0.")

    @property
    def nombre_dia(self) -> str:
        """Retorna el nombre del dia correspondiente al indice."""
        return DIAS_SEMANA[self.indice_dia]

    @property
    def horario(self) -> str:
        """Retorna la franja horaria correspondiente al indice."""
        return FRANJAS_HORARIAS[self.indice_franja]
