# Medidas DAX para Modelo Dimensional

Guía completa de medidas DAX optimizadas para trabajar con las tablas `dim_*` directamente.

---

## 📋 Tabla de Contenido

1. [Relaciones del Modelo](#relaciones-del-modelo)
2. [Medidas Básicas](#medidas-básicas)
3. [Medidas de Aprendices](#medidas-de-aprendices)
4. [Medidas de Competencias y RAPs](#medidas-de-competencias-y-raps)
5. [Medidas de Rendimiento](#medidas-de-rendimiento)
6. [Medidas de Instructores](#medidas-de-instructores)
7. [Medidas de Tiempo](#medidas-de-tiempo)
8. [Medidas Avanzadas](#medidas-avanzadas)
9. [Tablas Calculadas](#tablas-calculadas)

---

## 1. Relaciones del Modelo

### Configurar Relaciones en Power BI

Antes de crear medidas, configura estas relaciones en **Vista de Modelo**:

```
dim_regional (1) ──→ (∞) dim_centro
    id_regional          id_regional

dim_centro (1) ──→ (∞) dim_ficha
    id_centro            id_centro

dim_programa (1) ──→ (∞) dim_ficha
    id_programa          id_programa

dim_programa (1) ──→ (∞) dim_competencia
    id_programa          id_programa

dim_competencia (1) ──→ (∞) dim_resultado_aprendizaje
    id_competencia       id_competencia

dim_ficha (1) ──→ (∞) dim_juicio_evaluativo
    id_ficha             id_ficha

dim_aprendiz (1) ──→ (∞) dim_juicio_evaluativo
    id_aprendiz          id_aprendiz

dim_resultado_aprendizaje (1) ──→ (∞) dim_juicio_evaluativo
    id_rap               id_rap

dim_instructor (1) ──→ (∞) dim_juicio_evaluativo
    id_instructor        id_instructor

dim_fecha (1) ──→ (∞) dim_juicio_evaluativo
    id_fecha             id_fecha_juicio
```

**IMPORTANTE:** Todas las relaciones deben ser:
- Cardinalidad: **Uno a varios (1:∞)**
- Dirección del filtro cruzado: **Unidireccional** (excepto casos específicos)

---

## 2. Medidas Básicas

### Conteos Fundamentales

```dax
// Total de Juicios Evaluativos
Total Juicios = COUNTROWS(dim_juicio_evaluativo)

// Total de Aprendices Únicos
Total Aprendices =
DISTINCTCOUNT(dim_juicio_evaluativo[id_aprendiz])

// Total de Fichas Activas
Total Fichas =
DISTINCTCOUNT(dim_juicio_evaluativo[id_ficha])

// Total de Competencias
Total Competencias =
COUNTROWS(dim_competencia)

// Total de RAPs
Total RAPs =
COUNTROWS(dim_resultado_aprendizaje)

// Total de Instructores Activos
Total Instructores =
DISTINCTCOUNT(dim_juicio_evaluativo[id_instructor])
```

---

## 3. Medidas de Aprendices

### Estados de Aprendices

```dax
// Aprendices en Formación
Aprendices En Formación =
CALCULATE(
    DISTINCTCOUNT(dim_juicio_evaluativo[id_aprendiz]),
    dim_juicio_evaluativo[estado_aprendiz] = "EN FORMACION"
)

// Aprendices Retirados
Aprendices Retirados =
CALCULATE(
    DISTINCTCOUNT(dim_juicio_evaluativo[id_aprendiz]),
    dim_juicio_evaluativo[estado_aprendiz] = "RETIRO VOLUNTARIO"
)

// Aprendices Cancelados
Aprendices Cancelados =
CALCULATE(
    DISTINCTCOUNT(dim_juicio_evaluativo[id_aprendiz]),
    dim_juicio_evaluativo[estado_aprendiz] IN {"CANCELACION", "CANCELADO"}
)

// % Aprendices en Formación
% En Formación =
DIVIDE(
    [Aprendices En Formación],
    [Total Aprendices],
    0
) * 100

// % Deserción (Retiros + Cancelados)
% Deserción =
DIVIDE(
    [Aprendices Retirados] + [Aprendices Cancelados],
    [Total Aprendices],
    0
) * 100
```

### Avance de Aprendices

```dax
// Promedio de Avance General
Avance Promedio % =
VAR TotalRAPsPorAprendiz =
    SUMMARIZE(
        dim_juicio_evaluativo,
        dim_aprendiz[id_aprendiz],
        "TotalRAPs", DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
        "RAPsAprobados",
            CALCULATE(
                DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
                dim_juicio_evaluativo[juicio_evaluativo] = "APROBADO"
            )
    )
RETURN
    AVERAGEX(
        TotalRAPsPorAprendiz,
        DIVIDE([RAPsAprobados], [TotalRAPs], 0)
    ) * 100

// Aprendices con Avance > 50%
Aprendices Avanzados =
VAR TablaAvance =
    ADDCOLUMNS(
        SUMMARIZE(
            dim_juicio_evaluativo,
            dim_aprendiz[id_aprendiz]
        ),
        "Avance",
            VAR TotalRAPs = DISTINCTCOUNT(dim_juicio_evaluativo[id_rap])
            VAR RAPsAprobados =
                CALCULATE(
                    DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
                    dim_juicio_evaluativo[juicio_evaluativo] = "APROBADO"
                )
            RETURN DIVIDE(RAPsAprobados, TotalRAPs, 0)
    )
RETURN
    COUNTROWS(FILTER(TablaAvance, [Avance] > 0.5))

// Aprendices en Riesgo (< 30% avance)
Aprendices en Riesgo =
VAR TablaAvance =
    ADDCOLUMNS(
        SUMMARIZE(
            dim_juicio_evaluativo,
            dim_aprendiz[id_aprendiz]
        ),
        "Avance",
            VAR TotalRAPs = DISTINCTCOUNT(dim_juicio_evaluativo[id_rap])
            VAR RAPsAprobados =
                CALCULATE(
                    DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
                    dim_juicio_evaluativo[juicio_evaluativo] = "APROBADO"
                )
            RETURN DIVIDE(RAPsAprobados, TotalRAPs, 0)
    )
RETURN
    COUNTROWS(FILTER(TablaAvance, [Avance] < 0.3))
```

---

## 4. Medidas de Competencias y RAPs

### RAPs Aprobados/Pendientes

```dax
// Total RAPs Aprobados
RAPs Aprobados =
CALCULATE(
    COUNTROWS(dim_juicio_evaluativo),
    dim_juicio_evaluativo[juicio_evaluativo] = "APROBADO"
)

// Total RAPs Pendientes
RAPs Pendientes =
CALCULATE(
    COUNTROWS(dim_juicio_evaluativo),
    dim_juicio_evaluativo[juicio_evaluativo] = "POR EVALUAR"
)

// Total RAPs No Aprobados
RAPs No Aprobados =
CALCULATE(
    COUNTROWS(dim_juicio_evaluativo),
    dim_juicio_evaluativo[juicio_evaluativo] = "NO APROBADO"
)

// Tasa de Aprobación
Tasa Aprobación % =
DIVIDE(
    [RAPs Aprobados],
    [Total Juicios],
    0
) * 100

// Tasa de Reprobación
Tasa Reprobación % =
DIVIDE(
    [RAPs No Aprobados],
    [Total Juicios],
    0
) * 100
```

### RAPs por Aprendiz (Para Segmentador) - VERSIÓN CORRECTA

**IMPORTANTE:** En tu base de datos, el campo `juicio_evaluativo` contiene:
- **"-"** (guión) = RAP sin evaluar
- **Nombre del instructor** = RAP aprobado por ese instructor

```dax
// Total de RAPs Asignados al Aprendiz
Total RAPs Aprendiz =
CALCULATE(
    DISTINCTCOUNT(dim_juicio_evaluativo[id_rap])
)

// RAPs Aprobados por Aprendiz
// Un RAP está aprobado si tiene el nombre de un instructor (no es "-")
RAPs Aprobados Aprendiz =
CALCULATE(
    DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
    dim_juicio_evaluativo[juicio_evaluativo] <> "-"
)

// RAPs Pendientes por Aprendiz (Sin Evaluar)
// Un RAP está pendiente si tiene el valor "-"
RAPs Pendientes Aprendiz =
CALCULATE(
    DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
    dim_juicio_evaluativo[juicio_evaluativo] = "-"
)

// RAPs que Faltan por Aprobar (mismo que Pendientes en este caso)
RAPs Faltantes Aprendiz =
[RAPs Pendientes Aprendiz]

// % Avance en la Formación
% Avance Aprendiz =
DIVIDE(
    [RAPs Aprobados Aprendiz],
    [Total RAPs Aprendiz],
    0
) * 100

// Número de Ficha del Aprendiz (Para mostrar en tabla)
Número Ficha =
IF(
    HASONEVALUE(dim_aprendiz[id_aprendiz]),
    CALCULATE(
        MIN(dim_ficha[numero_ficha])
    ),
    BLANK()
)

// ALTERNATIVA SIMPLE: Si la medida anterior no funciona, usa esta
Ficha Aprendiz =
SELECTEDVALUE(dim_ficha[numero_ficha], "Sin Ficha")
```

---

### Competencias por Aprendiz (Para Segmentador) - ✅ VERSIÓN FINAL CORREGIDA

**DIAGNÓSTICO:** Se identificó que la relación `dim_aprendiz → dim_ficha → dim_programa` no funciona en Power BI. La única forma correcta de contar competencias es calculándolas desde `dim_juicio_evaluativo`.

**SOLUCIÓN:** Eliminar `KEEPFILTERS(dim_aprendiz)` y dejar que el filtro se propague naturalmente a través de `dim_juicio_evaluativo`.

```dax
// Total de Competencias Asignadas al Aprendiz
// Esta medida cuenta las competencias desde los juicios evaluativos del aprendiz
Total Competencias Aprendiz =
CALCULATE(
    DISTINCTCOUNT(dim_competencia[id_competencia])
)

// Competencias Completadas (100% de RAPs Aprobados)
Competencias Completadas Aprendiz =
VAR TablaCompetencias =
    SUMMARIZE(
        dim_juicio_evaluativo,
        dim_competencia[id_competencia],
        "TotalRAPs",
            CALCULATE(
                DISTINCTCOUNT(dim_juicio_evaluativo[id_rap])
            ),
        "RAPsAprobados",
            CALCULATE(
                DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
                dim_juicio_evaluativo[juicio_evaluativo] <> "-"
            )
    )
RETURN
    COUNTROWS(
        FILTER(
            TablaCompetencias,
            [TotalRAPs] = [RAPsAprobados] && [TotalRAPs] > 0
        )
    )

// Competencias en Progreso (Al menos 1 RAP aprobado pero no todas)
Competencias en Progreso Aprendiz =
VAR TablaCompetencias =
    SUMMARIZE(
        dim_juicio_evaluativo,
        dim_competencia[id_competencia],
        "TotalRAPs",
            CALCULATE(
                DISTINCTCOUNT(dim_juicio_evaluativo[id_rap])
            ),
        "RAPsAprobados",
            CALCULATE(
                DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
                dim_juicio_evaluativo[juicio_evaluativo] <> "-"
            )
    )
RETURN
    COUNTROWS(
        FILTER(
            TablaCompetencias,
            [RAPsAprobados] > 0 && [RAPsAprobados] < [TotalRAPs]
        )
    )

// Competencias Sin Iniciar (0 RAPs aprobados)
Competencias Sin Iniciar Aprendiz =
VAR TablaCompetencias =
    SUMMARIZE(
        dim_juicio_evaluativo,
        dim_competencia[id_competencia],
        "TotalRAPs",
            CALCULATE(
                DISTINCTCOUNT(dim_juicio_evaluativo[id_rap])
            ),
        "RAPsAprobados",
            CALCULATE(
                DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
                dim_juicio_evaluativo[juicio_evaluativo] <> "-"
            )
    )
RETURN
    COUNTROWS(
        FILTER(
            TablaCompetencias,
            [RAPsAprobados] = 0
        )
    )

// % de Competencias Completadas
% Competencias Completadas =
DIVIDE(
    [Competencias Completadas Aprendiz],
    [Total Competencias Aprendiz],
    0
) * 100

// % Promedio de Avance en Competencias
% Promedio Avance Competencias =
VAR TablaCompetencias =
    SUMMARIZE(
        dim_juicio_evaluativo,
        dim_competencia[id_competencia],
        "TotalRAPs",
            CALCULATE(
                DISTINCTCOUNT(dim_juicio_evaluativo[id_rap])
            ),
        "RAPsAprobados",
            CALCULATE(
                DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
                dim_juicio_evaluativo[juicio_evaluativo] <> "-"
            )
    )
VAR TablaConPorcentaje =
    ADDCOLUMNS(
        TablaCompetencias,
        "PorcentajeAvance",
        DIVIDE([RAPsAprobados], [TotalRAPs], 0)
    )
RETURN
    AVERAGEX(TablaConPorcentaje, [PorcentajeAvance]) * 100
```

**🎯 RESUMEN DE CAMBIOS:**
- ❌ **ANTES:** `KEEPFILTERS(dim_aprendiz)` intentaba mantener el filtro pero no funcionaba
- ❌ **ANTES:** `KEEPFILTERS(dim_juicio_evaluativo)` era redundante
- ✅ **AHORA:** Solo usamos `dim_juicio_evaluativo` sin KEEPFILTERS
- ✅ **RESULTADO:** El filtro del segmentador se propaga correctamente y muestra 14 competencias (correcto para Programación para Analítica de Datos)

---

## Análisis por Programa - Medidas Generales

Estas medidas te permiten analizar el avance general de todos los aprendices agrupados por programa de formación.

### Medidas de Conteo por Programa

```dax
// Total de Aprendices por Programa
Total Aprendices Programa =
CALCULATE(
    DISTINCTCOUNT(dim_aprendiz[id_aprendiz])
)

// Total de Competencias del Programa
Total Competencias Programa =
CALCULATE(
    DISTINCTCOUNT(dim_competencia[id_competencia])
)

// Total de RAPs del Programa
Total RAPs Programa =
CALCULATE(
    DISTINCTCOUNT(dim_resultado_aprendizaje[id_rap])
)
```

### Medidas de Avance General de RAPs por Programa

```dax
// Total de RAPs Evaluados en el Programa
RAPs Evaluados Programa =
CALCULATE(
    DISTINCTCOUNT(dim_juicio_evaluativo[id_rap])
)

// Total de RAPs Aprobados en el Programa
RAPs Aprobados Programa =
CALCULATE(
    DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
    dim_juicio_evaluativo[juicio_evaluativo] <> "-"
)

// Total de RAPs Pendientes en el Programa
RAPs Pendientes Programa =
CALCULATE(
    DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
    dim_juicio_evaluativo[juicio_evaluativo] = "-"
)

// % de Avance de RAPs del Programa (General)
% Avance RAPs Programa =
DIVIDE(
    [RAPs Aprobados Programa],
    [RAPs Evaluados Programa],
    0
) * 100

// % de RAPs Evaluados vs Total del Programa
% RAPs Evaluados Programa =
DIVIDE(
    [RAPs Evaluados Programa],
    [Total RAPs Programa],
    0
) * 100
```

### Medidas de Avance de Competencias por Programa

```dax
// Competencias con al menos 1 RAP Aprobado
Competencias Iniciadas Programa =
VAR TablaCompetencias =
    SUMMARIZE(
        dim_juicio_evaluativo,
        dim_competencia[id_competencia],
        "RAPsAprobados",
            CALCULATE(
                DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
                dim_juicio_evaluativo[juicio_evaluativo] <> "-"
            )
    )
RETURN
    COUNTROWS(
        FILTER(
            TablaCompetencias,
            [RAPsAprobados] > 0
        )
    )

// Competencias 100% Completadas en el Programa
Competencias Completadas Programa =
VAR TablaCompetencias =
    SUMMARIZE(
        dim_juicio_evaluativo,
        dim_competencia[id_competencia],
        "TotalRAPs",
            CALCULATE(
                DISTINCTCOUNT(dim_juicio_evaluativo[id_rap])
            ),
        "RAPsAprobados",
            CALCULATE(
                DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
                dim_juicio_evaluativo[juicio_evaluativo] <> "-"
            )
    )
RETURN
    COUNTROWS(
        FILTER(
            TablaCompetencias,
            [TotalRAPs] = [RAPsAprobados] && [TotalRAPs] > 0
        )
    )

// % de Competencias Completadas del Programa
% Competencias Completadas Programa =
DIVIDE(
    [Competencias Completadas Programa],
    [Total Competencias Programa],
    0
) * 100

// % Promedio de Avance en Competencias del Programa
% Promedio Avance Competencias Programa =
VAR TablaCompetencias =
    SUMMARIZE(
        dim_juicio_evaluativo,
        dim_competencia[id_competencia],
        "TotalRAPs",
            CALCULATE(
                DISTINCTCOUNT(dim_juicio_evaluativo[id_rap])
            ),
        "RAPsAprobados",
            CALCULATE(
                DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
                dim_juicio_evaluativo[juicio_evaluativo] <> "-"
            )
    )
VAR TablaConPorcentaje =
    ADDCOLUMNS(
        TablaCompetencias,
        "PorcentajeAvance",
        DIVIDE([RAPsAprobados], [TotalRAPs], 0)
    )
RETURN
    AVERAGEX(TablaConPorcentaje, [PorcentajeAvance]) * 100
```

### Medidas de Avance Promedio por Aprendiz en el Programa

```dax
// Promedio de RAPs Aprobados por Aprendiz en el Programa
Promedio RAPs Aprobados por Aprendiz =
VAR TablaAprendices =
    SUMMARIZE(
        dim_juicio_evaluativo,
        dim_aprendiz[id_aprendiz],
        "RAPsAprobados",
            CALCULATE(
                DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
                dim_juicio_evaluativo[juicio_evaluativo] <> "-"
            )
    )
RETURN
    AVERAGEX(TablaAprendices, [RAPsAprobados])

// Promedio de % de Avance por Aprendiz en el Programa
Promedio % Avance por Aprendiz =
VAR TablaAprendices =
    SUMMARIZE(
        dim_juicio_evaluativo,
        dim_aprendiz[id_aprendiz],
        "TotalRAPs",
            CALCULATE(
                DISTINCTCOUNT(dim_juicio_evaluativo[id_rap])
            ),
        "RAPsAprobados",
            CALCULATE(
                DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
                dim_juicio_evaluativo[juicio_evaluativo] <> "-"
            )
    )
VAR TablaConPorcentaje =
    ADDCOLUMNS(
        TablaAprendices,
        "PorcentajeAvance",
        DIVIDE([RAPsAprobados], [TotalRAPs], 0)
    )
RETURN
    AVERAGEX(TablaConPorcentaje, [PorcentajeAvance]) * 100

// Promedio de Competencias Completadas por Aprendiz
Promedio Competencias Completadas por Aprendiz =
VAR TablaAprendices =
    ADDCOLUMNS(
        VALUES(dim_aprendiz[id_aprendiz]),
        "CompetenciasCompletadas",
            VAR AprendizActual = dim_aprendiz[id_aprendiz]
            VAR TablaCompetencias =
                SUMMARIZE(
                    FILTER(dim_juicio_evaluativo, dim_juicio_evaluativo[id_aprendiz] = AprendizActual),
                    dim_competencia[id_competencia],
                    "TotalRAPs",
                        CALCULATE(
                            DISTINCTCOUNT(dim_juicio_evaluativo[id_rap])
                        ),
                    "RAPsAprobados",
                        CALCULATE(
                            DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
                            dim_juicio_evaluativo[juicio_evaluativo] <> "-"
                        )
                )
            RETURN
                COUNTROWS(
                    FILTER(
                        TablaCompetencias,
                        [TotalRAPs] = [RAPsAprobados] && [TotalRAPs] > 0
                    )
                )
    )
RETURN
    AVERAGEX(TablaAprendices, [CompetenciasCompletadas])
```

### 📊 Cómo usar estas medidas

**Para crear un reporte por programa:**

1. **Crea una tabla** con estos campos:
   - `denominacion_programa` (dim_programa)
   - `[Total Aprendices Programa]`
   - `[Total Competencias Programa]`
   - `[Total RAPs Programa]`
   - `[RAPs Aprobados Programa]`
   - `[% Avance RAPs Programa]`
   - `[Competencias Completadas Programa]`
   - `[% Competencias Completadas Programa]`
   - `[Promedio % Avance por Aprendiz]`

2. **Resultado esperado:**

| Programa | Aprendices | Competencias | RAPs | RAPs Aprobados | % RAPs | Comp. Completadas | % Comp. | Promedio % |
|----------|------------|--------------|------|----------------|--------|-------------------|---------|------------|
| Gestión Documental | 67 | 22 | 97 | 3,245 | 48.9% | 8 | 36.4% | 51.2% |
| Coordinación Logística | 42 | 24 | 91 | 2,187 | 57.1% | 12 | 50.0% | 58.3% |
| Gestión Empresarial | 31 | 16 | 92 | 1,654 | 58.0% | 7 | 43.8% | 55.7% |
| Programación Analítica | 14 | 14 | 52 | 468 | 64.1% | 5 | 35.7% | 62.5% |

**NOTA:** Los valores son ejemplos ilustrativos. Los números reales dependerán de tus datos.

---

### 🔍 MEDIDAS DE DIAGNÓSTICO (Para Verificar Filtros y Relaciones)

**IMPORTANTE**: Estas medidas ayudan a identificar problemas de filtrado cuando los valores no son correctos.

#### Paso 1: Crear estas medidas en Power BI

```dax
// TEST 1: Verificar aprendiz seleccionado
TEST Aprendiz Seleccionado =
SELECTEDVALUE(dim_aprendiz[nombre_completo], "NINGUNO")

// TEST 2: Verificar ID del aprendiz
TEST ID Aprendiz =
SELECTEDVALUE(dim_aprendiz[id_aprendiz], -1)

// TEST 3: Verificar cuántos aprendices están en el contexto
TEST Cantidad Aprendices =
COUNTROWS(VALUES(dim_aprendiz[id_aprendiz]))

// TEST 4: Verificar ID de programa del aprendiz
TEST Programa ID =
CALCULATE(
    SELECTEDVALUE(dim_programa[id_programa], -1)
)

// TEST 5: Verificar nombre del programa
TEST Programa Nombre =
CALCULATE(
    SELECTEDVALUE(dim_programa[denominacion_programa], "NINGUNO")
)

// TEST 6: Contar competencias SIN filtro
TEST Competencias Sin Filtro =
COUNTROWS(dim_competencia)

// TEST 7: Contar competencias CON CALCULATE
TEST Competencias Con Calculate =
CALCULATE(
    COUNTROWS(dim_competencia)
)

// TEST 8: Contar competencias del programa del aprendiz
TEST Competencias Programa =
VAR ProgramaAprendiz =
    CALCULATE(
        SELECTEDVALUE(dim_ficha[id_programa])
    )
RETURN
    CALCULATE(
        DISTINCTCOUNT(dim_competencia[id_competencia]),
        dim_competencia[id_programa] = ProgramaAprendiz
    )

// TEST 9: Verificar juicios del aprendiz
TEST Juicios Aprendiz =
COUNTROWS(dim_juicio_evaluativo)

// TEST 10: Competencias desde juicios
TEST Competencias Desde Juicios =
CALCULATE(
    DISTINCTCOUNT(dim_competencia[id_competencia]),
    dim_juicio_evaluativo
)
```

#### Paso 2: Cómo usar estas medidas de diagnóstico

1. **Crear un visual de Tarjetas (Cards)** en Power BI
2. **Agregar todas las medidas TEST** como tarjetas separadas
3. **Seleccionar UN solo aprendiz** en el segmentador
4. **Revisar los valores** que aparecen en cada tarjeta:

**Valores esperados cuando se selecciona un aprendiz:**

- `TEST Aprendiz Seleccionado`: Debe mostrar el nombre del aprendiz
- `TEST ID Aprendiz`: Debe mostrar un número (ej: 1, 2, 3...)
- `TEST Cantidad Aprendices`: Debe mostrar **1** (solo un aprendiz seleccionado)
- `TEST Programa Nombre`: Debe mostrar uno de:
  - "TECNOLOGIA EN GESTION DOCUMENTAL" (22 competencias)
  - "TECNOLOGIA EN COORDINACION DE PROCESOS LOGISTICOS" (24 competencias)
  - "TECNOLOGIA EN GESTION EMPRESARIAL" (16 competencias)
  - "TECNOLOGIA EN PROGRAMACION PARA LA ANALITICA DE DATOS" (14 competencias)
- `TEST Competencias Sin Filtro`: Mostrará 76 o más (todas las competencias)
- `TEST Competencias Con Calculate`: **Debe cambiar según el aprendiz**
- `TEST Competencias Programa`: **Debe mostrar 22, 24, 16 o 14** según el programa
- `TEST Competencias Desde Juicios`: **Debe mostrar 22, 24, 16 o 14** según el programa

**Si los valores no coinciden:**

| Síntoma | Causa Probable | Solución |
|---------|---------------|----------|
| TEST Cantidad Aprendices > 1 | El segmentador no está filtrando correctamente | Verificar que el segmentador está en modo "Selección única" |
| TEST Programa Nombre = "NINGUNO" | No hay relación entre dim_aprendiz y dim_programa | Revisar las relaciones en Vista de Modelo |
| TEST Competencias Programa = -1 o BLANK | La relación con dim_programa no funciona | Verificar la cadena: dim_aprendiz → dim_juicio_evaluativo → dim_ficha → dim_programa |
| TEST Competencias Desde Juicios = 76 | El filtro no se propaga por las relaciones | Verificar dirección de filtrado en las relaciones |

#### Paso 3: Reportar los resultados

Anota los valores de cada medida TEST cuando seleccionas un aprendiz de Gestión Documental:
- Debe tener **22 competencias**
- Si muestra 76, 91, o 126, hay un problema de relaciones o filtrado

### Competencias Completadas

```dax
// Competencias 100% Aprobadas
Competencias Completadas =
VAR TablaCompetencias =
    SUMMARIZE(
        dim_juicio_evaluativo,
        dim_aprendiz[id_aprendiz],
        dim_competencia[id_competencia],
        "TotalRAPs",
            CALCULATE(
                DISTINCTCOUNT(dim_resultado_aprendizaje[id_rap]),
                RELATEDTABLE(dim_resultado_aprendizaje)
            ),
        "RAPsAprobados",
            CALCULATE(
                COUNTROWS(dim_juicio_evaluativo),
                dim_juicio_evaluativo[juicio_evaluativo] = "APROBADO"
            )
    )
RETURN
    COUNTROWS(
        FILTER(
            TablaCompetencias,
            [TotalRAPs] = [RAPsAprobados] && [TotalRAPs] > 0
        )
    )

// % RAPs por Competencia
% Avance por Competencia =
VAR TotalRAPsCompetencia =
    CALCULATE(
        DISTINCTCOUNT(dim_resultado_aprendizaje[id_rap]),
        RELATEDTABLE(dim_resultado_aprendizaje)
    )
VAR RAPsAprobados =
    CALCULATE(
        COUNTROWS(dim_juicio_evaluativo),
        dim_juicio_evaluativo[juicio_evaluativo] = "APROBADO"
    )
RETURN
    DIVIDE(RAPsAprobados, TotalRAPsCompetencia, 0) * 100
```

---

## 5. Medidas de Rendimiento

### Por Ficha

```dax
// Avance Promedio por Ficha
Avance Ficha % =
VAR TotalRAPs =
    CALCULATE(
        DISTINCTCOUNT(dim_resultado_aprendizaje[id_rap]),
        RELATEDTABLE(dim_resultado_aprendizaje),
        RELATEDTABLE(dim_competencia),
        RELATEDTABLE(dim_ficha)
    )
VAR RAPsAprobados =
    CALCULATE(
        COUNTROWS(dim_juicio_evaluativo),
        dim_juicio_evaluativo[juicio_evaluativo] = "APROBADO"
    )
RETURN
    DIVIDE(RAPsAprobados, TotalRAPs, 0) * 100

// Mejor Ficha (por tasa de aprobación)
Mejor Ficha =
VAR TablaFichas =
    ADDCOLUMNS(
        SUMMARIZE(
            dim_juicio_evaluativo,
            dim_ficha[numero_ficha]
        ),
        "TasaAprobacion",
            DIVIDE(
                CALCULATE(
                    COUNTROWS(dim_juicio_evaluativo),
                    dim_juicio_evaluativo[juicio_evaluativo] = "APROBADO"
                ),
                COUNTROWS(dim_juicio_evaluativo),
                0
            )
    )
VAR MejorFicha =
    TOPN(1, TablaFichas, [TasaAprobacion], DESC)
RETURN
    CONCATENATEX(MejorFicha, dim_ficha[numero_ficha], ", ")
```

### Por Programa

```dax
// Aprendices por Programa
Aprendices por Programa =
CALCULATE(
    DISTINCTCOUNT(dim_juicio_evaluativo[id_aprendiz]),
    RELATEDTABLE(dim_ficha)
)

// Tasa Aprobación por Programa
Tasa Aprobación Programa % =
VAR AprobadosPrograma =
    CALCULATE(
        COUNTROWS(dim_juicio_evaluativo),
        dim_juicio_evaluativo[juicio_evaluativo] = "APROBADO",
        RELATEDTABLE(dim_ficha)
    )
VAR TotalPrograma =
    CALCULATE(
        COUNTROWS(dim_juicio_evaluativo),
        RELATEDTABLE(dim_ficha)
    )
RETURN
    DIVIDE(AprobadosPrograma, TotalPrograma, 0) * 100
```

---

## 6. Medidas de Instructores

### Desempeño de Instructores

```dax
// RAPs Aprobados por Instructor
RAPs Aprobados Instructor =
CALCULATE(
    COUNTROWS(dim_juicio_evaluativo),
    dim_juicio_evaluativo[juicio_evaluativo] = "APROBADO"
)

// Aprendices Atendidos por Instructor
Aprendices por Instructor =
DISTINCTCOUNT(dim_juicio_evaluativo[id_aprendiz])

// Tasa de Aprobación del Instructor
Tasa Aprobación Instructor % =
DIVIDE(
    CALCULATE(
        COUNTROWS(dim_juicio_evaluativo),
        dim_juicio_evaluativo[juicio_evaluativo] = "APROBADO"
    ),
    COUNTROWS(dim_juicio_evaluativo),
    0
) * 100

// Ranking del Instructor
Ranking Instructor =
RANKX(
    ALL(dim_instructor[nombre_instructor]),
    [RAPs Aprobados Instructor],
    ,
    DESC,
    DENSE
)

// Top 3 Instructores
Top 3 Instructores =
CONCATENATEX(
    TOPN(
        3,
        SUMMARIZE(
            dim_juicio_evaluativo,
            dim_instructor[nombre_instructor],
            "Aprobados", [RAPs Aprobados Instructor]
        ),
        [Aprobados],
        DESC
    ),
    dim_instructor[nombre_instructor],
    ", ",
    [Aprobados],
    DESC
)
```

---

## 7. Medidas de Tiempo

### Análisis Temporal

```dax
// Juicios Este Mes
Juicios Este Mes =
CALCULATE(
    COUNTROWS(dim_juicio_evaluativo),
    dim_fecha[mes] = MONTH(TODAY()),
    dim_fecha[anio] = YEAR(TODAY())
)

// Juicios Este Trimestre
Juicios Este Trimestre =
CALCULATE(
    COUNTROWS(dim_juicio_evaluativo),
    dim_fecha[trimestre] = QUARTER(TODAY()),
    dim_fecha[anio] = YEAR(TODAY())
)

// Crecimiento Mensual
Crecimiento Mensual % =
VAR MesActual = [Juicios Este Mes]
VAR MesAnterior =
    CALCULATE(
        COUNTROWS(dim_juicio_evaluativo),
        DATEADD(dim_fecha[fecha], -1, MONTH)
    )
RETURN
    DIVIDE(MesActual - MesAnterior, MesAnterior, 0) * 100

// Promedio Diario
Promedio Juicios Diarios =
AVERAGEX(
    VALUES(dim_fecha[fecha]),
    COUNTROWS(dim_juicio_evaluativo)
)

// Total Acumulado Año
Total Acumulado Año =
CALCULATE(
    COUNTROWS(dim_juicio_evaluativo),
    DATESYTD(dim_fecha[fecha])
)
```

---

## 8. Medidas Avanzadas

### Análisis de Cohortes

```dax
// Retención de Cohorte
Retención Cohorte % =
VAR AprendicesInicio =
    CALCULATE(
        DISTINCTCOUNT(dim_aprendiz[id_aprendiz]),
        dim_ficha[fecha_inicio] = EARLIER(dim_ficha[fecha_inicio])
    )
VAR AprendicesActuales =
    CALCULATE(
        DISTINCTCOUNT(dim_juicio_evaluativo[id_aprendiz]),
        dim_juicio_evaluativo[estado_aprendiz] = "EN FORMACION"
    )
RETURN
    DIVIDE(AprendicesActuales, AprendicesInicio, 0) * 100
```

### Predicciones y Tendencias

```dax
// Proyección Finalización
Proyección Finalización =
VAR AvanceActual = [Avance Promedio %]
VAR DiasTranscurridos =
    DATEDIFF(
        MIN(dim_ficha[fecha_inicio]),
        TODAY(),
        DAY
    )
VAR TasaDiaria = DIVIDE(AvanceActual, DiasTranscurridos, 0)
VAR DiasRestantes = DIVIDE(100 - AvanceActual, TasaDiaria, 0)
RETURN
    TODAY() + DiasRestantes

// Aprendices Probables de Desertar
Riesgo Deserción =
VAR AprendicesRiesgo =
    FILTER(
        SUMMARIZE(
            dim_juicio_evaluativo,
            dim_aprendiz[id_aprendiz],
            dim_aprendiz[nombre_completo]
        ),
        VAR Avance =
            DIVIDE(
                CALCULATE(
                    COUNTROWS(dim_juicio_evaluativo),
                    dim_juicio_evaluativo[juicio_evaluativo] = "APROBADO"
                ),
                COUNTROWS(dim_juicio_evaluativo),
                0
            )
        RETURN Avance < 0.3
    )
RETURN
    COUNTROWS(AprendicesRiesgo)
```

### Comparaciones

```dax
// Comparación con Promedio Nacional
vs Promedio Nacional =
[Tasa Aprobación %] - 75 // Asume 75% como promedio nacional

// Mejor que Promedio
🎯 Sobre Promedio =
IF([Tasa Aprobación %] > 75, "✓ Sí", "✗ No")

// Diferencia con Mejor Ficha
Diferencia con Líder =
VAR MejorTasa =
    MAXX(
        ALL(dim_ficha[numero_ficha]),
        [Tasa Aprobación %]
    )
RETURN
    [Tasa Aprobación %] - MejorTasa
```

---

## 9. Tablas Calculadas

### Tabla de Resumen de Aprendices

```dax
Resumen_Aprendices =
SUMMARIZE(
    dim_juicio_evaluativo,
    dim_aprendiz[id_aprendiz],
    dim_aprendiz[nombre_completo],
    dim_aprendiz[numero_documento],
    dim_ficha[numero_ficha],
    "Total RAPs", DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
    "RAPs Aprobados",
        CALCULATE(
            COUNTROWS(dim_juicio_evaluativo),
            dim_juicio_evaluativo[juicio_evaluativo] = "APROBADO"
        ),
    "RAPs Pendientes",
        CALCULATE(
            COUNTROWS(dim_juicio_evaluativo),
            dim_juicio_evaluativo[juicio_evaluativo] = "POR EVALUAR"
        ),
    "% Avance",
        DIVIDE(
            CALCULATE(
                COUNTROWS(dim_juicio_evaluativo),
                dim_juicio_evaluativo[juicio_evaluativo] = "APROBADO"
            ),
            DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
            0
        )
)
```

### Tabla de Calendario (si no usas dim_fecha)

```dax
Calendario =
VAR MinFecha = DATE(2024, 1, 1)
VAR MaxFecha = DATE(2026, 12, 31)
RETURN
    ADDCOLUMNS(
        CALENDAR(MinFecha, MaxFecha),
        "Año", YEAR([Date]),
        "Mes", MONTH([Date]),
        "Nombre Mes", FORMAT([Date], "MMMM"),
        "Trimestre", QUARTER([Date]),
        "Semestre", IF(MONTH([Date]) <= 6, 1, 2),
        "Día Semana", WEEKDAY([Date]),
        "Nombre Día", FORMAT([Date], "DDDD"),
        "Es Fin de Semana", IF(WEEKDAY([Date]) IN {1, 7}, "Sí", "No")
    )
```

---

## 📊 Ejemplos de Uso en Visuales

### KPI Card - Tasa de Aprobación

```dax
Medida: [Tasa Aprobación %]
Formato: Porcentaje con 1 decimal
Objetivo: 80%
Color: Verde si >= 80%, Rojo si < 70%
```

### Tabla - Top Aprendices

**Columnas:**
- `dim_aprendiz[nombre_completo]`
- `[Total RAPs]`
- `[RAPs Aprobados]`
- `[% Avance]`

**Filtro:**
- Top 10 por `[% Avance]` DESC

### Gráfico de Barras - Instructores

**Eje X:** `dim_instructor[nombre_instructor]`
**Eje Y:** `[RAPs Aprobados Instructor]`
**Ordenar:** Por valor descendente

### Gráfico de Líneas - Tendencia Temporal

**Eje X:** `dim_fecha[fecha]`
**Eje Y:** `[Total Juicios]`
**Línea adicional:** `[Total Acumulado Año]`

---

## 💡 Mejores Prácticas

### Optimización de Rendimiento

1. **Evita usar FILTER sobre tablas grandes**
   ```dax
   // ❌ Malo
   FILTER(dim_juicio_evaluativo, ...)

   // ✅ Bueno
   CALCULATE(..., dim_juicio_evaluativo[columna] = valor)
   ```

2. **Usa variables para cálculos repetidos**
   ```dax
   // ✅ Bueno
   VAR Total = COUNTROWS(...)
   RETURN DIVIDE(Aprobados, Total)
   ```

3. **Aprovecha las relaciones en lugar de LOOKUPVALUE**
   ```dax
   // ❌ Malo
   LOOKUPVALUE(dim_programa[nombre], ...)

   // ✅ Bueno
   RELATED(dim_programa[denominacion_programa])
   ```

### Nomenclatura

- Medidas básicas: `Total Aprendices`
- Porcentajes: `% En Formación`
- Tasas: `Tasa Aprobación %`
- Comparaciones: `vs Promedio`
- Indicadores: `🎯 Sobre Promedio`

---

## 🎯 Medidas Esenciales para Empezar

Si tienes que elegir solo 10 medidas, usa estas:

1. `[Total Aprendices]`
2. `[% En Formación]`
3. `[Tasa Aprobación %]`
4. `[Avance Promedio %]`
5. `[RAPs Aprobados]`
6. `[RAPs Pendientes]`
7. `[Aprendices en Riesgo]`
8. `[Total Instructores]`
9. `[Mejor Ficha]`
10. `[Crecimiento Mensual %]`

---

---

## 🔧 TROUBLESHOOTING: Si las Medidas no Muestran Valores

### Problema: Creé las medidas pero no aparecen valores en la tabla

#### ✅ CHECKLIST DE DIAGNÓSTICO

**1. Verificar que los datos fueron importados correctamente**

Crea esta medida temporal:
```dax
TEST Total Registros = COUNTROWS(dim_juicio_evaluativo)
```
- Si devuelve **0** o **BLANK**: No se importaron los datos → Revisa la conexión a MySQL
- Si devuelve un **número > 0**: Los datos están cargados correctamente ✓

---

**2. Verificar las RELACIONES en el Modelo de Datos**

Ve a **Vista de Modelo** en Power BI y verifica estas relaciones:

| Tabla Origen | Campo | Relación | Tabla Destino | Campo |
|--------------|-------|----------|---------------|-------|
| dim_juicio_evaluativo | id_aprendiz | → (∞:1) | dim_aprendiz | id_aprendiz |
| dim_juicio_evaluativo | id_ficha | → (∞:1) | dim_ficha | id_ficha |
| dim_juicio_evaluativo | id_rap | → (∞:1) | dim_resultado_aprendizaje | id_rap |
| dim_resultado_aprendizaje | id_competencia | → (∞:1) | dim_competencia | id_competencia |

**IMPORTANTE:**
- La cardinalidad debe ser **Muchos a Uno (∞:1)**
- La dirección del filtro debe ser **Unidireccional (→)** o **Ambas (↔)** si es necesario
- La relación debe estar **ACTIVA** (línea sólida, no punteada)

Para crear una relación:
1. Arrastra el campo `id_aprendiz` de `dim_juicio_evaluativo` hacia `id_aprendiz` de `dim_aprendiz`
2. Power BI detectará automáticamente la cardinalidad

---

**3. Verificar el Segmentador**

Crea esta medida de diagnóstico:
```dax
TEST ID Aprendiz = SELECTEDVALUE(dim_aprendiz[id_aprendiz], "No seleccionado")
```

Agrégala a una **Tarjeta** visual:
- Si muestra **"No seleccionado"**: El segmentador no está filtrando → Revisa el campo del segmentador
- Si muestra un **número**: El segmentador funciona correctamente ✓

**Configuración correcta del segmentador:**
- Campo: `dim_aprendiz[nombre_completo]` o `dim_aprendiz[numero_documento]`
- Tabla origen: **dim_aprendiz** (NO dim_juicio_evaluativo)

---

**4. Verificar que las Medidas están en la Tabla correcta**

Para la **TABLA** visual, debes usar:
- **Columnas de dimensión**: `dim_aprendiz[nombre_completo]`
- **Medidas calculadas**: `[RAPs Aprobados Aprendiz]`, `[% Avance Aprendiz]`

**❌ ERROR COMÚN:**
Si arrastras campos de `dim_juicio_evaluativo` directamente a la tabla, las medidas no funcionarán correctamente.

**✅ CORRECTO:**
Usa solo campos de `dim_aprendiz` y las medidas que creamos.

---

**5. Verificar Contexto de Filtro**

Crea esta medida para verificar cuántos registros hay después del filtro:
```dax
TEST Juicios del Aprendiz =
CALCULATE(
    COUNTROWS(dim_juicio_evaluativo)
)
```

Agrégala a tu tabla:
- Si devuelve **0**: La relación entre `dim_aprendiz` y `dim_juicio_evaluativo` no funciona
- Si devuelve **un número > 0**: Las relaciones funcionan ✓

---

### 🔍 MEDIDAS ALTERNATIVAS (Si las originales no funcionan)

#### Alternativa 1: Usar RELATED en lugar de CALCULATE

```dax
// Si "Número Ficha" no funciona, usa esta
Ficha Aprendiz V2 =
VAR AprendizID = SELECTEDVALUE(dim_aprendiz[id_aprendiz])
VAR FichaID =
    CALCULATE(
        VALUES(dim_juicio_evaluativo[id_ficha]),
        dim_aprendiz[id_aprendiz] = AprendizID
    )
RETURN
    CALCULATE(
        SELECTEDVALUE(dim_ficha[numero_ficha]),
        dim_ficha[id_ficha] = FichaID
    )
```

#### Alternativa 2: RAPs Aprobados sin DISTINCTCOUNT

```dax
// Si "RAPs Aprobados Aprendiz" no funciona, usa esta
RAPs Aprobados V2 =
VAR AprendizActual = SELECTEDVALUE(dim_aprendiz[id_aprendiz])
RETURN
    CALCULATE(
        COUNTROWS(
            DISTINCT(
                SELECTCOLUMNS(
                    FILTER(
                        dim_juicio_evaluativo,
                        dim_juicio_evaluativo[id_aprendiz] = AprendizActual &&
                        dim_juicio_evaluativo[juicio_evaluativo] = "APROBADO"
                    ),
                    "RAP", dim_juicio_evaluativo[id_rap]
                )
            )
        )
    )
```

---

### 🛠️ PASOS PARA SOLUCIONAR

#### Paso 1: Importa las tablas correctamente
```
En Power BI Desktop:
1. Obtener datos → MySQL
2. Selecciona estas tablas:
   - dim_aprendiz
   - dim_juicio_evaluativo
   - dim_ficha
   - dim_resultado_aprendizaje
   - dim_competencia
3. Clic en "Cargar"
```

#### Paso 2: Configura las Relaciones
```
En Vista de Modelo:
1. Arrastra dim_juicio_evaluativo[id_aprendiz] → dim_aprendiz[id_aprendiz]
2. Arrastra dim_juicio_evaluativo[id_ficha] → dim_ficha[id_ficha]
3. Arrastra dim_juicio_evaluativo[id_rap] → dim_resultado_aprendizaje[id_rap]
4. Verifica que todas las líneas sean SÓLIDAS (no punteadas)
```

#### Paso 3: Crea las Medidas de Diagnóstico
```
1. Crea: TEST Total Registros
2. Crea: TEST ID Aprendiz
3. Crea: TEST Juicios del Aprendiz
4. Agrega las tres a una tabla
5. Selecciona un aprendiz en el segmentador
6. Verifica que los valores cambien
```

#### Paso 4: Si todo funciona, crea las medidas finales
```
1. Total RAPs Aprendiz
2. RAPs Aprobados Aprendiz
3. RAPs Faltantes Aprendiz
4. % Avance Aprendiz
5. Número Ficha
```

---

### 📊 CONFIGURACIÓN FINAL DE LA TABLA

**Segmentador:**
- Campo: `dim_aprendiz[nombre_completo]`

**Tabla Visual:**
| Columna | Campo/Medida | Tipo |
|---------|--------------|------|
| Nombre | `dim_aprendiz[nombre_completo]` | Campo |
| Ficha | `[Número Ficha]` | Medida |
| RAPs Aprobados | `[RAPs Aprobados Aprendiz]` | Medida |
| RAPs Faltantes | `[RAPs Faltantes Aprendiz]` | Medida |
| % Avance | `[% Avance Aprendiz]` | Medida |

---

### ⚠️ ERRORES COMUNES

**Error 1:** "Cannot find table 'dim_aprendiz'"
- **Solución:** Importa la tabla `dim_aprendiz` desde MySQL

**Error 2:** "A circular dependency was detected"
- **Solución:** Elimina relaciones bidireccionales innecesarias

**Error 3:** Las medidas muestran el mismo valor para todos los aprendices
- **Solución:** Verifica que la relación `dim_juicio_evaluativo → dim_aprendiz` esté configurada

**Error 4:** La medida "Número Ficha" muestra BLANK
- **Solución:** Usa la medida alternativa `Ficha Aprendiz` o verifica la relación con `dim_ficha`

---

**Última actualización:** 2025-12-10
**Versión:** 1.1
**Compatible con:** Modelo dimensional completo
