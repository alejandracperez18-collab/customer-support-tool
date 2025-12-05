"""
Sistema de Gestión de Clientes - SAC
Rios del Desierto SAS
Desarrollado con Flask + SQLite
"""

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
from datetime import datetime, timedelta
import sqlite3
import os
from pathlib import Path
import csv
import io
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
import json

# Configuración
app = Flask(__name__)
CORS(app)

# Base de datos
DATABASE = 'sac_db.sqlite'

# ===================== UTILIDADES DE BASE DE DATOS =====================

def get_db():
    """Obtiene conexión a la base de datos"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Inicializa la base de datos con tablas y datos de ejemplo"""
    if os.path.exists(DATABASE):
        return
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Tabla: Tipos de Documentos
    cursor.execute('''
        CREATE TABLE tipos_documento (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT UNIQUE NOT NULL
        )
    ''')
    
    cursor.execute('''
        INSERT INTO tipos_documento (nombre) VALUES ('Cédula'), ('NIT'), ('Pasaporte')
    ''')
    
    # Tabla: Clientes
    cursor.execute('''
        CREATE TABLE clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo_documento_id INTEGER NOT NULL,
            numero_documento TEXT UNIQUE NOT NULL,
            nombre TEXT NOT NULL,
            apellido TEXT NOT NULL,
            correo TEXT,
            telefono TEXT,
            ciudad TEXT,
            estado TEXT DEFAULT 'Activo',
            fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (tipo_documento_id) REFERENCES tipos_documento(id)
        )
    ''')
    
    # Tabla: Compras
    cursor.execute('''
        CREATE TABLE compras (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER NOT NULL,
            fecha_compra TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            monto REAL NOT NULL,
            descripcion TEXT,
            referencia TEXT,
            FOREIGN KEY (cliente_id) REFERENCES clientes(id) ON DELETE CASCADE
        )
    ''')
    
    # Insertar datos de ejemplo
    clientes_ejemplo = [
        (1, '1032456789', 'Carlos', 'García', 'carlos@email.com', '3101234567', 'Bogotá'),
        (2, '900123456', 'Empresa Tech', 'S.A.S', 'info@techcorp.com', '3105555555', 'Medellín'),
        (1, '1087654321', 'María', 'López', 'maria@email.com', '3109876543', 'Cali'),
        (1, '1045678901', 'Juan', 'Martínez', 'juan@email.com', '3104445555', 'Bogotá'),
        (3, 'P987654321', 'Roberto', 'Díaz', 'robert@email.com', '3108765432', 'Barranquilla'),
    ]
    
    for cliente in clientes_ejemplo:
        cursor.execute('''
            INSERT INTO clientes (tipo_documento_id, numero_documento, nombre, apellido, correo, telefono, ciudad)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', cliente)
    
    # Insertar compras de ejemplo (últimos 30 días)
    hoy = datetime.now()
    compras_ejemplo = [
        (1, (hoy - timedelta(days=5)).isoformat(), 2500000, 'Compra de productos', 'REF001'),
        (1, (hoy - timedelta(days=10)).isoformat(), 3200000, 'Servicio técnico', 'REF002'),
        (2, (hoy - timedelta(days=3)).isoformat(), 1500000, 'Licencias software', 'REF003'),
        (2, (hoy - timedelta(days=8)).isoformat(), 2000000, 'Soporte anual', 'REF004'),
        (3, (hoy - timedelta(days=2)).isoformat(), 800000, 'Consultoría', 'REF005'),
        (4, (hoy - timedelta(days=15)).isoformat(), 1200000, 'Compra única', 'REF006'),
        (5, (hoy - timedelta(days=4)).isoformat(), 4500000, 'Implementación', 'REF007'),
    ]
    
    for compra in compras_ejemplo:
        cursor.execute('''
            INSERT INTO compras (cliente_id, fecha_compra, monto, descripcion, referencia)
            VALUES (?, ?, ?, ?, ?)
        ''', compra)
    
    conn.commit()
    conn.close()

# ===================== RUTAS API =====================

@app.route('/api/tipos-documento', methods=['GET'])
def get_tipos_documento():
    """Obtiene tipos de documento disponibles"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT id, nombre FROM tipos_documento')
    tipos = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(tipos)

@app.route('/api/buscar-cliente', methods=['POST'])
def buscar_cliente():
    """Busca cliente por número de documento"""
    try:
        data = request.get_json()
        numero_documento = data.get('numero_documento', '').strip()
        
        if not numero_documento:
            return jsonify({'error': 'Número de documento requerido'}), 400
        
        conn = get_db()
        cursor = conn.cursor()
        
        # Buscar cliente
        cursor.execute('''
            SELECT c.id, td.nombre as tipo_documento, c.numero_documento, 
                   c.nombre, c.apellido, c.correo, c.telefono, c.ciudad,
                   c.estado, c.fecha_registro
            FROM clientes c
            JOIN tipos_documento td ON c.tipo_documento_id = td.id
            WHERE c.numero_documento = ?
        ''', (numero_documento,))
        
        cliente = cursor.fetchone()
        
        if not cliente:
            conn.close()
            return jsonify({'error': 'Cliente no encontrado'}), 404
        
        cliente_dict = dict(cliente)
        
        # Obtener compras del cliente
        cursor.execute('''
            SELECT id, fecha_compra, monto, descripcion, referencia
            FROM compras
            WHERE cliente_id = ?
            ORDER BY fecha_compra DESC
        ''', (cliente_dict['id'],))
        
        compras = [dict(row) for row in cursor.fetchall()]
        cliente_dict['compras'] = compras
        cliente_dict['total_compras'] = sum(c['monto'] for c in compras)
        
        conn.close()
        return jsonify(cliente_dict)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/exportar/<formato>/<int:cliente_id>', methods=['GET'])
def exportar_cliente(formato, cliente_id):
    """Exporta información del cliente"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        # Obtener cliente
        cursor.execute('''
            SELECT c.id, td.nombre as tipo_documento, c.numero_documento, 
                   c.nombre, c.apellido, c.correo, c.telefono, c.ciudad
            FROM clientes c
            JOIN tipos_documento td ON c.tipo_documento_id = td.id
            WHERE c.id = ?
        ''', (cliente_id,))
        
        cliente = cursor.fetchone()
        if not cliente:
            return jsonify({'error': 'Cliente no encontrado'}), 404
        
        # Obtener compras
        cursor.execute('''
            SELECT fecha_compra, monto, descripcion, referencia
            FROM compras
            WHERE cliente_id = ?
            ORDER BY fecha_compra DESC
        ''', (cliente_id,))
        
        compras = cursor.fetchall()
        conn.close()
        
        if formato == 'csv':
            return exportar_csv(cliente, compras)
        elif formato == 'excel':
            return exportar_excel(cliente, compras)
        elif formato == 'txt':
            return exportar_txt(cliente, compras)
        else:
            return jsonify({'error': 'Formato no válido'}), 400
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def exportar_csv(cliente, compras):
    """Genera archivo CSV"""
    output = io.StringIO()
    
    # Encabezado del cliente
    output.write('INFORMACIÓN DEL CLIENTE\n')
    output.write(f'Tipo Documento,{cliente["tipo_documento"]}\n')
    output.write(f'Número,{cliente["numero_documento"]}\n')
    output.write(f'Nombre,{cliente["nombre"]} {cliente["apellido"]}\n')
    output.write(f'Correo,{cliente["correo"]}\n')
    output.write(f'Teléfono,{cliente["telefono"]}\n')
    output.write(f'Ciudad,{cliente["ciudad"]}\n\n')
    
    # Compras
    output.write('HISTORIAL DE COMPRAS\n')
    output.write('Fecha,Monto,Descripción,Referencia\n')
    
    for compra in compras:
        output.write(f'{compra["fecha_compra"]},{compra["monto"]},"{compra["descripcion"]}",{compra["referencia"]}\n')
    
    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode()),
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'cliente_{cliente["numero_documento"]}.csv'
    )

def exportar_txt(cliente, compras):
    """Genera archivo TXT"""
    contenido = f"""
{'='*60}
INFORMACIÓN DEL CLIENTE - RIOS DEL DESIERTO SAS
{'='*60}

DATOS BÁSICOS:
  Tipo de Documento: {cliente['tipo_documento']}
  Número de Documento: {cliente['numero_documento']}
  Nombre: {cliente['nombre']} {cliente['apellido']}
  Correo: {cliente['correo']}
  Teléfono: {cliente['telefono']}
  Ciudad: {cliente['ciudad']}

{'='*60}
HISTORIAL DE COMPRAS
{'='*60}
"""
    
    total = 0
    for compra in compras:
        contenido += f"\nFecha: {compra['fecha_compra']}\n"
        contenido += f"Monto: ${compra['monto']:,.2f}\n"
        contenido += f"Descripción: {compra['descripcion']}\n"
        contenido += f"Referencia: {compra['referencia']}\n"
        contenido += "-" * 40 + "\n"
        total += compra['monto']
    
    contenido += f"\nTOTAL COMPRAS: ${total:,.2f}\n"
    contenido += f"Fecha de Generación: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    
    return send_file(
        io.BytesIO(contenido.encode()),
        mimetype='text/plain',
        as_attachment=True,
        download_name=f'cliente_{cliente["numero_documento"]}.txt'
    )

def exportar_excel(cliente, compras):
    """Genera archivo Excel"""
    wb = Workbook()
    ws = wb.active
    ws.title = "Cliente"
    
    # Estilos
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")
    
    # Datos del cliente
    ws['A1'] = "INFORMACIÓN DEL CLIENTE"
    ws['A1'].font = Font(bold=True, size=14)
    
    row = 3
    datos = [
        ('Tipo Documento:', cliente['tipo_documento']),
        ('Número:', cliente['numero_documento']),
        ('Nombre:', f"{cliente['nombre']} {cliente['apellido']}"),
        ('Correo:', cliente['correo']),
        ('Teléfono:', cliente['telefono']),
        ('Ciudad:', cliente['ciudad']),
    ]
    
    for label, valor in datos:
        ws[f'A{row}'] = label
        ws[f'B{row}'] = valor
        ws[f'A{row}'].font = Font(bold=True)
        row += 1
    
    # Compras
    row += 2
    ws[f'A{row}'] = "HISTORIAL DE COMPRAS"
    ws[f'A{row}'].font = Font(bold=True, size=12)
    
    row += 1
    headers = ['Fecha', 'Monto', 'Descripción', 'Referencia']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=row, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
    
    row += 1
    total = 0
    for compra in compras:
        ws[f'A{row}'] = compra['fecha_compra']
        ws[f'B{row}'] = compra['monto']
        ws[f'C{row}'] = compra['descripcion']
        ws[f'D{row}'] = compra['referencia']
        ws[f'B{row}'].number_format = '$#,##0.00'
        total += compra['monto']
        row += 1
    
    row += 1
    ws[f'A{row}'] = "TOTAL"
    ws[f'B{row}'] = total
    ws[f'A{row}'].font = Font(bold=True)
    ws[f'B{row}'].font = Font(bold=True)
    ws[f'B{row}'].number_format = '$#,##0.00'
    
    # Ajustar columnas
    ws.column_dimensions['A'].width = 20
    ws.column_dimensions['B'].width = 25
    ws.column_dimensions['C'].width = 35
    ws.column_dimensions['D'].width = 15
    
    # Guardar
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=f'cliente_{cliente["numero_documento"]}.xlsx'
    )

@app.route('/api/reporte-vip', methods=['GET'])
def reporte_vip():
    """Genera reporte de clientes VIP (>5M en último mes)"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        # Últimos 30 días
        fecha_limite = (datetime.now() - timedelta(days=30)).isoformat()
        
        cursor.execute('''
            SELECT 
                c.id,
                td.nombre as tipo_documento,
                c.numero_documento,
                c.nombre,
                c.apellido,
                c.correo,
                c.telefono,
                c.ciudad,
                SUM(co.monto) as total_compras
            FROM clientes c
            JOIN tipos_documento td ON c.tipo_documento_id = td.id
            LEFT JOIN compras co ON c.id = co.cliente_id 
                AND co.fecha_compra >= ?
            GROUP BY c.id
            HAVING total_compras >= 5000000
            ORDER BY total_compras DESC
        ''', (fecha_limite,))
        
        clientes_vip = [dict(row) for row in cursor.fetchall()]
        
        # Crear Excel
        wb = Workbook()
        ws = wb.active
        ws.title = "Clientes VIP"
        
        # Encabezado
        header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=11)
        
        ws['A1'] = f"REPORTE CLIENTES VIP - Período: Últimos 30 días"
        ws.merge_cells('A1:H1')
        ws['A1'].font = Font(bold=True, size=14)
        
        headers = ['Tipo Doc.', 'Número Documento', 'Nombre', 'Apellido', 'Correo', 'Teléfono', 'Ciudad', 'Total Compras (30 días)']
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col, value=header)
            cell.fill = header_fill
            cell.font = header_font
        
        # Datos
        row = 4
        for cliente in clientes_vip:
            ws[f'A{row}'] = cliente['tipo_documento']
            ws[f'B{row}'] = cliente['numero_documento']
            ws[f'C{row}'] = cliente['nombre']
            ws[f'D{row}'] = cliente['apellido']
            ws[f'E{row}'] = cliente['correo']
            ws[f'F{row}'] = cliente['telefono']
            ws[f'G{row}'] = cliente['ciudad']
            ws[f'H{row}'] = cliente['total_compras']
            ws[f'H{row}'].number_format = '$#,##0.00'
            row += 1
        
        # Ajustar columnas
        for col in ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']:
            ws.column_dimensions[col].width = 18
        
        # Guardar
        output = io.BytesIO()
        wb.save(output)
        output.seek(0)
        
        conn.close()
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=f'reporte_vip_{datetime.now().strftime("%Y%m%d")}.xlsx'
        )
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html')

# ===================== MAIN =====================

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
