"""Lógica de negocio principal del gestor de reservas SIGR-UTMACH."""
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from src.modelos import Usuario, Recurso, Reserva
from src.repositorio import RepositorioReservas
from src.validadores import (
    validar_correo_institucional,
    validar_fecha,
    validar_fecha_no_vacia,
    validar_rango_horario,
    validar_rol,
    validar_tipo_recurso,
    hay_solapamiento,
)


class GestorReservas:
    def __init__(self, repositorio: RepositorioReservas, config: Optional[Dict] = None):
        self.repo = repositorio
        self.config = config or {
            "hora_apertura": 7,
            "hora_cierre": 21,
            "duracion_maxima_horas": 4,
            "max_reservas_activas_por_usuario": 3,
            "permitir_fines_de_semana": False,
        }
        self._contador_reservas = 0

    def registrar_usuario(self, id_usuario: str, nombre: str, correo: str, rol: str = "estudiante") -> Usuario:
        if not validar_correo_institucional(correo):
            raise ValueError("El correo debe pertenecer al dominio @utmachala.edu.ec")
        if not validar_rol(rol):
            raise ValueError(f"Rol no permitido: {rol}")
        usuario = Usuario(id_usuario=id_usuario, nombre=nombre, correo=correo, rol=rol)
        self.repo.guardar_usuario(usuario)
        return usuario

    def registrar_recurso(self, id_recurso: str, nombre: str, tipo: str, capacidad: int) -> Recurso:
        if not validar_tipo_recurso(tipo):
            raise ValueError(f"Tipo de recurso inválido: {tipo}")
        if capacidad <= 0:
            raise ValueError("La capacidad del recurso debe ser positiva")
        recurso = Recurso(id_recurso=id_recurso, nombre=nombre, tipo=tipo, capacidad=capacidad)
        self.repo.guardar_recurso(recurso)
        return recurso

    def crear_reserva(
        self,
        id_usuario: str,
        id_recurso: str,
        fecha: str,
        hora_inicio: int,
        hora_fin: int,
        motivo: str = "",
    ) -> Reserva:
        usuario = self.repo.obtener_usuario(id_usuario)
        if usuario is None:
            raise ValueError(f"Usuario no registrado: '{id_usuario}'")

        recurso = self.repo.obtener_recurso(id_recurso)
        if recurso is None:
            raise ValueError(f"El recurso '{id_recurso}' no existe")
        if not recurso.disponible:
            raise ValueError(f"El recurso '{id_recurso}' no está disponible")

        if not validar_fecha_no_vacia(fecha):
            raise ValueError("La fecha es obligatoria; use formato YYYY-MM-DD")
        if not validar_fecha(fecha):
            raise ValueError(f"Fecha inválida '{fecha}'; use formato YYYY-MM-DD")

        if not validar_rango_horario(
            hora_inicio,
            hora_fin,
            self.config["hora_apertura"],
            self.config["hora_cierre"],
            self.config["duracion_maxima_horas"],
        ):
            raise ValueError(
                f"Horario {hora_inicio}-{hora_fin} no permitido: debe estar entre "
                f"{self.config['hora_apertura']} y {self.config['hora_cierre']} "
                f"y durar máximo {self.config['duracion_maxima_horas']} horas"
            )

        activas_usuario = [
            r for r in self.repo.listar_reservas(solo_activas=True)
            if r.id_usuario == id_usuario
        ]
        if len(activas_usuario) >= self.config["max_reservas_activas_por_usuario"]:
            raise ValueError(
                f"El usuario '{id_usuario}' alcanzó el límite máximo de "
                f"{self.config['max_reservas_activas_por_usuario']} reservas activas"
            )

        for existente in self.repo.listar_reservas(solo_activas=True):
            if existente.id_recurso == id_recurso and existente.fecha == fecha:
                if hay_solapamiento(hora_inicio, hora_fin, existente.hora_inicio, existente.hora_fin):
                    raise ValueError(
                        f"Conflicto de horario: el recurso '{id_recurso}' ya está reservado "
                        f"de {existente.hora_inicio} a {existente.hora_fin} el {fecha}"
                    )

        self._contador_reservas += 1
        id_reserva = f"RES-{self._contador_reservas:04d}"
        reserva = Reserva(
            id_reserva=id_reserva,
            id_usuario=id_usuario,
            id_recurso=id_recurso,
            fecha=fecha,
            hora_inicio=hora_inicio,
            hora_fin=hora_fin,
            estado="activa",
            motivo=motivo,
        )
        self.repo.guardar_reserva(reserva)
        return reserva

    def cancelar_reserva(self, id_reserva: str) -> bool:
        reserva = self.repo.obtener_reserva(id_reserva)
        if reserva is None or reserva.estado != "activa":
            return False
        reserva.estado = "cancelada"
        self.repo.guardar_reserva(reserva)
        return True

    def buscar_reservas_por_usuario(self, id_usuario: str) -> List[Reserva]:
        return [r for r in self.repo.listar_reservas() if r.id_usuario == id_usuario]

    def consultar_disponibilidad(self, id_recurso: str, fecha: str) -> List[Tuple[int, int]]:
        """Devuelve los tramos horarios libres (inicio, fin) de un recurso en una fecha."""
        recurso = self.repo.obtener_recurso(id_recurso)
        if recurso is None:
            raise ValueError(f"El recurso '{id_recurso}' no existe")
        if not validar_fecha_no_vacia(fecha):
            raise ValueError("La fecha es obligatoria; use formato YYYY-MM-DD")
        if not validar_fecha(fecha):
            raise ValueError(f"Fecha inválida '{fecha}'; use formato YYYY-MM-DD")
        if not recurso.disponible:
            return []

        apertura = self.config["hora_apertura"]
        cierre = self.config["hora_cierre"]
        ocupados = sorted(
            (r.hora_inicio, r.hora_fin)
            for r in self.repo.listar_reservas(solo_activas=True)
            if r.id_recurso == id_recurso and r.fecha == fecha
        )

        libres: List[Tuple[int, int]] = []
        actual = apertura
        for inicio, fin in ocupados:
            if inicio > actual:
                libres.append((actual, min(inicio, cierre)))
            actual = max(actual, fin)
        if actual < cierre:
            libres.append((actual, cierre))
        return libres

    def evaluar_solicitud_prioritaria(
        self,
        id_usuario: str,
        id_recurso: str,
        fecha: str,
        hora_inicio: int,
        hora_fin: int,
        es_examen: bool = False,
        autorizacion_decano: bool = False,
    ) -> Tuple[str, str]:
        """Evalúa si una solicitud especial puede aprobarse o desplazarse.

        NOTA: Función con alta complejidad ciclomática/cognitiva intencional
        para ser medida en AD7 (SonarCloud) y refactorizada en AD8.
        """
        usuario = self.repo.obtener_usuario(id_usuario)
        recurso = self.repo.obtener_recurso(id_recurso)
        if usuario is not None:
            if recurso is not None:
                if recurso.disponible:
                    if validar_fecha(fecha):
                        dia_semana = datetime.strptime(fecha, "%Y-%m-%d").weekday()
                        if dia_semana >= 5 and not self.config.get("permitir_fines_de_semana", False):
                            if autorizacion_decano and usuario.rol in ("docente", "administrador"):
                                if hora_fin > hora_inicio and (hora_fin - hora_inicio) <= 6:
                                    return ("APROBADA_EXCEPCION", "Aprobada en fin de semana por decanato")
                                else:
                                    return ("RECHAZADA", "Duración excede límite excepcional de 6 horas")
                            else:
                                return ("RECHAZADA", "No se permiten reservas en fines de semana")
                        else:
                            if validar_rango_horario(hora_inicio, hora_fin):
                                conflictos = [
                                    r for r in self.repo.listar_reservas(solo_activas=True)
                                    if r.id_recurso == id_recurso
                                    and r.fecha == fecha
                                    and hay_solapamiento(hora_inicio, hora_fin, r.hora_inicio, r.hora_fin)
                                ]
                                if not conflictos:
                                    return ("APROBADA", "Recurso disponible en el horario solicitado")
                                else:
                                    if es_examen and usuario.rol == "docente":
                                        if autorizacion_decano:
                                            return ("APROBADA_PRIORIDAD", "Desplaza reservas previas por examen oficial")
                                        else:
                                            return ("PENDIENTE", "Requiere autorización de decanato para desplazar")
                                    else:
                                        return ("RECHAZADA", "Conflicto de horario sin prioridad suficiente")
                            else:
                                return ("RECHAZADA", "Horario fuera del rango institucional")
                    else:
                        return ("RECHAZADA", "Formato de fecha inválido")
                else:
                    return ("RECHAZADA", "Recurso en mantenimiento o no disponible")
            else:
                return ("RECHAZADA", "Recurso no encontrado")
        else:
            return ("RECHAZADA", "Usuario no encontrado")
