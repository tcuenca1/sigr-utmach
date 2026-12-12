# SIGR-UTMACH — Sistema Integrado de Gestión de Reservas de Laboratorios y Equipos

Aplicación modular en Python para gestionar reservas de laboratorios y equipos académicos, validar solapamientos de horarios, persistir registros en JSON y generar reportes de ocupación.

## Propósito del proyecto
Centralizar y automatizar la reserva de recursos universitarios (laboratorios de cómputo, proyectores, kits de redes) evitando conflictos de horario y permitiendo trazabilidad sobre el uso de cada recurso.

## Estructura del repositorio

```text
sigr-utmach/
├── config/
│   └── settings.json          # Parámetros operativos del sistema
├── docs/
│   ├── requisitos.md          # Requisitos funcionales y no funcionales
│   └── arquitectura.md        # Diseño modular y flujo de datos
├── src/
│   ├── __init__.py
│   ├── modelos.py             # Entidades Usuario, Recurso y Reserva
│   ├── validadores.py         # Validación de horarios, correos y reglas
│   ├── repositorio.py         # Persistencia JSON y consultas
│   ├── gestor_reservas.py     # Lógica de negocio y detección de conflictos
│   ├── reportes.py            # Métricas de ocupación y exportación
│   └── cli.py                 # Interfaz de línea de comandos
├── tests/
│   └── test_reservas.py       # Pruebas unitarias con pytest
├── .github/workflows/
│   └── sonarcloud.yml         # Integración continua y análisis SonarCloud
├── .gitignore
├── requirements.txt
├── sonar-project.properties
└── README.md
```

## Instalación y ejecución rápida

### 1. Clonar el repositorio y crear entorno virtual

```bash
git clone https://github.com/tcuenca1/sigr-utmach.git
cd sigr-utmach
python -m venv .venv
# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1
# Linux / macOS
source .venv/bin/activate
```

### 2. Instalar dependencias y ejecutar pruebas

```bash
pip install -r requirements.txt
pytest --cov=src --cov-report=term-missing
```

### 3. Guía rápida de uso

```bash
# Ejecutar la interfaz de línea de comandos (CLI)
python -m src.cli
```

- **Parámetros configurables:** editar `config/settings.json` para ajustar horarios de atención (`07:00`–`21:00`), límite de reservas activas por usuario, formato de fecha y resumen CSV.
- **Documentación técnica:** consultar `docs/requisitos.md` (requisitos y criterios de aceptación) y `docs/arquitectura.md` (módulos, reglas operativas y flujo de ramas).

## Equipo de desarrollo (Ingeniería de Software II — 6A)
- **Terry** — Líder de Configuración / Documentación
- **Juan** — Desarrollo Backend y Lógica de Reservas
- **German** — Reportes, Métricas y Control de Cambios
- **Neyls** — Aseguramiento de Calidad y Pruebas
