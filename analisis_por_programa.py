"""
================================================================================
ANÁLISIS DE AVANCE POR PROGRAMA - Sistema de Juicios Evaluativos SENA
================================================================================
Este script genera un reporte del avance general por programa de formación
Fecha: 2025-12-10
================================================================================
"""

import mysql.connector
from mysql.connector import Error
import sys
import os

# Configurar encoding para Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'ignore')

def conectar_mysql():
    """Conectar a MySQL probando diferentes configuraciones"""
    configuraciones = [
        {'host': 'localhost', 'user': 'root', 'password': '', 'database': 'juicios_evaluativos'},
        {'host': 'localhost', 'user': 'root', 'password': 'root', 'database': 'juicios_evaluativos'},
        {'host': 'localhost', 'user': 'root', 'password': 'mysql', 'database': 'juicios_evaluativos'},
        {'host': 'localhost', 'user': 'root', 'password': '1234', 'database': 'juicios_evaluativos'},
    ]

    print("=" * 90)
    print("ANALISIS DE AVANCE POR PROGRAMA")
    print("=" * 90)
    print("\n[*] Conectando a MySQL...\n")

    for i, config in enumerate(configuraciones, 1):
        try:
            pwd_display = "sin contraseña" if not config['password'] else f"contraseña: {'*' * len(config['password'])}"
            print(f"   Intento {i}: {config['user']}@{config['host']} ({pwd_display})")
            conn = mysql.connector.connect(**config)
            print(f"   [+] Conexión establecida\n")
            return conn
        except Error:
            if i < len(configuraciones):
                continue
            else:
                print(f"\n[X] No se pudo conectar a MySQL")
                return None

    return None

def analizar_por_programa():
    """Ejecutar análisis completo por programa"""

    conn = conectar_mysql()
    if not conn:
        sys.exit(1)

    cursor = conn.cursor()

    print("\n" + "=" * 90)
    print("1. RESUMEN GENERAL POR PROGRAMA")
    print("=" * 90)

    # Consulta principal
    consulta_resumen = """
    SELECT
        p.codigo_programa,
        LEFT(p.denominacion_programa, 40) as programa,
        COUNT(DISTINCT a.id_aprendiz) as total_aprendices,
        COUNT(DISTINCT c.id_competencia) as total_competencias,
        COUNT(DISTINCT r.id_rap) as total_raps,
        COUNT(DISTINCT CASE WHEN j.juicio_evaluativo <> '-' THEN j.id_rap END) as raps_aprobados,
        COUNT(DISTINCT CASE WHEN j.juicio_evaluativo = '-' THEN j.id_rap END) as raps_pendientes,
        ROUND(
            COUNT(DISTINCT CASE WHEN j.juicio_evaluativo <> '-' THEN j.id_rap END) * 100.0 /
            COUNT(DISTINCT j.id_rap),
            1
        ) as porcentaje_avance
    FROM dim_programa p
    INNER JOIN dim_ficha f ON p.id_programa = f.id_programa
    INNER JOIN dim_juicio_evaluativo j ON f.id_ficha = j.id_ficha
    INNER JOIN dim_aprendiz a ON j.id_aprendiz = a.id_aprendiz
    INNER JOIN dim_resultado_aprendizaje r ON j.id_rap = r.id_rap
    INNER JOIN dim_competencia c ON r.id_competencia = c.id_competencia
    GROUP BY p.id_programa, p.codigo_programa, p.denominacion_programa
    ORDER BY p.codigo_programa;
    """

    cursor.execute(consulta_resumen)
    resultados = cursor.fetchall()

    if resultados:
        print("\n┌─────────┬──────────────────────────────────────────┬──────────┬───────┬──────┬──────────┬───────────┬────────┐")
        print("│ Código  │ Programa                                 │ Aprend.  │ Comp. │ RAPs │ Aprob.   │ Pend.     │ % Av.  │")
        print("├─────────┼──────────────────────────────────────────┼──────────┼───────┼──────┼──────────┼───────────┼────────┤")

        for codigo, prog, aprend, comp, raps, aprob, pend, porc in resultados:
            print(f"│ {codigo:7} │ {prog:40} │ {aprend:8} │ {comp:5} │ {raps:4} │ {aprob:8} │ {pend:9} │ {porc:5.1f}% │")

        print("└─────────┴──────────────────────────────────────────┴──────────┴───────┴──────┴──────────┴───────────┴────────┘")
    else:
        print("\n[!] No se encontraron datos")

    # Análisis de competencias completadas - VERSIÓN SIMPLIFICADA
    print("\n" + "=" * 90)
    print("2. COMPETENCIAS POR PROGRAMA")
    print("=" * 90)

    consulta_competencias = """
    SELECT
        p.codigo_programa,
        LEFT(p.denominacion_programa, 40) as programa,
        COUNT(DISTINCT c.id_competencia) as total_competencias
    FROM dim_programa p
    INNER JOIN dim_competencia c ON p.id_programa = c.id_programa
    GROUP BY p.codigo_programa, p.denominacion_programa
    ORDER BY p.codigo_programa;
    """

    cursor.execute(consulta_competencias)
    resultados_comp = cursor.fetchall()

    if resultados_comp:
        print("\n┌─────────┬──────────────────────────────────────────┬───────────────┐")
        print("│ Código  │ Programa                                 │ Total Comp.   │")
        print("├─────────┼──────────────────────────────────────────┼───────────────┤")

        for codigo, prog, total in resultados_comp:
            print(f"│ {codigo:7} │ {prog:40} │ {total:13} │")

        print("└─────────┴──────────────────────────────────────────┴───────────────┘")

    # Promedio por aprendiz
    print("\n" + "=" * 90)
    print("3. PROMEDIO DE AVANCE POR APRENDIZ EN CADA PROGRAMA")
    print("=" * 90)

    consulta_promedio = """
    SELECT
        p.codigo_programa,
        LEFT(p.denominacion_programa, 40) as programa,
        ROUND(AVG(raps_aprobados), 1) as promedio_raps_aprobados,
        ROUND(AVG(porcentaje_avance), 1) as promedio_porcentaje
    FROM (
        SELECT
            p.id_programa,
            a.id_aprendiz,
            COUNT(DISTINCT CASE WHEN j.juicio_evaluativo <> '-' THEN j.id_rap END) as raps_aprobados,
            ROUND(
                COUNT(DISTINCT CASE WHEN j.juicio_evaluativo <> '-' THEN j.id_rap END) * 100.0 /
                COUNT(DISTINCT j.id_rap),
                1
            ) as porcentaje_avance
        FROM dim_programa p
        INNER JOIN dim_ficha f ON p.id_programa = f.id_programa
        INNER JOIN dim_juicio_evaluativo j ON f.id_ficha = j.id_ficha
        INNER JOIN dim_aprendiz a ON j.id_aprendiz = a.id_aprendiz
        GROUP BY p.id_programa, a.id_aprendiz
    ) as avance_por_aprendiz
    INNER JOIN dim_programa p ON avance_por_aprendiz.id_programa = p.id_programa
    GROUP BY p.id_programa, p.codigo_programa, p.denominacion_programa
    ORDER BY p.codigo_programa;
    """

    cursor.execute(consulta_promedio)
    resultados_prom = cursor.fetchall()

    if resultados_prom:
        print("\n┌─────────┬──────────────────────────────────────────┬─────────────────────────┬──────────────────┐")
        print("│ Código  │ Programa                                 │ Promedio RAPs Aprobados │ Promedio % Avance│")
        print("├─────────┼──────────────────────────────────────────┼─────────────────────────┼──────────────────┤")

        for codigo, prog, prom_raps, prom_porc in resultados_prom:
            print(f"│ {codigo:7} │ {prog:40} │ {prom_raps:23.1f} │ {prom_porc:15.1f}% │")

        print("└─────────┴──────────────────────────────────────────┴─────────────────────────┴──────────────────┘")

    # Estadísticas generales
    print("\n" + "=" * 90)
    print("4. ESTADÍSTICAS GENERALES")
    print("=" * 90)

    consulta_stats = """
    SELECT
        COUNT(DISTINCT p.id_programa) as total_programas,
        COUNT(DISTINCT a.id_aprendiz) as total_aprendices,
        COUNT(DISTINCT j.id_rap) as total_raps_evaluados,
        COUNT(DISTINCT CASE WHEN j.juicio_evaluativo <> '-' THEN j.id_rap END) as total_raps_aprobados,
        ROUND(
            COUNT(DISTINCT CASE WHEN j.juicio_evaluativo <> '-' THEN j.id_rap END) * 100.0 /
            COUNT(DISTINCT j.id_rap),
            1
        ) as porcentaje_global
    FROM dim_programa p
    INNER JOIN dim_ficha f ON p.id_programa = f.id_programa
    INNER JOIN dim_juicio_evaluativo j ON f.id_ficha = j.id_ficha
    INNER JOIN dim_aprendiz a ON j.id_aprendiz = a.id_aprendiz;
    """

    cursor.execute(consulta_stats)
    stats = cursor.fetchone()

    if stats:
        print(f"\n  Total de Programas:        {stats[0]}")
        print(f"  Total de Aprendices:       {stats[1]}")
        print(f"  Total RAPs Evaluados:      {stats[2]}")
        print(f"  Total RAPs Aprobados:      {stats[3]}")
        print(f"  Porcentaje Global:         {stats[4]:.1f}%")

    # Top 3 programas con mejor avance
    print("\n" + "=" * 90)
    print("5. RANKING DE PROGRAMAS POR AVANCE")
    print("=" * 90)

    consulta_ranking = """
    SELECT
        p.codigo_programa,
        LEFT(p.denominacion_programa, 50) as programa,
        ROUND(
            COUNT(DISTINCT CASE WHEN j.juicio_evaluativo <> '-' THEN j.id_rap END) * 100.0 /
            COUNT(DISTINCT j.id_rap),
            1
        ) as porcentaje_avance
    FROM dim_programa p
    INNER JOIN dim_ficha f ON p.id_programa = f.id_programa
    INNER JOIN dim_juicio_evaluativo j ON f.id_ficha = j.id_ficha
    GROUP BY p.id_programa, p.codigo_programa, p.denominacion_programa
    ORDER BY porcentaje_avance DESC;
    """

    cursor.execute(consulta_ranking)
    ranking = cursor.fetchall()

    if ranking:
        print("\n  Ranking de mejor a menor avance:")
        print("  ┌─────┬─────────┬──────────────────────────────────────────────────────┬──────────┐")
        print("  │ Pos │ Código  │ Programa                                             │ % Avance │")
        print("  ├─────┼─────────┼──────────────────────────────────────────────────────┼──────────┤")

        for i, (codigo, prog, porc) in enumerate(ranking, 1):
            emoji = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else "  "
            print(f"  │ {emoji}{i:2} │ {codigo:7} │ {prog:52} │ {porc:7.1f}% │")

        print("  └─────┴─────────┴──────────────────────────────────────────────────────┴──────────┘")

    cursor.close()
    conn.close()

    print("\n" + "=" * 90)
    print("[+] Análisis completado")
    print("=" * 90)
    print("\nEste reporte puede ser replicado en Power BI usando las medidas DAX")
    print("documentadas en: docs/MEDIDAS_DAX.md y docs/REPORTE_POR_PROGRAMA.md")
    print("=" * 90 + "\n")

if __name__ == "__main__":
    try:
        analizar_por_programa()
    except KeyboardInterrupt:
        print("\n\n[!] Análisis cancelado por el usuario")
        sys.exit(0)
    except Exception as e:
        print(f"\n[X] Error inesperado: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
