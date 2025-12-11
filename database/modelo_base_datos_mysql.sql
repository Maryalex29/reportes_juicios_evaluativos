-- ============================================================================
-- SISTEMA DE REPORTE DE JUICIOS EVALUATIVOS - SENA
-- Base de Datos Relacional MySQL para Power BI
-- Fecha: 2025-12-09
-- Regional: Bolívar - Centro de Comercio y Servicios
-- ============================================================================

-- Configuración de la base de datos
SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- Eliminar vistas si existen
DROP VIEW IF EXISTS vw_instructores_aprobacion;
DROP VIEW IF EXISTS vw_competencias_aprobadas_100;
DROP VIEW IF EXISTS vw_estado_aprendiz_competencia;
DROP VIEW IF EXISTS vw_competencias_programa;
DROP VIEW IF EXISTS vw_aprendices_por_estado;

-- Eliminar tablas si existen (en orden inverso por dependencias)
DROP TABLE IF EXISTS dim_juicio_evaluativo;
DROP TABLE IF EXISTS dim_resultado_aprendizaje;
DROP TABLE IF EXISTS dim_competencia;
DROP TABLE IF EXISTS dim_aprendiz;
DROP TABLE IF EXISTS dim_ficha;
DROP TABLE IF EXISTS dim_programa;
DROP TABLE IF EXISTS dim_centro;
DROP TABLE IF EXISTS dim_regional;
DROP TABLE IF EXISTS dim_instructor;
DROP TABLE IF EXISTS dim_fecha;

-- ============================================================================
-- TABLAS DE DIMENSIONES
-- ============================================================================

-- Dimensión Regional
CREATE TABLE dim_regional (
    id_regional INT PRIMARY KEY,
    codigo_regional VARCHAR(10),
    nombre_regional VARCHAR(100) NOT NULL,
    UNIQUE KEY uk_codigo_regional (codigo_regional)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Dimensión Centro de Formación
CREATE TABLE dim_centro (
    id_centro INT PRIMARY KEY,
    codigo_centro VARCHAR(10),
    nombre_centro VARCHAR(200) NOT NULL,
    id_regional INT NOT NULL,
    FOREIGN KEY (id_regional) REFERENCES dim_regional(id_regional),
    UNIQUE KEY uk_codigo_centro (codigo_centro)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Dimensión Programa de Formación
CREATE TABLE dim_programa (
    id_programa INT PRIMARY KEY,
    codigo_programa VARCHAR(20),
    version_programa INT,
    denominacion_programa VARCHAR(300) NOT NULL,
    UNIQUE KEY uk_codigo_version (codigo_programa, version_programa)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Dimensión Ficha de Caracterización
CREATE TABLE dim_ficha (
    id_ficha INT PRIMARY KEY,
    numero_ficha VARCHAR(20) NOT NULL UNIQUE,
    id_programa INT NOT NULL,
    id_centro INT NOT NULL,
    estado_ficha VARCHAR(50),
    modalidad VARCHAR(50),
    fecha_inicio DATE,
    fecha_fin DATE,
    fecha_reporte DATE,
    FOREIGN KEY (id_programa) REFERENCES dim_programa(id_programa),
    FOREIGN KEY (id_centro) REFERENCES dim_centro(id_centro)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Dimensión Aprendiz
CREATE TABLE dim_aprendiz (
    id_aprendiz INT PRIMARY KEY,
    tipo_documento VARCHAR(5),
    numero_documento VARCHAR(20) NOT NULL,
    nombre VARCHAR(100),
    apellidos VARCHAR(100),
    nombre_completo VARCHAR(200),
    UNIQUE KEY uk_tipo_numero_doc (tipo_documento, numero_documento)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Dimensión Competencia
CREATE TABLE dim_competencia (
    id_competencia INT PRIMARY KEY,
    codigo_competencia VARCHAR(20),
    nombre_competencia VARCHAR(500) NOT NULL,
    id_programa INT NOT NULL,
    FOREIGN KEY (id_programa) REFERENCES dim_programa(id_programa),
    UNIQUE KEY uk_codigo_comp_programa (codigo_competencia, id_programa)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Dimensión Resultado de Aprendizaje (RAP)
CREATE TABLE dim_resultado_aprendizaje (
    id_rap INT PRIMARY KEY,
    codigo_rap VARCHAR(20),
    descripcion_rap VARCHAR(1000) NOT NULL,
    id_competencia INT NOT NULL,
    FOREIGN KEY (id_competencia) REFERENCES dim_competencia(id_competencia),
    UNIQUE KEY uk_codigo_rap_comp (codigo_rap, id_competencia)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Dimensión Instructor/Funcionario
CREATE TABLE dim_instructor (
    id_instructor INT PRIMARY KEY,
    nombre_instructor VARCHAR(200) NOT NULL,
    UNIQUE KEY uk_nombre_instructor (nombre_instructor)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Dimensión Fecha (para análisis temporal)
CREATE TABLE dim_fecha (
    id_fecha INT PRIMARY KEY,
    fecha DATE NOT NULL UNIQUE,
    anio INT,
    mes INT,
    dia INT,
    trimestre INT,
    semestre INT,
    nombre_mes VARCHAR(20),
    dia_semana VARCHAR(20)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- TABLA DE HECHOS
-- ============================================================================

-- Tabla de Hechos: Juicios Evaluativos
CREATE TABLE dim_juicio_evaluativo (
    id_juicio INT PRIMARY KEY,
    id_aprendiz INT NOT NULL,
    id_ficha INT NOT NULL,
    id_rap INT NOT NULL,
    id_instructor INT,
    id_fecha_juicio INT,
    estado_aprendiz VARCHAR(50),
    juicio_evaluativo VARCHAR(50),
    fecha_hora_juicio DATETIME,
    FOREIGN KEY (id_aprendiz) REFERENCES dim_aprendiz(id_aprendiz),
    FOREIGN KEY (id_ficha) REFERENCES dim_ficha(id_ficha),
    FOREIGN KEY (id_rap) REFERENCES dim_resultado_aprendizaje(id_rap),
    FOREIGN KEY (id_instructor) REFERENCES dim_instructor(id_instructor),
    FOREIGN KEY (id_fecha_juicio) REFERENCES dim_fecha(id_fecha)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- ÍNDICES PARA OPTIMIZACIÓN
-- ============================================================================

CREATE INDEX idx_ficha_programa ON dim_ficha(id_programa);
CREATE INDEX idx_ficha_centro ON dim_ficha(id_centro);
CREATE INDEX idx_centro_regional ON dim_centro(id_regional);
CREATE INDEX idx_competencia_programa ON dim_competencia(id_programa);
CREATE INDEX idx_rap_competencia ON dim_resultado_aprendizaje(id_competencia);
CREATE INDEX idx_juicio_aprendiz ON dim_juicio_evaluativo(id_aprendiz);
CREATE INDEX idx_juicio_ficha ON dim_juicio_evaluativo(id_ficha);
CREATE INDEX idx_juicio_rap ON dim_juicio_evaluativo(id_rap);
CREATE INDEX idx_juicio_fecha ON dim_juicio_evaluativo(id_fecha_juicio);
CREATE INDEX idx_aprendiz_documento ON dim_aprendiz(tipo_documento, numero_documento);

-- ============================================================================
-- VISTAS PARA POWER BI
-- ============================================================================

-- Vista: Resumen de Aprendices por Ficha y Estado
CREATE VIEW vw_aprendices_por_estado AS
SELECT
    f.numero_ficha,
    f.estado_ficha,
    p.denominacion_programa,
    c.nombre_centro,
    r.nombre_regional,
    j.estado_aprendiz,
    COUNT(DISTINCT j.id_aprendiz) as total_aprendices,
    ROUND(COUNT(DISTINCT j.id_aprendiz) * 100.0 /
          SUM(COUNT(DISTINCT j.id_aprendiz)) OVER (PARTITION BY f.numero_ficha), 2) as porcentaje
FROM dim_juicio_evaluativo j
INNER JOIN dim_ficha f ON j.id_ficha = f.id_ficha
INNER JOIN dim_programa p ON f.id_programa = p.id_programa
INNER JOIN dim_centro c ON f.id_centro = c.id_centro
INNER JOIN dim_regional r ON c.id_regional = r.id_regional
GROUP BY f.numero_ficha, f.estado_ficha, p.denominacion_programa,
         c.nombre_centro, r.nombre_regional, j.estado_aprendiz;

-- Vista: Competencias por Programa
CREATE VIEW vw_competencias_programa AS
SELECT
    p.codigo_programa,
    p.denominacion_programa,
    c.codigo_competencia,
    c.nombre_competencia,
    COUNT(DISTINCT r.id_rap) as total_raps
FROM dim_programa p
INNER JOIN dim_competencia c ON p.id_programa = c.id_programa
LEFT JOIN dim_resultado_aprendizaje r ON c.id_competencia = r.id_competencia
GROUP BY p.codigo_programa, p.denominacion_programa, c.codigo_competencia, c.nombre_competencia;

-- Vista: Estado de Aprendiz por Competencia
CREATE VIEW vw_estado_aprendiz_competencia AS
SELECT
    a.numero_documento,
    a.nombre_completo,
    f.numero_ficha,
    c.codigo_competencia,
    c.nombre_competencia,
    COUNT(DISTINCT CASE WHEN j.juicio_evaluativo = 'APROBADO' THEN r.id_rap END) as raps_aprobados,
    COUNT(DISTINCT CASE WHEN j.juicio_evaluativo = 'POR EVALUAR' THEN r.id_rap END) as raps_por_evaluar,
    COUNT(DISTINCT r.id_rap) as total_raps,
    ROUND(COUNT(DISTINCT CASE WHEN j.juicio_evaluativo = 'APROBADO' THEN r.id_rap END) * 100.0 /
          NULLIF(COUNT(DISTINCT r.id_rap), 0), 2) as porcentaje_avance
FROM dim_aprendiz a
INNER JOIN dim_juicio_evaluativo j ON a.id_aprendiz = j.id_aprendiz
INNER JOIN dim_ficha f ON j.id_ficha = f.id_ficha
INNER JOIN dim_resultado_aprendizaje r ON j.id_rap = r.id_rap
INNER JOIN dim_competencia c ON r.id_competencia = c.id_competencia
GROUP BY a.numero_documento, a.nombre_completo, f.numero_ficha,
         c.codigo_competencia, c.nombre_competencia;

-- Vista: Competencias 100% Aprobadas por Aprendiz
CREATE VIEW vw_competencias_aprobadas_100 AS
SELECT
    a.numero_documento,
    a.nombre_completo,
    f.numero_ficha,
    c.codigo_competencia,
    c.nombre_competencia,
    COUNT(DISTINCT r.id_rap) as total_raps,
    COUNT(DISTINCT CASE WHEN j.juicio_evaluativo = 'APROBADO' THEN r.id_rap END) as raps_aprobados
FROM dim_aprendiz a
INNER JOIN dim_juicio_evaluativo j ON a.id_aprendiz = j.id_aprendiz
INNER JOIN dim_ficha f ON j.id_ficha = f.id_ficha
INNER JOIN dim_resultado_aprendizaje r ON j.id_rap = r.id_rap
INNER JOIN dim_competencia c ON r.id_competencia = c.id_competencia
GROUP BY a.numero_documento, a.nombre_completo, f.numero_ficha,
         c.codigo_competencia, c.nombre_competencia
HAVING COUNT(DISTINCT r.id_rap) = COUNT(DISTINCT CASE WHEN j.juicio_evaluativo = 'APROBADO' THEN r.id_rap END);

-- Vista: Instructores que Aprobaron RAPs
CREATE VIEW vw_instructores_aprobacion AS
SELECT
    a.numero_documento,
    a.nombre_completo as aprendiz,
    f.numero_ficha,
    c.nombre_competencia,
    r.codigo_rap,
    r.descripcion_rap,
    i.nombre_instructor,
    j.fecha_hora_juicio,
    j.juicio_evaluativo
FROM dim_juicio_evaluativo j
INNER JOIN dim_aprendiz a ON j.id_aprendiz = a.id_aprendiz
INNER JOIN dim_ficha f ON j.id_ficha = f.id_ficha
INNER JOIN dim_resultado_aprendizaje r ON j.id_rap = r.id_rap
INNER JOIN dim_competencia c ON r.id_competencia = c.id_competencia
LEFT JOIN dim_instructor i ON j.id_instructor = i.id_instructor
WHERE j.juicio_evaluativo = 'APROBADO';

-- ============================================================================
-- COMENTARIOS DE DOCUMENTACIÓN
-- ============================================================================
-- Dimensión de Regionales del SENA (33 regionales)
-- Dimensión de Centros de Formación (118 centros)
-- Dimensión de Programas de Formación
-- Dimensión de Fichas de Caracterización (hasta 30 aprendices)
-- Dimensión de Aprendices
-- Dimensión de Competencias por Programa
-- Dimensión de Resultados de Aprendizaje (RAPs)
-- Dimensión de Instructores/Funcionarios
-- Tabla de Hechos: Juicios Evaluativos
