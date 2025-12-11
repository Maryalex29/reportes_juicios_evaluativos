"""
Configuración de conexión a MySQL - ARCHIVO DE EJEMPLO
Copia este archivo a 'db_config.py' y configura tus credenciales
"""

# Configuración de la base de datos MySQL
DB_CONFIG = {
    'host': 'localhost',          # Servidor MySQL (cambiar si es remoto)
    'port': 3306,                 # Puerto por defecto de MySQL
    'user': 'root',               # Usuario de MySQL (cambiar según tu configuración)
    'password': '',               # ⚠️ IMPORTANTE: Configura tu contraseña aquí
    'database': 'juicios_evaluativos',  # Nombre de la base de datos
    'charset': 'utf8mb4',
    'collation': 'utf8mb4_unicode_ci',
    'autocommit': False
}

# INSTRUCCIONES:
# 1. Copia este archivo y renómbralo a 'db_config.py'
# 2. Configura tu contraseña de MySQL en el campo 'password'
# 3. Ajusta 'host', 'port' y 'user' según tu configuración
# 4. NO subas db_config.py a control de versiones (está en .gitignore)

# NOTA DE SEGURIDAD:
# Para producción, considera usar variables de entorno:
# import os
# DB_CONFIG['password'] = os.getenv('MYSQL_PASSWORD', '')
