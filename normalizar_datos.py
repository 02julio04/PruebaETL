import csv
import re
from datetime import datetime
from collections import OrderedDict

def normalizar_fecha(fecha_str):
    """Normaliza diferentes formatos de fecha a YYYY-MM-DD"""
    if not fecha_str or fecha_str.strip() == '':
        return None
    
    fecha_str = fecha_str.strip()

    formatos = [
        '%Y-%m-%d',      
        '%Y/%m/%d',      
        '%d/%m/%Y',      
        '%d-%m-%Y',      
        '%m/%d/%Y',      
        '%Y-%d-%m',      
        '%d-%m-%Y',      
        '%d/%m/%Y',      
    ]
    
    for formato in formatos:
        try:
            fecha = datetime.strptime(fecha_str, formato)
            return fecha.strftime('%Y-%m-%d')
        except ValueError:
            continue

    return None

def limpiar_texto(texto):
    if not texto:
        return None
    
    texto = texto.strip()
    
    # Reemplazar múltiples espacios por uno solo
    texto = re.sub(r'\s+', ' ', texto)
    
    if texto == '':
        return None
    
    return texto

def normalizar_numero(numero_str):
    if not numero_str or numero_str.strip() == '' or numero_str.upper() == 'N/A':
        return None
    
    # Remover comas y espacios
    numero_str = numero_str.replace(',', '').replace(' ', '').strip()
    
    try:
        return float(numero_str)
    except ValueError:
        return None

def procesar_clientes():
    """Procesa el archivo de clientes y genera archivos normalizados"""
    
    # Leer el archivo original
    clientes = []
    ciudades_set = set()
    segmentos_set = set()
    
    print("Leyendo archivo de clientes...")
    
    try:
        # Intentar leer con diferentes codificaciones
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
        contenido = None
        
        for encoding in encodings:
            try:
                with open('clientes_prueba_mas_datos.csv', 'r', encoding=encoding) as f:
                    contenido = list(csv.DictReader(f))
                    print(f"Archivo leído correctamente con codificación: {encoding}")
                    break
            except UnicodeDecodeError:
                continue
        
        if contenido is None:
            raise ValueError("No se pudo leer el archivo con ninguna codificación")
        
        cliente_id_counter = 1
        
        for row in contenido:
            cliente_id = row.get('cliente_id', '').strip()
            
            # Si cliente_id está vacío, usar contador
            if not cliente_id or cliente_id == '':
                cliente_id = str(cliente_id_counter)
                cliente_id_counter += 1
            else:
                try:
                    cliente_id = int(cliente_id)
                    cliente_id_counter = max(cliente_id_counter, cliente_id + 1)
                except ValueError:
                    cliente_id = cliente_id_counter
                    cliente_id_counter += 1
            
            nombre = limpiar_texto(row.get('nombre', ''))
            ciudad = limpiar_texto(row.get('ciudad', ''))
            segmento = limpiar_texto(row.get('segmento', ''))
            fecha_registro = normalizar_fecha(row.get('fecha_registro', ''))
            
            # Validar que los campos requeridos no estén vacíos
            if (nombre or ciudad) and segmento:
                if not nombre:
                    nombre = f"Cliente {cliente_id}"
                
                # Si falta ciudad, usar "Sin especificar"
                if not ciudad:
                    ciudad = "Sin especificar"
                
                clientes.append({
                    'cliente_id': cliente_id,
                    'nombre': nombre,
                    'ciudad': ciudad,
                    'segmento': segmento,
                    'fecha_registro': fecha_registro or ''
                })
                
                if ciudad:
                    ciudades_set.add(ciudad)
                if segmento:
                    segmentos_set.add(segmento)
    
    except FileNotFoundError:
        print("Error: No se encontró el archivo 'clientes_prueba_mas_datos.csv'")
        return
    except Exception as e:
        print(f"Error al leer el archivo: {e}")
        return
    
    # Crear tablas
    ciudades = [{'ciudad_id': i+1, 'nombre': ciudad} 
                for i, ciudad in enumerate(sorted(ciudades_set))]
    segmentos = [{'segmento_id': i+1, 'nombre': segmento} 
                 for i, segmento in enumerate(sorted(segmentos_set))]
    
    # Crear diccionarios para mapeo rápido
    ciudad_map = {ciudad['nombre']: ciudad['ciudad_id'] 
                  for ciudad in ciudades}
    segmento_map = {segmento['nombre']: segmento['segmento_id'] 
                    for segmento in segmentos}
    
    # Actualizar clientes con IDs de ciudad y segmento
    clientes_normalizados = []
    for cliente in clientes:
        ciudad_id = ciudad_map.get(cliente['ciudad'])
        segmento_id = segmento_map.get(cliente['segmento'])
        
        clientes_normalizados.append({
            'cliente_id': cliente['cliente_id'],
            'nombre': cliente['nombre'],
            'ciudad_id': ciudad_id,
            'segmento_id': segmento_id,
            'fecha_registro': cliente['fecha_registro']
        })
    
    print("\nGenerando archivos normalizados...")
    
    with open('clientes_normalizados.csv', 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['cliente_id', 'nombre', 'ciudad_id', 'segmento_id', 'fecha_registro'])
        writer.writeheader()
        writer.writerows(clientes_normalizados)
    print(f"✓ Creado: clientes_normalizados.csv ({len(clientes_normalizados)} registros)")
    

    with open('ciudades.csv', 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['ciudad_id', 'nombre'])
        writer.writeheader()
        writer.writerows(ciudades)
    print(f"✓ Creado: ciudades.csv ({len(ciudades)} ciudades)")
    

    with open('segmentos.csv', 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['segmento_id', 'nombre'])
        writer.writeheader()
        writer.writerows(segmentos)
    print(f"✓ Creado: segmentos.csv ({len(segmentos)} segmentos)")
    

    clientes_completos = []
    for cliente in clientes_normalizados:
        ciudad_nombre = next((c['nombre'] for c in ciudades if c['ciudad_id'] == cliente['ciudad_id']), '')
        segmento_nombre = next((s['nombre'] for s in segmentos if s['segmento_id'] == cliente['segmento_id']), '')
        
        clientes_completos.append({
            'cliente_id': cliente['cliente_id'],
            'nombre': cliente['nombre'],
            'ciudad': ciudad_nombre,
            'segmento': segmento_nombre,
            'fecha_registro': cliente['fecha_registro']
        })
    
    with open('clientes_normalizados_completo.csv', 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['cliente_id', 'nombre', 'ciudad', 'segmento', 'fecha_registro'])
        writer.writeheader()
        writer.writerows(clientes_completos)
    print(f"✓ Creado: clientes_normalizados_completo.csv ({len(clientes_completos)} registros)")
    
    print("\n¡Normalización completada!")
    print("\nResumen:")
    print(f"  - Clientes procesados: {len(clientes_normalizados)}")
    print(f"  - Ciudades únicas: {len(ciudades)}")
    print(f"  - Segmentos únicos: {len(segmentos)}")

if __name__ == '__main__':
    procesar_clientes()
