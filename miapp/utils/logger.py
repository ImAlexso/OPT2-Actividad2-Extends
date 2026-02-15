"""
logger.py

Este módulo se encarga de configurar el sistema de logging
de TODA la aplicación de forma centralizada.

La idea es:
- Configurar el logger UNA SOLA VEZ al arrancar el programa
- Definir dónde se guardan los logs
- Definir el formato y los niveles
- Evitar que cada módulo tenga que reinventar el logging

El resto del proyecto:
- NO escribe archivos de log a mano
- NO gestiona timestamps
- SOLO emite mensajes (info, warning, error)
"""

import logging
from miapp.utils.paths import RESULTADOS_DIR


def configurar_logger():
    """
    Configura el sistema de logging global de la aplicación.

    Esta función debe llamarse UNA VEZ al inicio del programa (en main.py).

    Decisiones de diseño:
    - El log se guarda en resultados/app.log
    - Solo se escribe a fichero (no consola)
    - Se usan niveles INFO, WARNING y ERROR
    - El formato incluye timestamp, nivel y mensaje
    """

    # Aseguramos la ruta del archivo de log
    log_path = RESULTADOS_DIR / "app.log"

    # Formato del mensaje de log:
    # - fecha y hora
    # - nivel (INFO, WARNING, ERROR)
    # - mensaje
    formato = "%(asctime)s | %(levelname)s | %(message)s"

    # Configuración básica del sistema de logging
    logging.basicConfig(
        filename=log_path,
        level=logging.INFO,          # Nivel mínimo que se registrará
        format=formato,
        encoding="utf-8"
    )


def get_logger():
    """
    Devuelve el logger configurado para la aplicación.

    Este logger se usa en cualquier módulo del proyecto
    (services, loader, etc.) para registrar eventos.

    Importante:
    - NO vuelve a configurar el logger
    - Solo devuelve la instancia ya creada

    Uso conceptual:
    - logger.info("mensaje")
    - logger.warning("mensaje")
    - logger.error("mensaje")
    """

    return logging.getLogger()
