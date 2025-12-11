"""
============================================================================
SISTEMA DE EXTRACCIÓN Y TRANSFORMACIÓN DE JUICIOS EVALUATIVOS - SENA
ETL Process: Excel to MySQL Database for Power BI
============================================================================
Autor: Sistema de Análisis RJE
Fecha: 2025-12-09
Regional: Bolívar - Centro de Comercio y Servicios - Cartagena
============================================================================
"""

import pandas as pd
import mysql.connector
from mysql.connector import Error
import os
import re
import sys
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Agregar el directorio config al path para importar la configuración
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'config'))
from db_config import DB_CONFIG

class ETLJuiciosEvaluativos:
    """
    Clase para procesar archivos de Juicios Evaluativos del SENA
    y cargarlos en una base de datos MySQL para análisis en Power BI
    """

    def __init__(self, directorio_trabajo):
        self.directorio = directorio_trabajo
        self.conn = None
        self.cursor = None

        # Contadores de IDs
        self.id_counters = {
            'regional': 1,
            'centro': 1,
            'programa': 1,
            'ficha': 1,
            'aprendiz': 1,
            'competencia': 1,
            'rap': 1,
            'instructor': 1,
            'fecha': 1,
            'juicio': 1
        }

        # Diccionarios para mapeo de IDs
        self.maps = {
            'regional': {},
            'centro': {},
            'programa': {},
            'ficha': {},
            'aprendiz': {},
            'competencia': {},
            'rap': {},
            'instructor': {},
            'fecha': {}
        }

    def conectar_db(self):
        """Conectar a la base de datos MySQL"""
        try:
            print(f"Conectando a MySQL: {DB_CONFIG['host']}:{DB_CONFIG['port']}")
            print(f"Base de datos: {DB_CONFIG['database']}")

            # Verificar si la contraseña está configurada
            if not DB_CONFIG['password']:
                print("\n⚠️  ADVERTENCIA: La contraseña de MySQL no está configurada.")
                print("   Edita el archivo config/db_config.py y configura la contraseña.")
                respuesta = input("   ¿Deseas continuar de todos modos? (s/n): ")
                if respuesta.lower() != 's':
                    print("Proceso cancelado.")
                    sys.exit(1)

            self.conn = mysql.connector.connect(**DB_CONFIG)
            self.cursor = self.conn.cursor()
            print("✓ Conexión establecida correctamente")

        except Error as e:
            print(f"✗ Error al conectar a MySQL: {e}")
            print("\nVerifica que:")
            print("1. MySQL esté instalado y ejecutándose")
            print("2. Las credenciales en config/db_config.py sean correctas")
            print("3. La base de datos 'juicios_evaluativos' exista")
            sys.exit(1)

    def crear_estructura(self):
        """Crear la estructura de la base de datos"""
        print("\nCreando estructura de base de datos...")

        script_sql = os.path.join(self.directorio, 'database', 'modelo_base_datos_mysql.sql')

        try:
            with open(script_sql, 'r', encoding='utf-8') as f:
                sql_script = f.read()

            # Dividir el script en comandos individuales
            # MySQL no soporta ejecutar múltiples comandos a la vez como SQLite
            comandos = sql_script.split(';')

            for comando in comandos:
                comando = comando.strip()
                if comando and not comando.startswith('--'):
                    try:
                        self.cursor.execute(comando)
                    except Error as e:
                        # Ignorar errores de DROP si la tabla/vista no existe
                        if 'Unknown table' not in str(e) and 'Unknown view' not in str(e):
                            print(f"Advertencia ejecutando comando: {e}")

            self.conn.commit()
            print("✓ Estructura de base de datos creada exitosamente")

        except Exception as e:
            print(f"✗ Error creando estructura: {e}")
            raise

    def extraer_informacion_cabecera(self, df):
        """
        Extrae información de la cabecera del archivo Excel
        """
        info = {
            'fecha_reporte': None,
            'numero_ficha': None,
            'codigo_programa': None,
            'version_programa': None,
            'denominacion_programa': None,
            'estado_ficha': None,
            'fecha_inicio': None,
            'fecha_fin': None,
            'modalidad': None,
            'regional': None,
            'centro': None
        }

        # Buscar en las primeras 15 filas
        for idx in range(min(15, len(df))):
            row = df.iloc[idx]
            row_text = ' '.join([str(cell) for cell in row if pd.notna(cell)])

            # Fecha del reporte
            if 'Fecha del Reporte' in row_text or 'Fecha de Reporte' in row_text:
                for cell in row:
                    if pd.notna(cell) and isinstance(cell, (str, datetime)):
                        try:
                            if isinstance(cell, datetime):
                                info['fecha_reporte'] = cell.date()
                            else:
                                info['fecha_reporte'] = pd.to_datetime(cell, errors='coerce')
                            if info['fecha_reporte']:
                                break
                        except:
                            pass

            # Ficha de Caracterización
            if 'Ficha' in row_text and 'Caracterización' in row_text:
                for cell in row:
                    if pd.notna(cell) and str(cell).isdigit():
                        info['numero_ficha'] = str(cell)
                        break

            # Código - buscar en fila 3 o buscar patrón con número de 5-6 dígitos después de dos puntos
            if idx == 3 or ('gigo' in row_text and ':' in row_text):  # Fila 3 o contiene "gigo:" (de Código:)
                for cell in row:
                    cell_str = str(cell).strip()
                    if pd.notna(cell) and cell_str.isdigit() and len(cell_str) >= 5 and len(cell_str) <= 7:
                        # Verificar que no sea la ficha (que es más larga)
                        if not info.get('numero_ficha') or cell_str != info.get('numero_ficha'):
                            info['codigo_programa'] = cell_str
                            break

            # Versión
            if 'Versión' in row_text or 'Versi�n' in row_text:
                for cell in row:
                    if pd.notna(cell) and str(cell).isdigit():
                        info['version_programa'] = int(cell)
                        break

            # Denominación
            if 'Denominación' in row_text or 'Denominaci�n' in row_text:
                for i, cell in enumerate(row):
                    cell_str = str(cell).strip()
                    if pd.notna(cell) and len(cell_str) > 5 and not str(cell).isdigit():
                        # Evitar capturar la etiqueta "Denominación:"
                        if cell_str not in ['Denominación:', 'Denominaci�n:']:
                            info['denominacion_programa'] = cell_str
                            break

            # Estado de la Ficha
            if 'Estado' in row_text and 'Ficha' in row_text:
                for cell in row:
                    if pd.notna(cell) and any(x in str(cell).upper() for x in ['EJECUCION', 'EJECUCIÓN', 'FINALIZADA', 'ACTIVA']):
                        info['estado_ficha'] = str(cell).strip()
                        break

            # Fecha Inicio
            if 'Fecha Inicio' in row_text:
                for cell in row:
                    if pd.notna(cell) and isinstance(cell, (str, datetime)):
                        try:
                            if isinstance(cell, datetime):
                                info['fecha_inicio'] = cell.date()
                            else:
                                info['fecha_inicio'] = pd.to_datetime(cell, errors='coerce')
                            if info['fecha_inicio']:
                                break
                        except:
                            pass

            # Fecha Fin
            if 'Fecha Fin' in row_text:
                for cell in row:
                    if pd.notna(cell) and isinstance(cell, (str, datetime)):
                        try:
                            if isinstance(cell, datetime):
                                info['fecha_fin'] = cell.date()
                            else:
                                info['fecha_fin'] = pd.to_datetime(cell, errors='coerce')
                            if info['fecha_fin']:
                                break
                        except:
                            pass

            # Modalidad
            if 'Modalidad' in row_text:
                for cell in row:
                    if pd.notna(cell) and any(x in str(cell).upper() for x in ['PRESENCIAL', 'VIRTUAL', 'MIXTA']):
                        info['modalidad'] = str(cell).strip()
                        break

            # Regional
            if 'Regional' in row_text and 'BOL' in row_text.upper():
                for cell in row:
                    if pd.notna(cell) and 'BOL' in str(cell).upper():
                        info['regional'] = str(cell).strip()
                        break

            # Centro
            if 'Centro' in row_text and 'Formación' in row_text or 'Formaci�n' in row_text:
                for cell in row:
                    if pd.notna(cell) and len(str(cell)) > 10 and any(x in str(cell).upper() for x in ['CENTRO', 'COMERCIO', 'SERVICIOS']):
                        info['centro'] = str(cell).strip()
                        break

        return info

    def encontrar_fila_encabezado(self, df):
        """
        Encuentra la fila que contiene los encabezados de la tabla de datos
        """
        for idx in range(min(20, len(df))):
            row = df.iloc[idx]
            row_text = ' '.join([str(cell) for cell in row if pd.notna(cell)]).upper()

            # Buscar columnas características
            if all(keyword in row_text for keyword in ['DOCUMENTO', 'NOMBRE', 'APELLIDOS', 'COMPETENCIA', 'RESULTADO']):
                return idx

        return None

    def limpiar_texto(self, texto):
        """Limpia y normaliza texto"""
        if pd.isna(texto):
            return None
        texto = str(texto).strip()
        texto = re.sub(r'\s+', ' ', texto)
        return texto if texto and texto != 'nan' else None

    def extraer_codigo_nombre(self, texto):
        """
        Extrae código y nombre de una cadena tipo: '12345 - Nombre de la competencia'
        """
        if not texto:
            return None, None

        texto = str(texto).strip()

        # Buscar patrón: código - nombre
        match = re.match(r'^(\d+)\s*-\s*(.+)$', texto)
        if match:
            return match.group(1), match.group(2).strip()

        # Si no hay código, devolver None y el texto completo
        return None, texto

    def procesar_archivo_excel(self, ruta_archivo):
        """
        Procesa un archivo Excel de Reporte de Juicios Evaluativos
        """
        print(f"\n{'='*80}")
        print(f"Procesando: {os.path.basename(ruta_archivo)}")
        print(f"{'='*80}")

        # Leer el archivo
        df = pd.read_excel(ruta_archivo, header=None)

        # Extraer información de cabecera
        info_cabecera = self.extraer_informacion_cabecera(df)
        print(f"Ficha: {info_cabecera['numero_ficha']}")
        print(f"Programa: {info_cabecera['denominacion_programa']}")

        # Encontrar fila de encabezados
        header_row = self.encontrar_fila_encabezado(df)
        if header_row is None:
            print("ERROR: No se pudo encontrar la fila de encabezados")
            return

        print(f"Encabezado encontrado en fila: {header_row}")

        # Leer datos desde la fila de encabezados
        df_datos = pd.read_excel(ruta_archivo, header=header_row)

        # Limpiar nombres de columnas
        df_datos.columns = [self.limpiar_texto(col) for col in df_datos.columns]

        print(f"Total de registros: {len(df_datos)}")
        print(f"Columnas encontradas: {list(df_datos.columns)}")

        # Insertar datos en la base de datos
        self.insertar_regional_centro(info_cabecera)
        id_programa = self.insertar_programa(info_cabecera)
        self.conn.commit()  # Commit de regional, centro y programa antes de la ficha

        id_ficha = self.insertar_ficha(info_cabecera)

        # Procesar cada fila de datos
        self.procesar_datos_aprendices(df_datos, id_ficha, info_cabecera)

        print(f"Archivo procesado exitosamente")

    def insertar_regional_centro(self, info):
        """Inserta regional y centro de formación"""
        # Regional
        regional_texto = info.get('regional', '13 - REGIONAL BOLÍVAR')
        codigo_regional, nombre_regional = self.extraer_codigo_nombre(regional_texto)

        # Si no hay código, usar valores por defecto
        if not codigo_regional:
            codigo_regional = '13'
            nombre_regional = 'REGIONAL BOLÍVAR'

        if codigo_regional not in self.maps['regional']:
            id_reg = self.id_counters['regional']
            self.cursor.execute(
                "INSERT INTO dim_regional (id_regional, codigo_regional, nombre_regional) VALUES (%s, %s, %s)",
                (id_reg, codigo_regional, nombre_regional)
            )
            self.maps['regional'][codigo_regional] = id_reg
            self.id_counters['regional'] += 1

        id_regional = self.maps['regional'][codigo_regional]

        # Centro
        centro_texto = info.get('centro', '9304 - CENTRO DE COMERCIO Y SERVICIOS')
        codigo_centro, nombre_centro = self.extraer_codigo_nombre(centro_texto)

        # Si no hay código, usar valores por defecto
        if not codigo_centro:
            codigo_centro = '9304'
            nombre_centro = 'CENTRO DE COMERCIO Y SERVICIOS'

        if codigo_centro not in self.maps['centro']:
            id_cen = self.id_counters['centro']
            self.cursor.execute(
                "INSERT INTO dim_centro (id_centro, codigo_centro, nombre_centro, id_regional) VALUES (%s, %s, %s, %s)",
                (id_cen, codigo_centro, nombre_centro, id_regional)
            )
            self.maps['centro'][codigo_centro] = id_cen
            self.id_counters['centro'] += 1

    def insertar_programa(self, info):
        """Inserta programa de formación"""
        codigo = info.get('codigo_programa')
        version = info.get('version_programa', 1)
        denominacion = info.get('denominacion_programa')

        if not codigo or not denominacion:
            return None

        key = f"{codigo}_{version}"
        if key not in self.maps['programa']:
            id_prog = self.id_counters['programa']
            self.cursor.execute(
                "INSERT INTO dim_programa (id_programa, codigo_programa, version_programa, denominacion_programa) VALUES (%s, %s, %s, %s)",
                (id_prog, codigo, version, denominacion)
            )
            self.maps['programa'][key] = id_prog
            self.id_counters['programa'] += 1

        return self.maps['programa'][key]

    def insertar_ficha(self, info):
        """Inserta ficha de caracterización"""
        numero_ficha = info.get('numero_ficha')
        if not numero_ficha:
            return None

        if numero_ficha not in self.maps['ficha']:
            id_fich = self.id_counters['ficha']
            id_programa = self.insertar_programa(info)

            # Si no se pudo insertar programa, no podemos continuar
            if not id_programa:
                print(f"ERROR: No se pudo insertar programa para ficha {numero_ficha}")
                print(f"Info: codigo={info.get('codigo_programa')}, denominacion={info.get('denominacion_programa')}")
                return None

            codigo_centro = self.extraer_codigo_nombre(info.get('centro', '9304 - CENTRO DE COMERCIO Y SERVICIOS'))[0]
            if not codigo_centro:
                codigo_centro = '9304'

            id_centro = self.maps['centro'].get(codigo_centro)
            if not id_centro:
                print(f"ERROR: No se encontró el centro con código {codigo_centro}")
                return None

            print(f"DEBUG: Insertando ficha {numero_ficha} con id_programa={id_programa}, id_centro={id_centro}")

            # Convertir fechas NaT a None
            fecha_inicio = info.get('fecha_inicio')
            if pd.isna(fecha_inicio):
                fecha_inicio = None

            fecha_fin = info.get('fecha_fin')
            if pd.isna(fecha_fin):
                fecha_fin = None

            fecha_reporte = info.get('fecha_reporte')
            if pd.isna(fecha_reporte):
                fecha_reporte = None

            self.cursor.execute(
                """INSERT INTO dim_ficha
                   (id_ficha, numero_ficha, id_programa, id_centro, estado_ficha,
                    modalidad, fecha_inicio, fecha_fin, fecha_reporte)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                (id_fich, numero_ficha, id_programa, id_centro,
                 info.get('estado_ficha'), info.get('modalidad'),
                 fecha_inicio, fecha_fin, fecha_reporte)
            )
            self.maps['ficha'][numero_ficha] = id_fich
            self.id_counters['ficha'] += 1

        return self.maps['ficha'][numero_ficha]

    def insertar_aprendiz(self, tipo_doc, num_doc, nombre, apellidos):
        """Inserta o recupera ID de aprendiz"""
        key = f"{tipo_doc}_{num_doc}"

        if key not in self.maps['aprendiz']:
            id_apr = self.id_counters['aprendiz']
            nombre_completo = f"{nombre} {apellidos}".strip() if nombre and apellidos else nombre or apellidos

            self.cursor.execute(
                """INSERT INTO dim_aprendiz
                   (id_aprendiz, tipo_documento, numero_documento, nombre, apellidos, nombre_completo)
                   VALUES (%s, %s, %s, %s, %s, %s)""",
                (id_apr, tipo_doc, num_doc, nombre, apellidos, nombre_completo)
            )
            self.maps['aprendiz'][key] = id_apr
            self.id_counters['aprendiz'] += 1

        return self.maps['aprendiz'][key]

    def insertar_competencia(self, texto_competencia, id_programa):
        """Inserta o recupera ID de competencia"""
        if not texto_competencia:
            return None

        codigo, nombre = self.extraer_codigo_nombre(texto_competencia)
        key = f"{codigo}_{id_programa}" if codigo else f"_{nombre[:50]}_{id_programa}"

        if key not in self.maps['competencia']:
            id_comp = self.id_counters['competencia']

            self.cursor.execute(
                """INSERT INTO dim_competencia
                   (id_competencia, codigo_competencia, nombre_competencia, id_programa)
                   VALUES (%s, %s, %s, %s)""",
                (id_comp, codigo, nombre or texto_competencia, id_programa)
            )
            self.maps['competencia'][key] = id_comp
            self.id_counters['competencia'] += 1

        return self.maps['competencia'][key]

    def insertar_rap(self, texto_rap, id_competencia):
        """Inserta o recupera ID de RAP"""
        if not texto_rap:
            return None

        codigo, descripcion = self.extraer_codigo_nombre(texto_rap)
        key = f"{codigo}_{id_competencia}" if codigo else f"_{descripcion[:50]}_{id_competencia}"

        if key not in self.maps['rap']:
            id_rap = self.id_counters['rap']

            self.cursor.execute(
                """INSERT INTO dim_resultado_aprendizaje
                   (id_rap, codigo_rap, descripcion_rap, id_competencia)
                   VALUES (%s, %s, %s, %s)""",
                (id_rap, codigo, descripcion or texto_rap, id_competencia)
            )
            self.maps['rap'][key] = id_rap
            self.id_counters['rap'] += 1

        return self.maps['rap'][key]

    def insertar_instructor(self, nombre):
        """Inserta o recupera ID de instructor"""
        if not nombre or nombre == '-' or nombre == 'nan':
            return None

        nombre = self.limpiar_texto(nombre)

        if nombre not in self.maps['instructor']:
            id_inst = self.id_counters['instructor']

            self.cursor.execute(
                "INSERT INTO dim_instructor (id_instructor, nombre_instructor) VALUES (%s, %s)",
                (id_inst, nombre)
            )
            self.maps['instructor'][nombre] = id_inst
            self.id_counters['instructor'] += 1

        return self.maps['instructor'][nombre]

    def procesar_datos_aprendices(self, df, id_ficha, info_cabecera):
        """Procesa los datos de aprendices y juicios evaluativos"""
        print(f"\nProcesando {len(df)} registros de juicios evaluativos...")

        id_programa = self.maps['programa'].get(f"{info_cabecera['codigo_programa']}_{info_cabecera.get('version_programa', 1)}")

        # Identificar columnas (pueden variar ligeramente)
        col_tipo_doc = None
        col_num_doc = None
        col_nombre = None
        col_apellidos = None
        col_estado = None
        col_competencia = None
        col_rap = None
        col_juicio = None
        col_fecha_juicio = None
        col_instructor = None

        for col in df.columns:
            col_upper = str(col).upper()
            if 'TIPO' in col_upper and 'DOCUMENTO' in col_upper:
                col_tipo_doc = col
            elif 'NÚMERO' in col_upper or 'NUMERO' in col_upper and 'DOCUMENTO' in col_upper:
                col_num_doc = col
            elif 'NOMBRE' in col_upper and 'APELLIDOS' not in col_upper:
                col_nombre = col
            elif 'APELLIDOS' in col_upper:
                col_apellidos = col
            elif 'ESTADO' in col_upper and 'APRENDIZ' not in col_upper:
                col_estado = col
            elif 'COMPETENCIA' in col_upper:
                col_competencia = col
            elif 'RESULTADO' in col_upper and 'APRENDIZAJE' in col_upper:
                col_rap = col
            elif 'JUICIO' in col_upper and 'EVALUATIVO' not in col_upper or 'JUICIO' in col_upper and 'EVALUACIÓN' not in col_upper:
                col_juicio = col
            elif 'FECHA' in col_upper and 'HORA' in col_upper:
                col_fecha_juicio = col
            elif 'FUNCIONARIO' in col_upper or 'INSTRUCTOR' in col_upper:
                col_instructor = col

        registros_procesados = 0

        for idx, row in df.iterrows():
            try:
                # Extraer datos de la fila
                tipo_doc = self.limpiar_texto(row[col_tipo_doc]) if col_tipo_doc else None
                num_doc = self.limpiar_texto(row[col_num_doc]) if col_num_doc else None
                nombre = self.limpiar_texto(row[col_nombre]) if col_nombre else None
                apellidos = self.limpiar_texto(row[col_apellidos]) if col_apellidos else None
                estado = self.limpiar_texto(row[col_estado]) if col_estado else None
                competencia = self.limpiar_texto(row[col_competencia]) if col_competencia else None
                rap = self.limpiar_texto(row[col_rap]) if col_rap else None
                juicio = self.limpiar_texto(row[col_juicio]) if col_juicio else None
                fecha_juicio = row[col_fecha_juicio] if col_fecha_juicio else None
                instructor = self.limpiar_texto(row[col_instructor]) if col_instructor else None

                # Validar datos mínimos
                if not num_doc or not competencia or not rap:
                    continue

                # Insertar aprendiz
                id_aprendiz = self.insertar_aprendiz(tipo_doc, num_doc, nombre, apellidos)

                # Insertar competencia
                id_competencia = self.insertar_competencia(competencia, id_programa)

                # Insertar RAP
                id_rap = self.insertar_rap(rap, id_competencia)

                # Insertar instructor
                id_instructor = self.insertar_instructor(instructor)

                # Convertir fecha NaT a None
                if pd.isna(fecha_juicio):
                    fecha_juicio = None

                # Insertar juicio evaluativo
                id_juicio = self.id_counters['juicio']

                self.cursor.execute(
                    """INSERT INTO dim_juicio_evaluativo
                       (id_juicio, id_aprendiz, id_ficha, id_rap, id_instructor,
                        estado_aprendiz, juicio_evaluativo, fecha_hora_juicio)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                    (id_juicio, id_aprendiz, id_ficha, id_rap, id_instructor,
                     estado, juicio, fecha_juicio)
                )

                self.id_counters['juicio'] += 1
                registros_procesados += 1

            except Exception as e:
                print(f"Error en fila {idx}: {str(e)}")
                continue

        self.conn.commit()
        print(f"Registros procesados: {registros_procesados}")

    def procesar_todos_archivos(self):
        """Procesa todos los archivos Excel en el directorio"""
        directorio_excel = os.path.join(self.directorio, 'datos_excel')
        archivos = [f for f in os.listdir(directorio_excel) if f.endswith('.xlsx') and f.startswith('RJE')]

        print(f"\n{'='*80}")
        print(f"Archivos encontrados: {len(archivos)}")
        print(f"{'='*80}")

        for archivo in archivos:
            ruta_completa = os.path.join(directorio_excel, archivo)
            self.procesar_archivo_excel(ruta_completa)

        self.conn.commit()

    def generar_estadisticas(self):
        """Genera estadísticas del proceso"""
        print(f"\n{'='*80}")
        print("ESTADÍSTICAS DEL PROCESO ETL")
        print(f"{'='*80}")

        stats = {}
        tablas = {
            'Regionales': 'dim_regional',
            'Centros': 'dim_centro',
            'Programas': 'dim_programa',
            'Fichas': 'dim_ficha',
            'Aprendices': 'dim_aprendiz',
            'Competencias': 'dim_competencia',
            'RAPs': 'dim_resultado_aprendizaje',
            'Instructores': 'dim_instructor',
            'Juicios Evaluativos': 'dim_juicio_evaluativo'
        }

        for nombre, tabla in tablas.items():
            self.cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
            stats[nombre] = self.cursor.fetchone()[0]

        for key, value in stats.items():
            print(f"{key:.<50} {value:>6}")

        print(f"{'='*80}")

    def cerrar_conexion(self):
        """Cierra la conexión a la base de datos"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
            print("\n✓ Conexión a base de datos cerrada")

    def ejecutar_etl_completo(self):
        """Ejecuta el proceso ETL completo"""
        try:
            print(f"\n{'#'*80}")
            print("SISTEMA DE EXTRACCIÓN Y TRANSFORMACIÓN DE JUICIOS EVALUATIVOS")
            print("SENA - Regional Bolívar - Centro de Comercio y Servicios")
            print(f"{'#'*80}")

            self.conectar_db()
            self.crear_estructura()
            self.procesar_todos_archivos()
            self.generar_estadisticas()

            print(f"\n{'='*80}")
            print("✓ PROCESO ETL COMPLETADO EXITOSAMENTE")
            print(f"Base de datos MySQL: {DB_CONFIG['database']}")
            print(f"Servidor: {DB_CONFIG['host']}:{DB_CONFIG['port']}")
            print(f"{'='*80}\n")

        except Exception as e:
            print(f"\nERROR EN EL PROCESO ETL: {str(e)}")
            raise
        finally:
            self.cerrar_conexion()


def main():
    """Función principal"""
    # Directorio de trabajo
    directorio = r"c:\Users\Mary Herrera\Desktop\PROYECTO"

    # Crear instancia del ETL
    etl = ETLJuiciosEvaluativos(directorio)

    # Ejecutar proceso completo
    etl.ejecutar_etl_completo()


if __name__ == "__main__":
    main()
