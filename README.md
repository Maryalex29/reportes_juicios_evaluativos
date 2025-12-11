# Sistema de Juicios Evaluativos SENA
**Regional Bolívar - Centro de Comercio y Servicios**

Sistema ETL para procesar reportes de juicios evaluativos del SENA y analizarlos en Power BI.

---

## Estructura del Proyecto

```
PROYECTO/
├── config/
│   ├── db_config.py           # Credenciales MySQL
│   └── db_config.example.py   # Plantilla de configuración
├── database/
│   └── modelo_base_datos_mysql.sql  # Esquema de base de datos
├── datos_excel/
│   └── RJE_*.xlsx             # Archivos Excel de juicios evaluativos
├── docs/
│   ├── GUIA_POWERBI.md        # Guía completa de Power BI y DAX
│   └── MEDIDAS_DAX.md         # Referencia de medidas DAX
├── src/
│   └── etl_juicios_evaluativos.py  # Script ETL principal
├── analisis_por_programa.py   # Script de análisis por programa
└── README.md                  # Este archivo
```

---

## Inicio Rápido

### 1. Instalar Dependencias
```bash
pip install pandas openpyxl mysql-connector-python xlrd
```

### 2. Crear Base de Datos MySQL
```sql
CREATE DATABASE juicios_evaluativos CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 3. Configurar Credenciales
```bash
# Copiar plantilla y editar con tu contraseña
copy config\db_config.example.py config\db_config.py
```

### 4. Colocar Archivos Excel
Copiar los archivos RJE_*.xlsx en la carpeta `datos_excel/`

### 5. Ejecutar ETL
```bash
python src/etl_juicios_evaluativos.py
```

### 6. Conectar Power BI
1. Abrir Power BI Desktop
2. Obtener datos → Base de datos MySQL
3. Servidor: `localhost`
4. Base de datos: `juicios_evaluativos`
5. Seleccionar tablas `dim_*`

---

## Tablas Principales

| Tabla | Descripción |
|-------|-------------|
| `dim_programa` | Programas de formación |
| `dim_ficha` | Fichas de formación |
| `dim_aprendiz` | Información de aprendices |
| `dim_competencia` | Competencias por programa |
| `dim_resultado_aprendizaje` | RAPs por competencia |
| `dim_juicio_evaluativo` | Juicios evaluativos (hechos) |

---

## Datos del Sistema

| Programa | Aprendices | Competencias | RAPs |
|----------|------------|--------------|------|
| Coordinación de Procesos Logísticos | 30 | 24 | 91 |
| Gestión Documental | 34 | 22 | 97 |
| Programación para Analítica de Datos | 60 | 14 | 52 |
| Gestión Empresarial | 30 | 16 | 92 |
| **TOTAL** | **154** | **76** | **332** |

---

## Documentación

- **[docs/GUIA_POWERBI.md](docs/GUIA_POWERBI.md)** - Guía completa de Power BI paso a paso
- **[docs/MEDIDAS_DAX.md](docs/MEDIDAS_DAX.md)** - Todas las medidas DAX disponibles

---

## Ejecutar Análisis

Para ver un resumen del avance por programa:
```bash
python analisis_por_programa.py
```

---

**Versión:** 2.0
**Fecha:** Diciembre 2025
**SENA Regional Bolívar**
