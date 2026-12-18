"""Logica de negocio y administracion de estructuras de datos de la clinica.

Implementa:
- Vector de tamano fijo ([None] * CAPACIDAD_MAXIMA) con contador manual.
- Matriz bidimensional fija (5 dias x 4 franjas) de codigos de 1 caracter.
No utiliza diccionarios (dict) ni conjuntos (set).
"""

from models import (
    CAPACIDAD_MAXIMA,
    ESTADO_LIBRE,
    ESTADO_OCUPADO,
    JORNADAS_FRANJA,
    TOTAL_DIAS,
    TOTAL_FRANJAS,
    Paciente,
    RegistroTurno,
)


class GestorClinica:
    """Encapsula el vector de turnos, el contador y la matriz de disponibilidad."""

    def __init__(self) -> None:
        # Vector de tamano fijo preasignado para almacenar objetos RegistroTurno
        self.__turnos: list = [None] * CAPACIDAD_MAXIMA
        # Contador manual de elementos ocupados en el vector (tipo int)
        self.__cantidad_turnos: int = 0
        # Matriz bidimensional fija (5 dias x 4 franjas) con codigos 'L' o 'O'
        self.__disponibilidad: list = [
            [ESTADO_LIBRE for _ in range(TOTAL_FRANJAS)]
            for _ in range(TOTAL_DIAS)
        ]

    @property
    def cantidad_turnos(self) -> int:
        """Retorna la cantidad actual de turnos registrados."""
        return self.__cantidad_turnos

    @property
    def capacidad_maxima(self) -> int:
        """Retorna la capacidad maxima del vector fijo."""
        return CAPACIDAD_MAXIMA

    @property
    def esta_lleno(self) -> bool:
        """Indica si el vector fijo alcanzo su capacidad maxima."""
        return self.__cantidad_turnos >= CAPACIDAD_MAXIMA

    def __validar_indices_agenda(self, indice_dia: int, indice_franja: int) -> None:
        """Valida que dia y franja esten dentro de los limites de la matriz 2D."""
        if not (0 <= indice_dia < TOTAL_DIAS):
            raise ValueError(f"Dia fuera de rango. Debe ser entre 0 y {TOTAL_DIAS - 1}.")
        if not (0 <= indice_franja < TOTAL_FRANJAS):
            raise ValueError(
                f"Horario fuera de rango. Debe ser entre 0 y {TOTAL_FRANJAS - 1}."
            )

    def esta_horario_disponible(self, indice_dia: int, indice_franja: int) -> bool:
        """Consulta en la matriz 2D si un horario especifico esta libre ('L')."""
        self.__validar_indices_agenda(indice_dia, indice_franja)
        return self.__disponibilidad[indice_dia][indice_franja] == ESTADO_LIBRE

    def registrar_turno(
        self,
        paciente: Paciente,
        especialidad: str,
        indice_dia: int,
        indice_franja: int,
        codigo_jornada: str,
        valor_consulta: float,
    ) -> RegistroTurno:
        """Registra un turno en el vector fijo y actualiza la matriz 2D."""
        # Validacion de desbordamiento del vector fijo
        if self.esta_lleno:
            raise OverflowError(
                "Capacidad maxima alcanzada: el vector de turnos esta lleno."
            )

        # Validacion de indices dentro de la matriz 5x4
        self.__validar_indices_agenda(indice_dia, indice_franja)

        # Validacion de coherencia entre codigo de jornada ('M'/'T') y franja
        jornada_esperada = JORNADAS_FRANJA[indice_franja]
        if codigo_jornada != jornada_esperada:
            raise ValueError(
                f"La jornada '{codigo_jornada}' no coincide con la franja seleccionada "
                f"(se esperaba '{jornada_esperada}')."
            )

        # Validacion de conflicto: turno ya ocupado en la matriz 2D
        if not self.esta_horario_disponible(indice_dia, indice_franja):
            raise ValueError(
                "Conflicto de agenda: el dia y horario seleccionados ya estan ocupados."
            )

        numero_turno = self.__cantidad_turnos + 1
        registro = RegistroTurno(
            numero_turno=numero_turno,
            paciente=paciente,
            especialidad=especialidad.strip(),
            indice_dia=indice_dia,
            indice_franja=indice_franja,
            codigo_jornada=codigo_jornada,
            valor_consulta=valor_consulta,
        )

        # Insercion en el vector fijo usando el contador manual
        self.__turnos[self.__cantidad_turnos] = registro
        self.__cantidad_turnos += 1

        # Actualizacion de estado en la matriz bidimensional
        self.__disponibilidad[indice_dia][indice_franja] = ESTADO_OCUPADO
        return registro

    def obtener_turnos(self) -> list:
        """Retorna una lista con solo los turnos registrados (0 hasta contador - 1)."""
        resultado = []
        for indice in range(self.__cantidad_turnos):
            resultado.append(self.__turnos[indice])
        return resultado

    def consultar_por_cedula(self, cedula: str) -> list:
        """Busca turnos cuyo paciente coincida exactamente con la cedula."""
        coincidencias = []
        for indice in range(self.__cantidad_turnos):
            turno = self.__turnos[indice]
            if turno.paciente.cedula == cedula:
                coincidencias.append(turno)
        return coincidencias

    def consultar_por_especialidad(self, especialidad: str) -> list:
        """Busca turnos por especialidad (comparacion sin distinguir mayusculas)."""
        criterio = especialidad.strip().lower()
        coincidencias = []
        for indice in range(self.__cantidad_turnos):
            turno = self.__turnos[indice]
            if turno.especialidad.lower() == criterio:
                coincidencias.append(turno)
        return coincidencias

    def consultar_por_dia(self, indice_dia: int) -> list:
        """Busca todos los turnos registrados en un dia especifico (0 a 4)."""
        if not (0 <= indice_dia < TOTAL_DIAS):
            raise ValueError(f"Dia fuera de rango. Debe ser entre 0 y {TOTAL_DIAS - 1}.")
        coincidencias = []
        for indice in range(self.__cantidad_turnos):
            turno = self.__turnos[indice]
            if turno.indice_dia == indice_dia:
                coincidencias.append(turno)
        return coincidencias

    def obtener_matriz_disponibilidad(self) -> list:
        """Retorna una copia segura de la matriz 5x4 para evitar mutacion externa."""
        return [fila[:] for fila in self.__disponibilidad]

    def generar_estadisticas(self) -> tuple:
        """Calcula metricas de resumen y las retorna como tupla (sin dict).

        Retorna: (ocupados, libres, total_recaudado, promedio_consulta, prioritarios)
        """
        ocupados: int = 0
        libres: int = 0
        for fila in range(TOTAL_DIAS):
            for columna in range(TOTAL_FRANJAS):
                if self.__disponibilidad[fila][columna] == ESTADO_OCUPADO:
                    ocupados += 1
                else:
                    libres += 1

        total_recaudado: float = 0.0
        prioritarios: int = 0
        for indice in range(self.__cantidad_turnos):
            turno = self.__turnos[indice]
            total_recaudado += turno.valor_consulta
            if turno.paciente.atencion_prioritaria:
                prioritarios += 1

        # Calculo seguro del promedio evitando division por cero
        promedio_consulta: float = (
            total_recaudado / self.__cantidad_turnos
            if self.__cantidad_turnos > 0
            else 0.0
        )

        return (ocupados, libres, total_recaudado, promedio_consulta, prioritarios)
