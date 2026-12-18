# Sistema de Gestión de Turnos de Pacientes de una Clínica

Aplicación de consola desarrollada en Python (sin librerías externas) para la **Guía Práctica #01 de Estructura de Datos** de la Universidad Estatal Amazónica (UEA).

## Estructura del proyecto

- `models.py`: define las constantes inmutables (tuplas), la clase `Paciente` con encapsulamiento y el registro inmutable `RegistroTurno` (`@dataclass(frozen=True)`).
- `gestor_clinica.py`: define la clase `GestorClinica`, que encapsula el vector de tamaño fijo, el contador manual y la matriz bidimensional de disponibilidad 5×4.
- `main.py`: implementa el menú interactivo de consola, las validaciones de entrada con `try-except`, la visualización tabular, las consultas y el reporte de resumen.
- `README.md`: documentación general e instrucciones de ejecución.

## Estructuras de datos utilizadas

Este proyecto **no utiliza `dict` ni `set`** para almacenar pacientes, turnos o disponibilidad:

1. **Registro (`@dataclass(frozen=True)`)**: `RegistroTurno` representa cada turno médico con número secuencial, paciente, especialidad, índices de día/horario, código de jornada (`'M'` o `'T'`) y valor de consulta.
2. **Vector de tamaño fijo**: lista preasignada `[None] * CAPACIDAD_MAXIMA` (`20` posiciones) con contador manual `__cantidad_turnos` para controlar explícitamente el desbordamiento cuando está lleno.
3. **Matriz bidimensional fija (5 × 4)**: lista de listas que representa 5 días (`Lunes` a `Viernes`) por 4 franjas horarias (`08:00-09:00`, `10:00-11:00`, `14:00-15:00`, `16:00-17:00`), usando códigos de 1 carácter (`'L'` libre y `'O'` ocupado).
4. **POO y encapsulamiento**: `Paciente` utiliza atributos privados (`__cedula`, `__nombres`, `__edad`, `__atencion_prioritaria`) expuestos mediante `@property`; `GestorClinica` protege sus estructuras internas.

## Tipos de datos y validaciones

- `int`: edad (`0` a `120`), número de turno, contador e índices de día/horario.
- `float`: valor de la consulta (mayor a `0`).
- Carácter (`str` de longitud 1): código de jornada (`'M'` o `'T'`) y estado de matriz (`'L'` o `'O'`).
- `str`: cédula ecuatoriana de exactamente 10 dígitos numéricos (conserva ceros a la izquierda), nombres no vacíos y especialidad.
- `bool`: atención prioritaria (`S`/`N` convertido explícitamente a booleano).
- Control de errores mediante `try-except`, validación de rangos, detección de conflictos de horario ocupado y control de vector lleno.

## Menú de opciones

1. Registrar turno (actualiza la matriz 2D y rechaza horarios ocupados).
2. Visualizar todos los turnos registrados en formato tabular ordenado.
3. Consultar turnos por criterio (`cedula`, `especialidad` o `dia`).
4. Mostrar reporte de resumen (matriz de disponibilidad, turnos libres/ocupados, total recaudado, promedio del valor de consulta y pacientes con atención prioritaria).
5. Salir.

## Cómo ejecutar

Desde la carpeta del proyecto, ejecuta:

```bash
python main.py
```
