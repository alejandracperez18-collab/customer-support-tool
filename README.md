# 🎯 Sistema SAC - Rios del Desierto SAS

Herramienta profesional de gestión de clientes para el equipo de soporte (SAC) de Rios del Desierto SAS.

## 📋 Características

✅ **Búsqueda de Clientes** - Por número de documento (Cédula, NIT, Pasaporte)
✅ **Información Detallada** - Datos del cliente e historial de compras
✅ **Exportación Multiple** - CSV, TXT, Excel
✅ **Reportes VIP** - Clientes con >$5M en compras (últimos 30 días)
✅ **Base de Datos SQLite** - Sin dependencias externas
✅ **API REST** - Arquitectura moderna y escalable
✅ **Interfaz Responsiva** - Funciona en desktop y mobile

## 🚀 Instalación

### 1. Clonar o Descargar el Proyecto

\`\`\`bash
git clone <tu-repositorio>
cd sistema-sac
\`\`\`

### 2. Crear Ambiente Virtual

\`\`\`bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
\`\`\`

### 3. Instalar Dependencias

\`\`\`bash
pip install -r requirements.txt
\`\`\`

### 4. Ejecutar la Aplicación

\`\`\`bash
python app.py
\`\`\`

La aplicación estará disponible en: **http://localhost:5000**

## 📁 Estructura del Proyecto

\`\`\`
sistema-sac/
├── app.py                 # Backend Flask
├── requirements.txt       # Dependencias
├── sac_db.sqlite         # Base de datos (se genera automáticamente)
├── templates/
│   └── index.html        # Frontend
└── README.md             # Este archivo
\`\`\`

## 🏗️ Arquitectura Técnica

### Backend (Flask)
- **API REST** con endpoints bien definidos
- **SQLite** con esquema relacional
- **ORM Simple** - SQL directo para mejor control
- **Generación de Reportes** - Excel, CSV, TXT

### Frontend
- **HTML5** semántico
- **CSS3** con diseño responsivo
- **JavaScript Vanilla** - Sin dependencias externas
- **Fetch API** para comunicación cliente-servidor

### Base de Datos
\`\`\`
├── tipos_documento (ID, nombre)
├── clientes (ID, tipo_doc_id, numero, nombre, apellido, correo, teléfono, ciudad, estado)
└── compras (ID, cliente_id, fecha, monto, descripción, referencia)
\`\`\`

## 📡 Endpoints API

### Búsqueda de Clientes
\`\`\`
POST /api/buscar-cliente
Body: { "numero_documento": "1032456789" }
Response: Cliente con historial de compras
\`\`\`

### Exportar Cliente
\`\`\`
GET /api/exportar/{formato}/{cliente_id}
Formatos: csv | txt | excel
\`\`\`

### Reporte VIP
\`\`\`
GET /api/reporte-vip
Response: Excel con clientes VIP (>$5M en 30 días)
\`\`\`

### Tipos de Documento
\`\`\`
GET /api/tipos-documento
Response: Array de tipos disponibles
\`\`\`

## 🎯 Funcionalidades

### 1. Búsqueda de Cliente
- Ingresa tipo y número de documento
- Sistema busca en BD y muestra información
- Tiempo de respuesta < 500ms

### 2. Visualización de Datos
- Información personal del cliente
- Historial completo de compras
- Total de compras acumuladas

### 3. Exportación de Datos
- **CSV** - Compatible con Excel/Google Sheets
- **TXT** - Formato legible
- **XLSX** - Excel con estilos profesionales

### 4. Reportes VIP
- Identifica clientes premium
- Criterio: >$5.000.000 en último mes
- Útil para estrategias de fidelización

## 💾 Datos de Prueba

La BD se inicializa automáticamente con:
- 5 clientes ejemplo
- 7 compras de prueba
- Fechas variadas en últimos 30 días

Puedes buscar con estos documentos:
- `1032456789`
- `900123456`
- `1087654321`

## 🔐 Consideraciones de Seguridad

Para producción, agregar:
- Autenticación de usuarios
- Validación de entrada mejorada
- HTTPS obligatorio
- Rate limiting en API
- Encriptación de BD

## 📊 Ejemplo de Reporte VIP

El reporte incluye:
- Nombre y documento del cliente
- Correo y teléfono
- Total de compras (30 días)
- Formato Excel profesional

## 🐛 Troubleshooting

**Error: "Puerto 5000 en uso"**
\`\`\`bash
# Cambiar puerto en app.py
if __name__ == '__main__':
    app.run(debug=True, port=5001)  # Cambiar puerto
\`\`\`

**Error: "No module named 'flask'"**
\`\`\`bash
pip install -r requirements.txt
\`\`\`

**Base de datos no se inicializa**
\`\`\`bash
# Eliminar archivo
rm sac_db.sqlite

# Ejecutar app nuevamente
python app.py
\`\`\`

## 📈 Escalabilidad Futura

- Migración a PostgreSQL
- Autenticación JWT
- Caché con Redis
- Dashboard de analytics
- Integración con CRM externo

## 👨‍💻 Notas de Desarrollo

El código está estructurado para ser:
- **Legible** - Comentarios claros y variables descriptivas
- **Mantenible** - Funciones pequeñas y específicas
- **Escalable** - Fácil agregar nuevas funcionalidades
- **Profesional** - Sigue convenciones de la industria

## 📝 Licencia

Proyecto desarrollado para Rios del Desierto SAS - 2024

## 📞 Soporte

Para preguntas o mejoras, contacta al equipo de desarrollo.

---

**Última actualización:** 2024
**Versión:** 1.0.0
