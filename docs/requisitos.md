# Especificación de Requisitos — SIGR-UTMACH (v1.0.0)

## Requisitos Funcionales (RF)
- **RF-01:** Registrar usuarios con identificador único, nombre, correo institucional (`@utmachala.edu.ec`) y rol (`estudiante`, `docente`, `administrador`).
- **RF-02:** Registrar recursos clasificables por tipo (`laboratorio` o `equipo`) con capacidad y estado de disponibilidad.
- **RF-03:** Crear reservas especificando usuario, recurso, fecha, hora de inicio y hora de fin, evitando solapamiento de horarios para un mismo recurso.
- **RF-04:** Impedir que un usuario exceda el límite máximo de reservas activas configurado en `config/settings.json`.
- **RF-05:** Permitir la cancelación y consulta de reservas por usuario, recurso o fecha.
- **RF-06:** Generar reportes de ocupación separados para laboratorios y equipos, y exportar resultados a formato CSV o texto.

## Requisitos No Funcionales (RNF)
- **RNF-01 (Mantenibilidad):** Código modular en Python 3.10+ bajo `src/` con separación clara entre modelos, persistencia, lógica y presentación.
- **RNF-02 (Confiabilidad):** Cobertura de pruebas unitarias automatizadas con `pytest` y validación estricta de entradas.
- **RNF-03 (Trazabilidad):** Todo cambio a la línea base debe quedar registrado en Git y enlazado a una solicitud de cambio.

## Criterios de aceptación y verificación
- **CA-01 (Reportes CSV):** Los reportes deben soportar filtrado opcional por rango de fechas (`fecha_inicio`, `fecha_fin`) e incluir encabezado descriptivo y fila `TOTAL` (verificado en Issue #1).
- **CA-02 (Validaciones y disponibilidad):** Ninguna reserva puede solaparse ni exceder el límite de reservas activas por usuario, ofreciendo consulta de disponibilidad por fecha (verificado en Issue #2).
- **CA-03 (Pruebas y documentación):** La suite `pytest` debe ejecutarse sin errores tras cada Pull Request y la documentación (`README.md`, `docs/`) debe mantenerse sincronizada con la configuración vigente (verificado en Issue #3).
