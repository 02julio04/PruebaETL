"""
Crea la base de datos SQL Server con tablas raw y normalizadas, incluyendo claves primarias y relaciones.
"""

import csv
import os

def generar_sql_crear_bd():
    """Genera el SQL para crear la base de datos y todas las tablas"""
    
    sql = """
-- =============================================
-- Crear Base de Datos
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = 'PruebaTecnicaDNI')
BEGIN
    CREATE DATABASE PruebaTecnicaDNI;
END
GO

USE PruebaTecnicaDNI;
GO

-- =============================================
-- TABLAS RAW (Datos Originales)
-- =============================================

-- Tabla Raw: Clientes Originales
IF OBJECT_ID('clientes_raw', 'U') IS NOT NULL
    DROP TABLE clientes_raw;
GO

CREATE TABLE clientes_raw (
    cliente_id INT,
    nombre NVARCHAR(255),
    ciudad NVARCHAR(100),
    segmento NVARCHAR(50),
    fecha_registro NVARCHAR(50),
    fecha_carga DATETIME DEFAULT GETDATE()
);
GO

-- Tabla Raw: Ventas Originales
IF OBJECT_ID('ventas_raw', 'U') IS NOT NULL
    DROP TABLE ventas_raw;
GO

CREATE TABLE ventas_raw (
    venta_id INT,
    cliente_id INT,
    fecha NVARCHAR(50),
    total NVARCHAR(50),
    moneda NVARCHAR(10),
    canal NVARCHAR(50),
    fecha_carga DATETIME DEFAULT GETDATE()
);
GO

-- =============================================
-- TABLAS NORMALIZADAS (Datos Finales)
-- =============================================

-- Tabla: Ciudades
IF OBJECT_ID('ciudades', 'U') IS NOT NULL
    DROP TABLE ciudades;
GO

CREATE TABLE ciudades (
    ciudad_id INT PRIMARY KEY IDENTITY(1,1),
    nombre NVARCHAR(100) NOT NULL UNIQUE,
    fecha_creacion DATETIME DEFAULT GETDATE()
);
GO

-- Tabla: Segmentos
IF OBJECT_ID('segmentos', 'U') IS NOT NULL
    DROP TABLE segmentos;
GO

CREATE TABLE segmentos (
    segmento_id INT PRIMARY KEY IDENTITY(1,1),
    nombre NVARCHAR(50) NOT NULL UNIQUE,
    fecha_creacion DATETIME DEFAULT GETDATE()
);
GO

-- Tabla: Canales
IF OBJECT_ID('canales', 'U') IS NOT NULL
    DROP TABLE canales;
GO

CREATE TABLE canales (
    canal_id INT PRIMARY KEY IDENTITY(1,1),
    nombre NVARCHAR(50) NOT NULL UNIQUE,
    fecha_creacion DATETIME DEFAULT GETDATE()
);
GO

-- Tabla: Monedas
IF OBJECT_ID('monedas', 'U') IS NOT NULL
    DROP TABLE monedas;
GO

CREATE TABLE monedas (
    moneda_id INT PRIMARY KEY IDENTITY(1,1),
    codigo NVARCHAR(10) NOT NULL UNIQUE,
    fecha_creacion DATETIME DEFAULT GETDATE()
);
GO

-- Tabla: Clientes Normalizados
IF OBJECT_ID('clientes', 'U') IS NOT NULL
    DROP TABLE clientes;
GO

CREATE TABLE clientes (
    cliente_id INT PRIMARY KEY,
    nombre NVARCHAR(255) NOT NULL,
    ciudad_id INT NOT NULL,
    segmento_id INT NOT NULL,
    fecha_registro DATE,
    fecha_creacion DATETIME DEFAULT GETDATE(),
    fecha_actualizacion DATETIME DEFAULT GETDATE(),
    CONSTRAINT FK_clientes_ciudad FOREIGN KEY (ciudad_id) REFERENCES ciudades(ciudad_id),
    CONSTRAINT FK_clientes_segmento FOREIGN KEY (segmento_id) REFERENCES segmentos(segmento_id)
);
GO

-- Tabla: Ventas Normalizadas
IF OBJECT_ID('ventas', 'U') IS NOT NULL
    DROP TABLE ventas;
GO

CREATE TABLE ventas (
    venta_id INT PRIMARY KEY,
    cliente_id INT NOT NULL,
    fecha DATE,
    total DECIMAL(18,2) NOT NULL,
    moneda_id INT NOT NULL,
    canal_id INT NOT NULL,
    fecha_creacion DATETIME DEFAULT GETDATE(),
    CONSTRAINT FK_ventas_cliente FOREIGN KEY (cliente_id) REFERENCES clientes(cliente_id),
    CONSTRAINT FK_ventas_moneda FOREIGN KEY (moneda_id) REFERENCES monedas(moneda_id),
    CONSTRAINT FK_ventas_canal FOREIGN KEY (canal_id) REFERENCES canales(canal_id)
);
GO

-- =============================================
-- ÍNDICES PARA MEJORAR RENDIMIENTO
-- =============================================

CREATE INDEX IX_clientes_ciudad_id ON clientes(ciudad_id);
CREATE INDEX IX_clientes_segmento_id ON clientes(segmento_id);
CREATE INDEX IX_ventas_cliente_id ON ventas(cliente_id);
CREATE INDEX IX_ventas_fecha ON ventas(fecha);
CREATE INDEX IX_ventas_moneda_id ON ventas(moneda_id);
CREATE INDEX IX_ventas_canal_id ON ventas(canal_id);
GO

PRINT 'Base de datos y tablas creadas exitosamente.';
"""
    
    return sql

def leer_csv(archivo):
    """Lee un archivo CSV y retorna los datos"""
    datos = []
    ruta = os.path.join('cleanData', archivo)
    
    if not os.path.exists(ruta):
        print(f"Advertencia: No se encontró el archivo {ruta}")
        return datos
    
    with open(ruta, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        datos = list(reader)
    
    return datos

def generar_sql_insertar_datos():
    """Genera el SQL para insertar datos desde los CSV"""
    
    sql_inserts = []
    
    # Insertar Ciudades
    ciudades = leer_csv('ciudades.csv')
    if ciudades:
        sql_inserts.append("-- Insertar Ciudades")
        sql_inserts.append("SET IDENTITY_INSERT ciudades ON;")
        for ciudad in ciudades:
            nombre = ciudad['nombre'].replace("'", "''").replace('\n', ' ').replace('\r', ' ')
            sql_inserts.append(f"INSERT INTO ciudades (ciudad_id, nombre) VALUES ({ciudad['ciudad_id']}, '{nombre}');")
        sql_inserts.append("SET IDENTITY_INSERT ciudades OFF;")
        sql_inserts.append("GO\n")
    
    # Insertar Segmentos
    segmentos = leer_csv('segmentos.csv')
    if segmentos:
        sql_inserts.append("-- Insertar Segmentos")
        sql_inserts.append("SET IDENTITY_INSERT segmentos ON;")
        for segmento in segmentos:
            nombre = segmento['nombre'].replace("'", "''").replace('\n', ' ').replace('\r', ' ')
            sql_inserts.append(f"INSERT INTO segmentos (segmento_id, nombre) VALUES ({segmento['segmento_id']}, '{nombre}');")
        sql_inserts.append("SET IDENTITY_INSERT segmentos OFF;")
        sql_inserts.append("GO\n")
    
    # Insertar Canales
    canales = leer_csv('canales.csv')
    if canales:
        sql_inserts.append("-- Insertar Canales")
        sql_inserts.append("SET IDENTITY_INSERT canales ON;")
        for canal in canales:
            nombre = canal['nombre'].replace("'", "''").replace('\n', ' ').replace('\r', ' ')
            sql_inserts.append(f"INSERT INTO canales (canal_id, nombre) VALUES ({canal['canal_id']}, '{nombre}');")
        sql_inserts.append("SET IDENTITY_INSERT canales OFF;")
        sql_inserts.append("GO\n")
    
    # Insertar Monedas
    monedas = leer_csv('monedas.csv')
    if monedas:
        sql_inserts.append("-- Insertar Monedas")
        sql_inserts.append("SET IDENTITY_INSERT monedas ON;")
        for moneda in monedas:
            codigo = moneda['codigo'].replace("'", "''")
            sql_inserts.append(f"INSERT INTO monedas (moneda_id, codigo) VALUES ({moneda['moneda_id']}, '{codigo}');")
        sql_inserts.append("SET IDENTITY_INSERT monedas OFF;")
        sql_inserts.append("GO\n")
    
    # Insertar Clientes
    clientes = leer_csv('clientes_normalizados.csv')
    if clientes:
        sql_inserts.append("-- Insertar Clientes")
        for cliente in clientes:
            nombre = cliente['nombre'].replace("'", "''").replace('\n', ' ').replace('\r', ' ')
            fecha = cliente['fecha_registro'] if cliente['fecha_registro'] else 'NULL'
            if fecha != 'NULL':
                fecha = f"'{fecha}'"
            sql_inserts.append(f"INSERT INTO clientes (cliente_id, nombre, ciudad_id, segmento_id, fecha_registro) VALUES ({cliente['cliente_id']}, '{nombre}', {cliente['ciudad_id']}, {cliente['segmento_id']}, {fecha});")
        sql_inserts.append("GO\n")
    
    # Insertar Ventas
    ventas = leer_csv('ventas_normalizadas.csv')
    if ventas:
        sql_inserts.append("-- Insertar Ventas")
        for venta in ventas:
            fecha = venta['fecha'] if venta['fecha'] else 'NULL'
            if fecha != 'NULL':
                fecha = f"'{fecha}'"
            total = venta['total']
            sql_inserts.append(f"INSERT INTO ventas (venta_id, cliente_id, fecha, total, moneda_id, canal_id) VALUES ({venta['venta_id']}, {venta['cliente_id']}, {fecha}, {total}, {venta['moneda_id']}, {venta['canal_id']});")
        sql_inserts.append("GO\n")
    
    return '\n'.join(sql_inserts)

def generar_sql_insertar_raw():
    """Genera SQL para insertar datos raw desde archivos originales"""
    
    sql_inserts = []
    
    # Insertar datos raw de clientes
    ruta_clientes_raw = 'clientes_prueba_mas_datos.csv'
    if os.path.exists(ruta_clientes_raw):
        sql_inserts.append("-- Insertar datos RAW: Clientes")
        try:
            with open(ruta_clientes_raw, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    cliente_id = row.get('cliente_id', '').strip() or 'NULL'
                    nombre = row.get('nombre', '').replace("'", "''") or 'NULL'
                    ciudad = row.get('ciudad', '').replace("'", "''") or 'NULL'
                    segmento = row.get('segmento', '').replace("'", "''") or 'NULL'
                    fecha_registro = row.get('fecha_registro', '').replace("'", "''") or 'NULL'
                    
                    if nombre != 'NULL':
                        nombre = f"'{nombre}'"
                    if ciudad != 'NULL':
                        ciudad = f"'{ciudad}'"
                    if segmento != 'NULL':
                        segmento = f"'{segmento}'"
                    if fecha_registro != 'NULL':
                        fecha_registro = f"'{fecha_registro}'"
                    
                    sql_inserts.append(f"INSERT INTO clientes_raw (cliente_id, nombre, ciudad, segmento, fecha_registro) VALUES ({cliente_id}, {nombre}, {ciudad}, {segmento}, {fecha_registro});")
        except Exception as e:
            sql_inserts.append(f"-- Error al leer clientes_raw: {e}")
        sql_inserts.append("GO\n")
    
    # Insertar datos raw de ventas
    ruta_ventas_raw = 'ventas_prueba_mas_datos.csv'
    if os.path.exists(ruta_ventas_raw):
        sql_inserts.append("-- Insertar datos RAW: Ventas")
        try:
            with open(ruta_ventas_raw, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    venta_id = row.get('venta_id', '').strip() or 'NULL'
                    cliente_id = row.get('cliente_id', '').strip() or 'NULL'
                    fecha = row.get('fecha', '').replace("'", "''") or 'NULL'
                    total = row.get('total', '').replace("'", "''") or 'NULL'
                    moneda = row.get('moneda', '').replace("'", "''") or 'NULL'
                    canal = row.get('canal', '').replace("'", "''") or 'NULL'
                    
                    if fecha != 'NULL':
                        fecha = f"'{fecha}'"
                    if total != 'NULL':
                        total = f"'{total}'"
                    if moneda != 'NULL':
                        moneda = f"'{moneda}'"
                    if canal != 'NULL':
                        canal = f"'{canal}'"
                    
                    sql_inserts.append(f"INSERT INTO ventas_raw (venta_id, cliente_id, fecha, total, moneda, canal) VALUES ({venta_id}, {cliente_id}, {fecha}, {total}, {moneda}, {canal});")
        except Exception as e:
            sql_inserts.append(f"-- Error al leer ventas_raw: {e}")
        sql_inserts.append("GO\n")
    
    return '\n'.join(sql_inserts)

def generar_script_completo():
    """Genera el script SQL completo"""
    sql_crear = generar_sql_crear_bd()
    sql_insertar_raw = generar_sql_insertar_raw()
    sql_insertar = generar_sql_insertar_datos()
    
    script_completo = sql_crear + "\n\n-- =============================================\n-- INSERTAR DATOS RAW (Originales)\n-- =============================================\n\n" + sql_insertar_raw + "\n\n-- =============================================\n-- INSERTAR DATOS NORMALIZADOS\n-- =============================================\n\n" + sql_insertar
    
    return script_completo

def guardar_script_sql():
    """Guarda el script SQL en un archivo"""
    script = generar_script_completo()
    
    with open('crear_base_datos.sql', 'w', encoding='utf-8') as f:
        f.write(script)
    
    print("✓ Script SQL generado: crear_base_datos.sql")
    print(f"  Tamaño: {len(script)} caracteres")
    print("\nPara ejecutar el script:")
    print("  1. Abre SQL Server Management Studio")
    print("  2. Conéctate a tu servidor SQL Server")
    print("  3. Abre el archivo 'crear_base_datos.sql'")
    print("  4. Ejecuta el script completo")

if __name__ == '__main__':
    print("Generando script SQL para crear la base de datos...")
    guardar_script_sql()
    print("\n¡Proceso completado!")
