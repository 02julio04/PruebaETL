import csv
import re
from datetime import datetime

def normalizar_fecha(fecha_str):
    if not fecha_str or fecha_str.strip() == '':
        return None
    
    fecha_str = fecha_str.strip()
    formatos = [
        '%Y-%m-%d', '%Y/%m/%d', '%d/%m/%Y', '%d-%m-%Y',
        '%m/%d/%Y', '%Y-%d-%m', '%d-%m-%Y', '%d/%m/%Y',
        '%m-%d-%Y', '%Y-%m-%d'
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
    texto = re.sub(r'\s+', ' ', texto)
    
    if texto == '':
        return None
    
    return texto

def normalizar_numero(numero_str):
    if not numero_str or numero_str.strip() == '' or numero_str.upper() == 'N/A':
        return None
    
    numero_str = numero_str.replace(',', '').replace(' ', '').strip()
    
    try:
        return float(numero_str)
    except ValueError:
        return None

def procesar_ventas():
    ventas = []
    canales_set = set()
    monedas_set = set()
    
    print("Leyendo archivo de ventas...")
    
    try:
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
        contenido = None
        
        for encoding in encodings:
            try:
                with open('ventas_prueba_mas_datos.csv', 'r', encoding=encoding) as f:
                    contenido = list(csv.DictReader(f))
                    print(f"Archivo leído correctamente con codificación: {encoding}")
                    break
            except UnicodeDecodeError:
                continue
        
        if contenido is None:
            raise ValueError("No se pudo leer el archivo con ninguna codificación")
        
        venta_id_counter = 1001
        
        for row in contenido:
            venta_id = row.get('venta_id', '').strip()
            
            if not venta_id or venta_id == '':
                venta_id = venta_id_counter
                venta_id_counter += 1
            else:
                try:
                    venta_id = int(venta_id)
                    venta_id_counter = max(venta_id_counter, venta_id + 1)
                except ValueError:
                    venta_id = venta_id_counter
                    venta_id_counter += 1
            
            cliente_id = row.get('cliente_id', '').strip()
            if not cliente_id or cliente_id == '':
                continue
            
            try:
                cliente_id = int(cliente_id)
            except ValueError:
                continue
            
            fecha = normalizar_fecha(row.get('fecha', ''))
            total = normalizar_numero(row.get('total', ''))
            moneda = limpiar_texto(row.get('moneda', ''))
            canal = limpiar_texto(row.get('canal', ''))
            
            if cliente_id and total is not None and moneda and canal:
                ventas.append({
                    'venta_id': venta_id,
                    'cliente_id': cliente_id,
                    'fecha': fecha or '',
                    'total': total,
                    'moneda': moneda,
                    'canal': canal
                })
                
                if moneda:
                    monedas_set.add(moneda)
                if canal:
                    canales_set.add(canal)
    
    except FileNotFoundError:
        print("Error: No se encontró el archivo 'ventas_prueba_mas_datos.csv'")
        return
    except Exception as e:
        print(f"Error al leer el archivo: {e}")
        return
    
    canales = [{'canal_id': i+1, 'nombre': canal} 
               for i, canal in enumerate(sorted(canales_set))]
    monedas = [{'moneda_id': i+1, 'codigo': moneda} 
               for i, moneda in enumerate(sorted(monedas_set))]
    
    canal_map = {canal['nombre']: canal['canal_id'] 
                 for canal in canales}
    moneda_map = {moneda['codigo']: moneda['moneda_id'] 
                  for moneda in monedas}
    
    ventas_normalizadas = []
    for venta in ventas:
        canal_id = canal_map.get(venta['canal'])
        moneda_id = moneda_map.get(venta['moneda'])
        
        ventas_normalizadas.append({
            'venta_id': venta['venta_id'],
            'cliente_id': venta['cliente_id'],
            'fecha': venta['fecha'],
            'total': venta['total'],
            'moneda_id': moneda_id,
            'canal_id': canal_id
        })
    
    print("\nGenerando archivos normalizados...")
    
    with open('ventas_normalizadas.csv', 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['venta_id', 'cliente_id', 'fecha', 'total', 'moneda_id', 'canal_id'])
        writer.writeheader()
        writer.writerows(ventas_normalizadas)
    print(f"✓ Creado: ventas_normalizadas.csv ({len(ventas_normalizadas)} registros)")
    
    with open('canales.csv', 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['canal_id', 'nombre'])
        writer.writeheader()
        writer.writerows(canales)
    print(f"✓ Creado: canales.csv ({len(canales)} canales)")
    
    with open('monedas.csv', 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['moneda_id', 'codigo'])
        writer.writeheader()
        writer.writerows(monedas)
    print(f"✓ Creado: monedas.csv ({len(monedas)} monedas)")
    
    ventas_completas = []
    for venta in ventas_normalizadas:
        canal_nombre = next((c['nombre'] for c in canales if c['canal_id'] == venta['canal_id']), '')
        moneda_codigo = next((m['codigo'] for m in monedas if m['moneda_id'] == venta['moneda_id']), '')
        
        ventas_completas.append({
            'venta_id': venta['venta_id'],
            'cliente_id': venta['cliente_id'],
            'fecha': venta['fecha'],
            'total': venta['total'],
            'moneda': moneda_codigo,
            'canal': canal_nombre
        })
    
    with open('ventas_normalizadas_completo.csv', 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['venta_id', 'cliente_id', 'fecha', 'total', 'moneda', 'canal'])
        writer.writeheader()
        writer.writerows(ventas_completas)
    print(f"✓ Creado: ventas_normalizadas_completo.csv ({len(ventas_completas)} registros)")
    
    print("\n¡Normalización completada!")
    print("\nResumen:")
    print(f"  - Ventas procesadas: {len(ventas_normalizadas)}")
    print(f"  - Canales únicos: {len(canales)}")
    print(f"  - Monedas únicas: {len(monedas)}")

if __name__ == '__main__':
    procesar_ventas()
