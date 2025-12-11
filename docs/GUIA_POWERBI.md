# Guía Paso a Paso: Crear Reporte de RAPs por Aprendiz en Power BI

**Fecha:** 2025-12-10
**Objetivo:** Crear un reporte que muestre RAPs aprobados/pendientes por aprendiz con segmentador

---

## 📋 Índice

1. [Conectar Power BI a MySQL](#paso-1-conectar-power-bi-a-mysql)
2. [Importar las Tablas Necesarias](#paso-2-importar-las-tablas-necesarias)
3. [Configurar las Relaciones](#paso-3-configurar-las-relaciones)
4. [Crear las Medidas DAX](#paso-4-crear-las-medidas-dax)
5. [Crear el Reporte](#paso-5-crear-el-reporte)
6. [Solución de Problemas](#solución-de-problemas)

---

## Paso 1: Conectar Power BI a MySQL

### 1.1 Abrir Power BI Desktop

- Abre **Power BI Desktop**
- Si es un archivo nuevo, verás la pantalla de inicio

### 1.2 Conectar a MySQL

1. Click en **Obtener datos** (Get data)
2. Busca **"MySQL database"**
3. Click en **Conectar**

### 1.3 Configurar la Conexión

Ingresa los siguientes datos:

```
Servidor: localhost
Base de datos: juicios_evaluativos
```

Click en **Aceptar**

### 1.4 Autenticación

- Selecciona **Base de datos** en el panel izquierdo
- Usuario: `root`
- Contraseña: `[tu contraseña de MySQL]`
- Click en **Conectar**

---

## Paso 2: Importar las Tablas Necesarias

### 2.1 Seleccionar Tablas

En el navegador que aparece, marca las siguientes tablas:

- ☑️ `dim_aprendiz`
- ☑️ `dim_juicio_evaluativo`
- ☑️ `dim_ficha`
- ☑️ `dim_resultado_aprendizaje`
- ☑️ `dim_competencia`
- ☑️ `dim_programa`

**NO selecciones vistas** (como `vw_estado_aprendiz_competencia`) ya que están vacías.

### 2.2 Cargar Datos

- Click en **Cargar** (Load) en la parte inferior
- Espera a que se complete la carga (puede tomar 1-2 minutos)

---

## Paso 3: Configurar las Relaciones

### 3.1 Ir a Vista de Modelo

- Click en el ícono **Vista de modelo** (Model view) en el panel izquierdo
  - Es el tercer ícono, parece tres tablas conectadas

### 3.2 Verificar Relaciones Automáticas

Power BI puede haber creado algunas relaciones automáticamente. Verifica que existan estas relaciones:

| De (Muchos) | Campo | Hacia (Uno) | Campo |
|-------------|-------|-------------|-------|
| dim_juicio_evaluativo | id_aprendiz | dim_aprendiz | id_aprendiz |
| dim_juicio_evaluativo | id_ficha | dim_ficha | id_ficha |
| dim_juicio_evaluativo | id_rap | dim_resultado_aprendizaje | id_rap |

### 3.3 Crear Relaciones Manualmente (si no existen)

Si alguna relación NO existe:

1. **Arrastra** el campo de la tabla de origen hacia el campo de la tabla destino
   - Ejemplo: Arrastra `dim_juicio_evaluativo[id_aprendiz]` hacia `dim_aprendiz[id_aprendiz]`

2. Verifica la configuración:
   - **Cardinalidad:** Muchos a uno (∞:1)
   - **Dirección del filtro cruzado:** Ambas (o Unidireccional)
   - **Hacer activa esta relación:** ☑️ Activado

3. Click en **Aceptar**

### 3.4 Verificación Visual

Las relaciones deben verse como **líneas sólidas** (no punteadas) conectando las tablas.

---

## Paso 4: Crear las Medidas DAX

### 4.1 Ir a Vista de Datos o Reporte

- Click en el ícono **Vista de reporte** (Report view)

### 4.2 Crear Nueva Medida

1. Click derecho en cualquier tabla del panel **Campos** (recomiendo `dim_aprendiz`)
2. Selecciona **Nueva medida** (New measure)

### 4.3 Medidas a Crear

Copia y pega cada una de estas medidas **exactamente como están**:

#### Medida 1: Total RAPs Aprendiz

```dax
Total RAPs Aprendiz =
CALCULATE(
    DISTINCTCOUNT(dim_juicio_evaluativo[id_rap])
)
```

Presiona **Enter** para confirmar.

#### Medida 2: RAPs Aprobados Aprendiz

```dax
RAPs Aprobados Aprendiz =
CALCULATE(
    DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
    dim_juicio_evaluativo[juicio_evaluativo] <> "-"
)
```

**IMPORTANTE:** El símbolo `<>` significa "diferente de". Un RAP está aprobado si NO tiene el valor "-" (guión).

#### Medida 3: RAPs Pendientes Aprendiz

```dax
RAPs Pendientes Aprendiz =
CALCULATE(
    DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
    dim_juicio_evaluativo[juicio_evaluativo] = "-"
)
```

#### Medida 4: % Avance Aprendiz

```dax
% Avance Aprendiz =
DIVIDE(
    [RAPs Aprobados Aprendiz],
    [Total RAPs Aprendiz],
    0
) * 100
```

#### Medida 5: Número Ficha

```dax
mero Ficha =
SELECTEDVALUE(dim_ficha[numero_ficha], "Sin Ficha")
```

### 4.4 Formatear las Medidas

#### Para "% Avance Aprendiz":
1. Selecciona la medida en el panel Campos
2. En la cinta superior, click en **Formato** → **Porcentaje**
3. Ajusta decimales a 1

#### Para las demás medidas:
- Deja el formato por defecto (Número entero)

---

## Paso 5: Crear el Reporte

### 5.1 Crear el Segmentador

1. Click en un área vacía del lienzo
2. En el panel **Visualizaciones**, selecciona **Segmentador** (Slicer)
3. Arrastra el campo `dim_aprendiz[nombre_completo]` al segmentador

**Configurar el segmentador:**
- Click en el segmentador → Formato → Estilo: **Lista vertical**
- Activar **Búsqueda** para poder buscar aprendices rápidamente

### 5.2 Crear la Tabla

1. Click en un área vacía del lienzo
2. En el panel **Visualizaciones**, selecciona **Tabla** (Table)

3. Arrastra los siguientes campos/medidas a la tabla **en este orden**:

| Orden | Campo/Medida | Origen |
|-------|--------------|--------|
| 1 | `nombre_completo` | dim_aprendiz |
| 2 | `[Número Ficha]` | Medida |
| 3 | `[RAPs Aprobados Aprendiz]` | Medida |
| 4 | `[RAPs Pendientes Aprendiz]` | Medida |
| 5 | `[Total RAPs Aprendiz]` | Medida |
| 6 | `[% Avance Aprendiz]` | Medida |

### 5.3 Formatear la Tabla

**Cambiar nombres de columna:**
1. Click derecho en la columna → **Cambiar nombre**
2. Renombra según tus preferencias:
   - `nombre_completo` → "Aprendiz"
   - `Número Ficha` → "Ficha"
   - `RAPs Aprobados Aprendiz` → "Aprobados"
   - `RAPs Pendientes Aprendiz` → "Pendientes"
   - etc.

**Ajustar formato:**
- Click en la tabla → Panel de formato
- Estilo de tabla: **Alternar filas**
- Tamaño de texto: **12pt** o ajustar según necesidad

### 5.4 Agregar Título

1. Click en **Cuadro de texto** en la cinta
2. Escribe: **"Reporte de RAPs por Aprendiz"**
3. Formato: Negrita, tamaño 20pt

---

## Paso 6: Probar el Reporte

### 6.1 Seleccionar un Aprendiz

1. Click en el segmentador
2. Busca o selecciona un aprendiz, por ejemplo: **"ORLEIDIS JULIA MARTINEZ DIAZ"**

### 6.2 Verificar Resultados

La tabla debe mostrar:

| Aprendiz | Ficha | Aprobados | Pendientes | Total | % Avance |
|----------|-------|-----------|------------|-------|----------|
| ORLEIDIS JULIA MARTINEZ DIAZ | 2827328 | 51 | 46 | 97 | 52.6% |

*Los números exactos dependerán de tus datos reales*

### 6.3 Verificación de Funcionamiento

✅ **Funciona correctamente si:**
- Al seleccionar diferentes aprendices, los números cambian
- La suma de Aprobados + Pendientes = Total
- El % Avance está entre 0% y 100%

❌ **Hay un problema si:**
- Todos los aprendices muestran los mismos números
- Los valores están en blanco
- El % Avance es mayor a 100%

---

## Solución de Problemas

### Problema 1: Las medidas muestran valores en blanco

**Causa:** Las relaciones no están configuradas correctamente

**Solución:**
1. Ve a Vista de modelo
2. Verifica que existan las 3 relaciones principales
3. Verifica que las líneas sean **sólidas** (no punteadas)

### Problema 2: Todos los aprendices muestran el mismo valor

**Causa:** El segmentador no está filtrando correctamente

**Solución:**
1. Elimina el segmentador
2. Créalo de nuevo usando `dim_aprendiz[nombre_completo]`
3. Verifica que el segmentador esté sobre `dim_aprendiz`, NO sobre `dim_juicio_evaluativo`

### Problema 3: "Número Ficha" muestra "Sin Ficha"

**Causa:** La relación entre `dim_juicio_evaluativo` y `dim_ficha` no existe

**Solución:**
1. Ve a Vista de modelo
2. Arrastra `dim_juicio_evaluativo[id_ficha]` → `dim_ficha[id_ficha]`
3. Verifica que la relación esté activa

### Problema 4: Los RAPs Aprobados son 0 para todos

**Causa:** El valor del campo `juicio_evaluativo` no coincide con el filtro

**Solución:**
Verifica que la medida sea:
```dax
RAPs Aprobados Aprendiz =
CALCULATE(
    DISTINCTCOUNT(dim_juicio_evaluativo[id_rap]),
    dim_juicio_evaluativo[juicio_evaluativo] <> "-"
)
```

El símbolo `<>` significa "diferente de" y debe estar exactamente así.

### Problema 5: Error al crear la medida

**Causa:** Error de sintaxis en el código DAX

**Solución:**
- Copia la medida EXACTAMENTE como está en esta guía
- No cambies comillas, espacios ni paréntesis
- Verifica que el nombre del campo sea exacto (respeta mayúsculas/minúsculas)

---

## Medidas Adicionales (Opcionales)

### Mostrar el Instructor que Aprobó

Si quieres ver QUÉ instructor aprobó los RAPs:

```dax
Instructor Aprobador =
CONCATENATEX(
    FILTER(
        dim_juicio_evaluativo,
        dim_juicio_evaluativo[juicio_evaluativo] <> "-"
    ),
    dim_juicio_evaluativo[juicio_evaluativo],
    ", ",
    dim_juicio_evaluativo[juicio_evaluativo],
    ASC
)
```

Esta medida listará los nombres de los instructores que aprobaron RAPs para ese aprendiz.

### Contar Cuántos Instructores Diferentes

```dax
Total Instructores =
CALCULATE(
    DISTINCTCOUNT(dim_juicio_evaluativo[juicio_evaluativo]),
    dim_juicio_evaluativo[juicio_evaluativo] <> "-"
)
```

---

## Exportar y Compartir

### Guardar el Archivo

1. **Archivo** → **Guardar como**
2. Nombre sugerido: `Reporte_RAPs_Aprendices.pbix`
3. Guarda en una ubicación segura

### Actualizar Datos

Para actualizar con nuevos datos de MySQL:

1. En la cinta superior, click en **Actualizar** (Refresh)
2. Power BI volverá a cargar los datos desde MySQL

---

## Resultado Final Esperado

Tu reporte debe verse así:

```
╔═══════════════════════════════════════════════════════════════╗
║  Reporte de RAPs por Aprendiz                                 ║
╠═══════════════════════════════════════════════════════════════╣
║                                                               ║
║  [Segmentador de Aprendices]                                 ║
║  🔍 Buscar aprendiz...                                       ║
║  ☑️ ORLEIDIS JULIA MARTINEZ DIAZ                             ║
║  ☐ ANA ISABEL GUARDO VILLADIEGO                              ║
║  ☐ MARY PAZ VILLA AMADOR                                     ║
║  ...                                                          ║
║                                                               ║
║  ┌──────────────────────────────────────────────────────────┐║
║  │ Aprendiz              │ Ficha   │ Apr │ Pend │ Total │ % │║
║  ├──────────────────────────────────────────────────────────┤║
║  │ ORLEIDIS JULIA...     │ 2827328 │ 51  │ 46   │ 97    │53%│║
║  └──────────────────────────────────────────────────────────┘║
╚═══════════════════════════════════════════════════════════════╝
```

---

## BONUS: Reporte de Competencias por Aprendiz

### Paso 7: Crear Medidas para Competencias

Además de los RAPs, puedes crear un reporte que muestre las **competencias** del aprendiz.

#### 7.1 Crear las Medidas de Competencias

Crea estas medidas adicionales:

**✅ VERSIÓN CORREGIDA:** Después de diagnosticar el problema, se identificó que la relación `dim_aprendiz → dim_ficha → dim_programa` no funciona correctamente. La solución es calcular desde `dim_juicio_evaluativo` sin usar `KEEPFILTERS()`.

```dax
Total Competencias Aprendiz =
CALCULATE(
    DISTINCTCOUNT(dim_competencia[id_competencia])
)
```

```dax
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
```

```dax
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
```

```dax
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
```

```dax
% Competencias Completadas =
DIVIDE(
    [Competencias Completadas Aprendiz],
    [Total Competencias Aprendiz],
    0
) * 100
```

```dax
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

#### 7.2 Crear Tabla de Competencias

1. Crea una nueva **Tabla** visual
2. Arrastra estos campos:

| Campo/Medida | Origen |
|--------------|--------|
| `nombre_completo` | dim_aprendiz |
| `[Total Competencias Aprendiz]` | Medida |
| `[Competencias Completadas Aprendiz]` | Medida |
| `[Competencias en Progreso Aprendiz]` | Medida |
| `[Competencias Sin Iniciar Aprendiz]` | Medida |
| `[% Competencias Completadas]` | Medida |

#### 7.3 Resultado Esperado

**Ejemplo para un aprendiz de Programación para Analítica de Datos:**

| Aprendiz | Total | Completadas | En Progreso | Sin Iniciar | % Completadas |
|----------|-------|-------------|-------------|-------------|---------------|
| ALDEBARAN ANTONIO... | 14 | 2 | 10 | 2 | 14.3% |

**Interpretación:**
- **Total:** 14 competencias asignadas al programa (Programación para Analítica de Datos)
- **Completadas:** 2 competencias tienen TODOS sus RAPs aprobados
- **En Progreso:** 10 competencias tienen al menos 1 RAP aprobado pero no todos
- **Sin Iniciar:** 2 competencias no tienen ningún RAP aprobado
- **% Completadas:** 14.3% de las competencias están al 100%

**NOTA:** El número total de competencias varía según el programa:
- **Gestión Documental:** 22 competencias, 97 RAPs
- **Coordinación de Procesos Logísticos:** 24 competencias, 91 RAPs
- **Gestión Empresarial:** 16 competencias, 92 RAPs
- **Programación para Analítica de Datos:** 14 competencias, 52 RAPs

**✅ CORRECCIÓN APLICADA:** Ahora la medida `Total Competencias Aprendiz` muestra correctamente 14 (no 76, 91 o 126) porque calcula desde `dim_juicio_evaluativo` en lugar de intentar filtrar desde `dim_programa`.

---

## Paso 8: Crear Reporte Combinado (RAPs + Competencias)

### 8.1 Layout Recomendado

Crea un dashboard que muestre ambos niveles de detalle:

```
╔══════════════════════════════════════════════════════════════════╗
║  Dashboard de Avance por Aprendiz                                ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  [Segmentador de Aprendices]                                    ║
║  🔍 Buscar aprendiz...                                          ║
║                                                                  ║
║  ┌─────────────────────────────────────────────────────────────┐║
║  │ RESUMEN DE RAPs                                             │║
║  ├─────────────────────────────────────────────────────────────┤║
║  │ Aprobados: 51  │ Pendientes: 46  │ Total: 97  │ Avance: 53%││
║  └─────────────────────────────────────────────────────────────┘║
║                                                                  ║
║  ┌─────────────────────────────────────────────────────────────┐║
║  │ RESUMEN DE COMPETENCIAS                                     │║
║  ├─────────────────────────────────────────────────────────────┤║
║  │ Completadas: 3 │ En Progreso: 8 │ Sin Iniciar: 4 │ Total:15││
║  │ % Completadas: 20%  │ % Promedio Avance: 52.6%             │║
║  └─────────────────────────────────────────────────────────────┘║
║                                                                  ║
║  ┌─────────────────────────────────────────────────────────────┐║
║  │ DETALLE POR COMPETENCIA                                     │║
║  ├─────────────────────────────────────────────────────────────┤║
║  │ [Tabla con cada competencia y su % de avance]              │║
║  └─────────────────────────────────────────────────────────────┘║
╚══════════════════════════════════════════════════════════════════╝
```

### 8.2 Visuales Recomendados

1. **Tarjetas (Cards)** para métricas principales:
   - RAPs Aprobados
   - RAPs Pendientes
   - % Avance Aprendiz
   - Competencias Completadas
   - % Competencias Completadas

2. **Gráfico de Anillos (Donut Chart)** para distribución de competencias:
   - Completadas (verde)
   - En Progreso (amarillo)
   - Sin Iniciar (rojo)

3. **Tabla Detallada** mostrando cada competencia con su avance

4. **Gráfico de Barras** mostrando % de avance por competencia

---

## Paso 9: 🔍 DIAGNÓSTICO DE PROBLEMAS (Si los valores no son correctos)

Si estás viendo valores incorrectos como **76, 91, o 126 competencias** en lugar de 22, 24, 16, o 14, necesitas diagnosticar el problema.

### 9.1 Crear Medidas de Diagnóstico

Ve a la sección **"Medidas de Diagnóstico"** en el archivo [MEDIDAS_DAX.md](MEDIDAS_DAX.md#-medidas-de-diagnóstico-para-verificar-filtros-y-relaciones) y crea las 10 medidas TEST.

### 9.2 Crear Panel de Diagnóstico

1. **Crea una nueva página** en tu reporte (nómbrala "Diagnóstico")
2. **Agrega el segmentador de Aprendiz** (el mismo que en la página principal)
3. **Crea 10 Tarjetas** (Cards), una para cada medida TEST:
   - TEST Aprendiz Seleccionado
   - TEST ID Aprendiz
   - TEST Cantidad Aprendices
   - TEST Programa ID
   - TEST Programa Nombre
   - TEST Competencias Sin Filtro
   - TEST Competencias Con Calculate
   - TEST Competencias Programa
   - TEST Juicios Aprendiz
   - TEST Competencias Desde Juicios

### 9.3 Verificar los Valores

1. **Selecciona UN solo aprendiz** en el segmentador
2. **Anota los valores** de cada tarjeta
3. **Compara con los valores esperados:**

**Para un aprendiz de Gestión Documental:**
- ✅ TEST Programa Nombre = "TECNOLOGIA EN GESTION DOCUMENTAL"
- ✅ TEST Cantidad Aprendices = 1
- ✅ TEST Competencias Programa = **22**
- ✅ TEST Competencias Desde Juicios = **22**

**Para un aprendiz de Coordinación de Procesos Logísticos:**
- ✅ TEST Programa Nombre = "TECNOLOGIA EN COORDINACION DE PROCESOS LOGISTICOS"
- ✅ TEST Cantidad Aprendices = 1
- ✅ TEST Competencias Programa = **24**
- ✅ TEST Competencias Desde Juicios = **24**

### 9.4 Identificar el Problema

| Si TEST Cantidad Aprendices > 1 | **Problema:** El segmentador permite selección múltiple<br>**Solución:** Click derecho en el segmentador → Formato → Controles de selección → Selección: Único |
|----------------------------------|--------------------------------|
| Si TEST Programa Nombre = "NINGUNO" | **Problema:** No hay relación entre tablas<br>**Solución:** Ir a Vista de Modelo → Verificar relaciones:<br>- dim_aprendiz → dim_juicio_evaluativo (id_aprendiz)<br>- dim_juicio_evaluativo → dim_ficha (id_ficha)<br>- dim_ficha → dim_programa (id_programa) |
| Si TEST Competencias Programa ≠ 22/24/16/14 | **Problema:** La relación no filtra correctamente<br>**Solución:** Revisar dirección de filtrado en las relaciones (debe ser bidireccional o de uno a muchos correctamente configurado) |
| Si TEST Competencias Sin Filtro = TEST Competencias Con Calculate | **Problema:** CALCULATE no está aplicando filtros<br>**Solución:** Las relaciones están rotas, recrearlas desde Vista de Modelo |

### 9.5 Solución Común: Verificar Relaciones en Power BI

1. Ve a **Vista de Modelo** (ícono de tres tablas conectadas en el panel izquierdo)
2. Verifica que existan estas relaciones:

```
dim_aprendiz[id_aprendiz] ──1──→──*── dim_juicio_evaluativo[id_aprendiz]
dim_ficha[id_ficha] ──1──→──*── dim_juicio_evaluativo[id_ficha]
dim_programa[id_programa] ──1──→──*── dim_ficha[id_programa]
dim_competencia[id_programa] ──*──←──1── dim_programa[id_programa]
dim_resultado_aprendizaje[id_rap] ──1──→──*── dim_juicio_evaluativo[id_rap]
dim_competencia[id_competencia] ──1──→──*── dim_resultado_aprendizaje[id_competencia]
```

3. **Verifica la dirección del filtro:**
   - Click en cada línea de relación
   - En el panel de propiedades, asegúrate que "Dirección del filtro cruzado" esté en **"Ambas"** o la dirección correcta

4. **Si falta alguna relación:**
   - Arrastra el campo de una tabla al campo correspondiente en la otra tabla
   - Power BI creará la relación automáticamente

---

## Paso 10: Crear Tabla Detallada por Competencia

Para ver el detalle de cada competencia:

### 10.1 Crear Tabla

1. Crea una nueva **Tabla** visual
2. Arrastra estos campos:

| Campo/Medida | Origen |
|--------------|--------|
| `codigo_competencia` | dim_competencia |
| `nombre_competencia` | dim_competencia |
| `[Total RAPs Aprendiz]` | Medida |
| `[RAPs Aprobados Aprendiz]` | Medida |
| `[RAPs Pendientes Aprendiz]` | Medida |
| `[% Avance Aprendiz]` | Medida |

### 10.2 Resultado Esperado

| Código | Competencia | Total RAPs | Aprobados | Pendientes | % Avance |
|--------|-------------|------------|-----------|------------|----------|
| 220501001 | Contabilizar operaciones... | 8 | 8 | 0 | 100% |
| 220501002 | Procesar información... | 6 | 4 | 2 | 66.7% |
| 220501003 | Preparar y presentar... | 5 | 0 | 5 | 0% |

### 10.3 Formato Condicional

Aplica formato condicional a la columna **% Avance**:

1. Click en la columna → Formato condicional
2. Color de fondo:
   - **Verde** para valores >= 80%
   - **Amarillo** para valores entre 40% y 79%
   - **Rojo** para valores < 40%

---

## Recursos Adicionales

- **Medidas DAX completas:** Ver archivo `docs/MEDIDAS_DAX.md`
- **Troubleshooting avanzado:** Ver archivo `docs/MEDIDAS_DAX.md` (sección Troubleshooting)
- **Modelo de datos:** Ver archivo `database/modelo_base_datos_mysql.sql`

---

**Última actualización:** 2025-12-10
**Versión:** 2.0 - Incluye medidas de RAPs y Competencias
**Autor:** Sistema de Análisis de Juicios Evaluativos SENA
