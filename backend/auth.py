from flask import Blueprint, request, jsonify
import sqlite3
import bcrypt

auth_bp = Blueprint('auth', __name__)

def get_db():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

@auth_bp.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    usuario = data.get('usuario')
    contraseña = data.get('contraseña')

    conn = get_db()
    user = conn.execute('SELECT * FROM usuarios WHERE usuario = ?', (usuario,)).fetchone()
    conn.close()

    if user and bcrypt.checkpw(contraseña.encode('utf-8'), user['contraseña']):
        return jsonify({"success": True, "rol": user['rol'], "usuario": usuario})
    else:
        return jsonify({"success": False, "message": "Usuario o contraseña incorrectos."})

@auth_bp.route('/api/datos', methods=['POST'])
def guardar_datos():
    data = request.get_json()
    conn = get_db()
    conn.execute('INSERT INTO datos_usuario (usuario, sintomas, disponibilidad) VALUES (?, ?, ?)',
                 (data['usuario'], data['sintomas'], data['disponibilidad']))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

@auth_bp.route('/api/admin/crear-campana', methods=['POST'])
def crear_campaña():
    try:
        data = request.get_json()
        
        conn = get_db()
        conn.execute('''INSERT INTO campañas 
                        (nombre_campana, fecha_inicio, fecha_fin, 
                         departamento, municipio, direccion, 
                         tipo_vacuna, poblacion, meta_estimada, estado, descripcion) 
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                     (
                        data['nombre_campana'],
                        data['fecha_inicio'],
                        data['fecha_fin'],
                        data.get('departamento', ''),
                        data.get('municipio', ''),
                        data.get('direccion', ''),
                        data.get('tipo_vacuna', ''),
                        data.get('poblacion', ''),
                        data.get('meta_estimada', 0),
                        data.get('estado', 'Activa'),
                        data.get('descripcion', '')
                     )
        )
        
        conn.commit()
        conn.close()
        
        return jsonify({
            "success": True, 
            "message": "Campaña creada exitosamente"
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Error al crear campaña: {str(e)}"
        })
    
@auth_bp.route('/api/campañas', methods=['GET'])
def obtener_campañas():
    try:
        conn = get_db()
        campañas = conn.execute('SELECT * FROM campañas ORDER BY fecha_creacion DESC').fetchall()
        conn.close()

        campañas_list = []
        for c in campañas:
            campañas_list.append({
                "id": c["id"],
                "nombre_campana": c["nombre_campana"],
                "fecha_inicio": c["fecha_inicio"],
                "fecha_fin": c["fecha_fin"],
                "departamento": c["departamento"],
                "municipio": c["municipio"],
                "direccion": c["direccion"],
                "tipo_vacuna": c["tipo_vacuna"],
                "poblacion": c["poblacion"],
                "estado": c["estado"],
                "meta_estimada": c["meta_estimada"],
                "descripcion": c["descripcion"],
                "fecha_creacion": c["fecha_creacion"]
            })
        return jsonify(campañas_list)
    except Exception as e:
        return jsonify({"error": str(e)})

# ========================================
# RUTAS GENERALES (COMPARTIDAS)
# ========================================

@auth_bp.route('/api/departamentos', methods=['GET'])
def get_departamentos():
    departamentos = [
        "Amazonas", "Antioquia", "Arauca", "Atlántico", "Bolívar", "Boyacá",
        "Caldas", "Caquetá", "Casanare", "Cauca", "Cesar", "Chocó", "Córdoba",
        "Cundinamarca", "Guainía", "Guaviare", "Huila", "La Guajira", "Magdalena",
        "Meta", "Nariño", "Norte de Santander", "Putumayo", "Quindío", "Risaralda",
        "San Andrés y Providencia", "Santander", "Sucre", "Tolima", "Valle del Cauca",
        "Vaupés", "Vichada"
    ]
    
    return jsonify({
        "success": True,
        "departamentos": sorted(departamentos)
    })

@auth_bp.route('/api/municipios/<departamento>', methods=['GET'])
def get_municipios(departamento):
    try:
        conn = get_db()
        municipios = conn.execute('''SELECT DISTINCT municipio 
                                    FROM municipios_colombia 
                                    WHERE departamento = ? 
                                    ORDER BY municipio''', 
                                 (departamento,)).fetchall()
        conn.close()
        
        return jsonify({
            "success": True,
            "municipios": [row['municipio'] for row in municipios]
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "municipios": []
        })    
@auth_bp.route('/api/campañas/<int:id>/estado', methods=['PUT'])
def actualizar_estado_campaña(id):
    data = request.get_json()
    nuevo_estado = data.get("estado")
    if nuevo_estado not in ["Activa", "Realizada"]:
        return jsonify({"success": False, "message": "Estado no válido"})
    try:
        conn = get_db()
        conn.execute('UPDATE campañas SET estado = ? WHERE id = ?', (nuevo_estado, id))
        conn.commit()
        conn.close()
        return jsonify({"success": True, "message": "Estado actualizado"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})

