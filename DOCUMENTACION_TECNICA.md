# Documentación Técnica - Normalización y Base de Datos

## 📋 Índice

1. [Resumen Ejecutivo](#resumen-ejecutivo)
2. [Flujo del Proceso](#flujo-del-proceso)
3. [Decisiones Técnicas](#decisiones-técnicas)
4. [Problemas y Soluciones](#problemas-y-soluciones)
5. [Estructura de Archivos](#estructura-de-archivos)

---

## 🎯 Resumen Ejecutivo

Proceso ETL para normalizar datos de clientes y ventas, corrigiendo codificación, normalizando formatos y estructurando la información en una base de datos relacional SQL Server.

**Objetivos Alcanzados:**
- ✅ Corrección de codificación de caracteres especiales (UTF-8)
- ✅ Normalización de datos (fechas, números, texto)
- ✅ Eliminación de redundancia mediante normalización relacional
- ✅ Creación de esquema de base de datos con relaciones e índices
- ✅ Preservación de datos originales para auditoría

---

## 🔄 Flujo del Proceso

### Paso 1: Normalización de Clientes (`normalizar_datos.py`)

1. Lectura del CSV con múltiples codificaciones (UTF-8, Latin-1, CP1252)
2. Limpieza de texto (espacios, caracteres especiales)
3. Normalización de fechas a formato ISO (YYYY-MM-DD)
4. Extracción de ciudades y segmentos únicos a tablas separadas
5. Generación de IDs de referencia
6. Guardado en `cleanData/` con UTF-8 BOM

### Paso 2: Normalización de Ventas (`normalizar_ventas.py`)

1. Lectura del CSV con múltiples codificaciones
2. Normalización de números (elimina comas, maneja N/A)
3. Normalización de fechas
4. Extracción de canales y monedas únicos a tablas separadas
5. Generación de IDs de referencia
6. Guardado en `cleanData/` con UTF-8 BOM

### Paso 3: Generación del Esquema SQL (`crear_base_datos.py`)

1. Lectura de archivos CSV normalizados
2. Generación de DDL para tablas RAW (datos originales)
3. Generación de DDL para tablas normalizadas (maestras + negocio)
4. Definición de claves primarias y foráneas
5. Creación de índices en claves foráneas
6. Generación de INSERT statements
7. Guardado del script SQL completo

### Paso 4: Ejecución en SQL Server

1. Creación de base de datos `PruebaTecnicaDNI`
2. Creación de tablas RAW y normalizadas
3. Inserción de datos RAW desde archivos originales
4. Inserción de datos normalizados desde `cleanData/`

**Resultado:** Base de datos SQL Server completa con datos normalizados y relaciones establecidas.

---

## 🔧 Decisiones Técnicas

### 1. Normalización Relacional
**Decisión:** Separar entidades repetidas (ciudades, segmentos, canales, monedas) en tablas independientes.

**Razón:** Reduce redundancia, garantiza integridad referencial, facilita mantenimiento y mejora rendimiento.

### 2. Manejo de Codificación
**Decisión:** Múltiples intentos de codificación con fallback (UTF-8 → Latin-1 → CP1252 → ISO-8859-1).

**Razón:** Los archivos CSV pueden venir con diferentes codificaciones. Salida en UTF-8 BOM para compatibilidad con Excel.

### 3. Normalización de Fechas
**Decisión:** Parser flexible que acepta múltiples formatos (YYYY-MM-DD, DD/MM/YYYY, MM/DD/YYYY, etc.).

**Razón:** Los datos pueden tener fechas en diferentes formatos según el sistema origen. Salida normalizada a ISO (YYYY-MM-DD).

### 4. Normalización de Números
**Decisión:** Limpieza de formato (elimina comas, espacios) y manejo de valores especiales (N/A → NULL).

**Razón:** Números pueden venir formateados como texto. Necesario para cálculos precisos.

### 5. Tablas RAW vs Normalizadas
**Decisión:** Mantener ambas capas de datos.

**Razón:** 
- **RAW:** Auditoría, depuración, reprocesamiento, cumplimiento legal
- **Normalizadas:** Consultas y análisis optimizados

### 6. Tipos de Datos SQL Server
- `NVARCHAR`: Soporte Unicode completo para caracteres especiales
- `DECIMAL(18,2)`: Precisión exacta para valores monetarios
- `DATE`: Solo fecha, sin hora
- `DATETIME`: Timestamps de auditoría
- `INT`: IDs para claves primarias

### 7. Claves Primarias y Foráneas
- **Tablas maestras:** IDs auto-incrementales (IDENTITY)
- **Tablas de negocio:** IDs preservados del CSV original
- **Foreign Keys:** Integridad referencial entre todas las tablas

### 8. Índices
Índices creados en todas las claves foráneas y campos de búsqueda frecuente (fecha en ventas) para optimizar JOINs y consultas.

---

## 🐛 Problemas y Soluciones

### Problema 1: Caracteres Especiales Mal Codificados
**Síntoma:** "Raúl Pérez" → "RaÃ°LPA@rez"  
**Solución:** Lectura con múltiples codificaciones y escritura con UTF-8 BOM.

### Problema 2: Fechas en Múltiples Formatos
**Síntoma:** Fechas en formatos diferentes (2024-11-23, 11/23/2024, 23-11-2024)  
**Solución:** Parser flexible que intenta múltiples formatos y normaliza a ISO.

### Problema 3: Valores Nulos y Vacíos
**Síntoma:** Campos vacíos, valores "N/A", espacios en blanco  
**Solución:** Validación de campos requeridos, valores por defecto, limpieza de espacios.

### Problema 4: Números con Formato de Texto
**Síntoma:** "1,403.70" como texto, "N/A" en campos numéricos  
**Solución:** Limpieza de comas/espacios, manejo de valores especiales, validación de tipos.

### Problema 5: Redundancia de Datos
**Síntoma:** "La Romana" repetida 50+ veces, archivos muy grandes  
**Solución:** Normalización relacional con tablas maestras, reducción ~80% de redundancia.

---

## 🧪 Comandos para Probar

### 1. Normalizar Datos de Clientes
```bash
python normalizar_datos.py
```
**Resultado:** Genera archivos:
- `ciudades.csv`
- `segmentos.csv`
- `clientes_normalizados.csv`
- `clientes_normalizados_completo.csv`

### 2. Normalizar Datos de Ventas
```bash
python normalizar_ventas.py
```
**Resultado:** Genera archivos:
- `canales.csv`
- `monedas.csv`
- `ventas_normalizadas.csv`
- `ventas_normalizadas_completo.csv`

### 3. Generar Script SQL
```bash
python crear_base_datos.py
```
**Resultado:** Genera `crear_base_datos.sql` con todo el código SQL necesario.

### 4. Ejecutar en SQL Server
1. Abrir SQL Server Management Studio (SSMS)
2. Conectarse al servidor SQL Server
3. Abrir el archivo `crear_base_datos.sql`
4. Ejecutar el script completo (F5)




