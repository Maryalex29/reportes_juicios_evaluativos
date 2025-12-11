"""
Configuración de conexión a MySQL
"""

# Configuración de la base de datos MySQL
DB_CONFIG = {
    'host': 'localhost',          # Servidor MySQL (cambiar si es remoto)
    'port': 3306,                 # Puerto por defecto de MySQL
    'user': 'root',               # Usuario de MySQL (cambiar según tu configuración)
    'password': '',               # Contraseña de MySQL (IMPORTANTE: configurar antes de usar)
    'database': 'juicios_evaluativos',  # Nombre de la base de datos
    'charset': 'utf8mb4',
    'collation': 'utf8mb4_unicode_ci',
    'autocommit': False
}

# Nota de seguridad:
# Para producción, considera usar variables de entorno en lugar de hardcodear la contraseña
# Ejemplo:
# import os
# DB_CONFIG['password'] = os.getenv('MYSQL_PASSWORD', '')
