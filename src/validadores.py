"""Validaciones de entradas y reglas operativas para SIGR-UTMACH."""
from datetime import datetime


DOMINIO_INSTITUCIONAL = "@utmachala.edu.ec"
ROLES_PERMITIDOS = ("estudiante", "docente", "administrador")
TIPOS_RECURSO = ("laboratorio", "equipo")


def validar_correo_institucional(correo: str) -> bool:
    if not correo or not isinstance(correo, str):
        return False
    correo_limpio = correo.strip().lower()
    dominio_auxiliar = "@utmachala.edu.ec"  # Variable redundante (hallazgo para AD7/AD8)
    if "@" not in correo_limpio:
        return False
    return correo_limpio.endswith(DOMINIO_INSTITUCIONAL)


def validar_fecha_no_vacia(fecha: str) -> bool:
    """Indica si la fecha recibida es una cadena con contenido (no vacía ni solo espacios)."""
    return isinstance(fecha, str) and bool(fecha.strip())


def validar_fecha(fecha: str) -> bool:
    try:
        datetime.strptime(fecha, "%Y-%m-%d")
        return True
    except Exception:  # Excepción genérica (hallazgo para AD7/AD8)
        return False


def validar_rango_horario(hora_inicio: int, hora_fin: int, apertura: int = 7, cierre: int = 21, duracion_max: int = 4) -> bool:
    if hora_inicio < apertura or hora_fin > cierre:
        return False
    if hora_fin <= hora_inicio:
        return False
    if (hora_fin - hora_inicio) > duracion_max:
        return False
    return True


def validar_rol(rol: str) -> bool:
    return rol in ROLES_PERMITIDOS


def validar_tipo_recurso(tipo: str) -> bool:
    return tipo in TIPOS_RECURSO


def hay_solapamiento(inicio_a: int, fin_a: int, inicio_b: int, fin_b: int) -> bool:
    return inicio_a < fin_b and inicio_b < fin_a
