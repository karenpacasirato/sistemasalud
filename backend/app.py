import os
import sqlite3
import json
from datetime import datetime
from collections import Counter
from flask import Flask, send_from_directory, request, jsonify
from flask_cors import CORS
from auth import auth_bp

app = Flask(__name__)
CORS(app)
app.register_blueprint(auth_bp)

# Ruta absoluta al frontend
FRONTEND_PATH = os.path.join(os.path.dirname(__file__), '..', 'frontend')

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def login_page():
    return send_from_directory(FRONTEND_PATH, 'login.html')

@app.route('/dashboard')
def dashboard_page():
    return send_from_directory(FRONTEND_PATH, 'dashboard.html')

@app.route('/reportar-sintomas')
def reportar_sintomas_page():
    return send_from_directory(FRONTEND_PATH, 'reportar_sintomas.html')
@app.route("/admin-campanas")
def admin_campanas():
    return send_from_directory(FRONTEND_PATH,"admin_campanas.html")

@app.route('/graficas')
def graficas_page():
    return send_from_directory(FRONTEND_PATH, 'graficos_estadisticas.html')

@app.route('/disponibilidad')
def disponibilidad_page():
    return send_from_directory(FRONTEND_PATH, 'disponibilidad.html')

@app.route('/patrones')
def patrones_page():
    return send_from_directory(FRONTEND_PATH, 'Graficos_patrones.html')


@app.route('/historicos')
def historicos_page():
    return send_from_directory(FRONTEND_PATH, 'historicos.html')

@app.route('/proyeccion')
def proyeccion_page():
    return send_from_directory(FRONTEND_PATH, 'proyeccion.html')

@app.route('/css/<path:path>')
def css(path):
    return send_from_directory(os.path.join(FRONTEND_PATH, 'css'), path)

@app.route('/js/<path:path>')
def js(path):
    return send_from_directory(os.path.join(FRONTEND_PATH, 'js'), path)

# API para obtener departamentos
@app.route('/api/departamentos')
def api_departamentos():
    try:
        # Lista de departamentos de Colombia
        departamentos = [
            {'codigo': 'BOYACA', 'nombre': 'Boyacá'},
            {'codigo': 'CUNDINAMARCA', 'nombre': 'Cundinamarca'}
        ]
        return jsonify(departamentos)
    except Exception as e:
        return jsonify({'error': str(e)})

# API para obtener municipios por departamento
@app.route('/api/municipios/<departamento>')
def api_municipios(departamento):
    try:
        # Definir municipios por departamento
        municipios_por_departamento = {
            'BOYACA': [
                {'codigo': 'tunja', 'nombre': 'Tunja'},
                {'codigo': 'duitama', 'nombre': 'Duitama'},
                {'codigo': 'sogamoso', 'nombre': 'Sogamoso'},
                {'codigo': 'chiquinquira', 'nombre': 'Chiquinquirá'},
                {'codigo': 'villa-de-leyva', 'nombre': 'Villa de Leyva'},
                {'codigo': 'paipa', 'nombre': 'Paipa'},
                {'codigo': 'nobsa', 'nombre': 'Nobsa'},
                {'codigo': 'tibasosa', 'nombre': 'Tibasosa'},
                {'codigo': 'santa-rosa-de-viterbo', 'nombre': 'Santa Rosa de Viterbo'},
                {'codigo': 'moniquira', 'nombre': 'Moniquirá'},
                {'codigo': 'barbosa', 'nombre': 'Barbosa'},
                {'codigo': 'puerto-boyaca', 'nombre': 'Puerto Boyacá'},
                {'codigo': 'otanche', 'nombre': 'Otanche'},
                {'codigo': 'muzo', 'nombre': 'Muzo'},
                {'codigo': 'coper', 'nombre': 'Coper'}
            ],
            'CUNDINAMARCA': [
                {'codigo': 'bogota', 'nombre': 'Bogotá D.C.'},
                {'codigo': 'soacha', 'nombre': 'Soacha'},
                {'codigo': 'girardot', 'nombre': 'Girardot'},
                {'codigo': 'zipaquira', 'nombre': 'Zipaquirá'},
                {'codigo': 'facatativa', 'nombre': 'Facatativá'},
                {'codigo': 'chia', 'nombre': 'Chía'},
                {'codigo': 'madrid', 'nombre': 'Madrid'},
                {'codigo': 'mosquera', 'nombre': 'Mosquera'},
                {'codigo': 'funza', 'nombre': 'Funza'},
                {'codigo': 'cajica', 'nombre': 'Cajicá'},
                {'codigo': 'la-calera', 'nombre': 'La Calera'},
                {'codigo': 'sibate', 'nombre': 'Sibaté'},
                {'codigo': 'tocancipa', 'nombre': 'Tocancipá'},
                {'codigo': 'cota', 'nombre': 'Cota'},
                {'codigo': 'tenjo', 'nombre': 'Tenjo'},
                {'codigo': 'tabio', 'nombre': 'Tabio'},
                {'codigo': 'subachoque', 'nombre': 'Subachoque'},
                {'codigo': 'el-rosal', 'nombre': 'El Rosal'},
                {'codigo': 'zipacon', 'nombre': 'Zipacón'},
                {'codigo': 'bojaca', 'nombre': 'Bojacá'}
            ]
        }
        
        departamento_upper = departamento.upper()
        if departamento_upper in municipios_por_departamento:
            return jsonify(municipios_por_departamento[departamento_upper])
        else:
            return jsonify([])
            
    except Exception as e:
        return jsonify({'error': str(e)})

# API para reportar síntomas
@app.route('/api/reporte_sintomas', methods=['POST'])
def api_reportar_sintomas():
    try:
        data = request.get_json()

        # Validar campos requeridos
        if not data.get('departamento') or not data.get('municipio') or not data.get('edad') or not data.get('sintomas'):
            return jsonify({'success': False, 'message': 'Faltan datos requeridos'})

        # Combinar síntomas con "otro" si se proporcionó
        sintomas = data['sintomas']
        if 'otro' in sintomas and data.get('otro_sintoma'):
            sintomas.append(data['otro_sintoma'])

        sintomas_json = json.dumps(sintomas)

        conn = get_db_connection()
        conn.execute('''
            INSERT INTO reportes_sintomas (usuario, departamento, municipio, edad, sintomas, frecuencia, comentarios)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('usuario', 'Anónimo'),
            data['departamento'],
            data['municipio'],
            data['edad'],
            sintomas_json,
            data['frecuencia'],
            data.get('comentarios', '')
        ))

        conn.commit()
        conn.close()

        return jsonify({'success': True, 'message': 'Reporte guardado correctamente'})

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# API para obtener estadísticas de síntomas
@app.route('/api/estadisticas-sintomas')
def api_estadisticas_sintomas():
    try:
        conn = get_db_connection()
        
        # Obtener todos los reportes
        reportes = conn.execute('SELECT * FROM reportes_sintomas ORDER BY fecha_reporte DESC').fetchall()
        conn.close()
        
        # Procesar datos para gráficas
        sintomas_counter = Counter()
        municipios_counter = Counter()
        departamentos_counter = Counter()
        edades_ranges = {'0-18': 0, '19-35': 0, '36-50': 0, '51-65': 0, '65+': 0}
        frecuencia_counter = Counter()
        
        for reporte in reportes:
            # Contar síntomas
            sintomas = json.loads(reporte['sintomas'])
            for sintoma in sintomas:
                sintomas_counter[sintoma] += 1
            
            # Contar municipios
            municipios_counter[reporte['municipio']] += 1
            
            # Contar departamentos
            departamentos_counter[reporte['departamento']] += 1
            
            # Contar rangos de edad
            edad = reporte['edad']
            if edad <= 18:
                edades_ranges['0-18'] += 1
            elif edad <= 35:
                edades_ranges['19-35'] += 1
            elif edad <= 50:
                edades_ranges['36-50'] += 1
            elif edad <= 65:
                edades_ranges['51-65'] += 1
            else:
                edades_ranges['65+'] += 1
            
            # Contar frecuencia
            frecuencia_counter[reporte['frecuencia']] += 1
        
        # Preparar datos para las gráficas
        estadisticas = {
            'total_reportes': len(reportes),
            'sintomas_mas_comunes': [
                {'nombre': k, 'cantidad': v} 
                for k, v in sintomas_counter.most_common(10)
            ],
            'municipios_mas_reportes': [
                {'nombre': k, 'cantidad': v} 
                for k, v in municipios_counter.most_common(10)
            ],
            'departamentos_mas_reportes': [
                {'nombre': k, 'cantidad': v} 
                for k, v in departamentos_counter.most_common(10)
            ],
            'distribucion_edades': [
                {'rango': k, 'cantidad': v} 
                for k, v in edades_ranges.items()
            ],
            'frecuencia_sintomas': [
                {'frecuencia': k, 'cantidad': v} 
                for k, v in frecuencia_counter.items()
            ]
        }
        
        return jsonify(estadisticas)
        
    except Exception as e:
        return jsonify({'error': str(e)})
@app.route('/api/sintomas-por-municipio')
def api_sintomas_por_municipio():
    try:
        conn = get_db_connection()
        reportes = conn.execute('SELECT municipio, sintomas FROM reportes_sintomas').fetchall()
        conn.close()

        # Estructura: {municipio: {sintoma: cantidad}}
        datos = {}
        for r in reportes:
            municipio = r['municipio']
            sintomas = json.loads(r['sintomas'])

            if municipio not in datos:
                datos[municipio] = {}

            for sintoma in sintomas:
                datos[municipio][sintoma] = datos[municipio].get(sintoma, 0) + 1

        return jsonify(datos)

    except Exception as e:
        return jsonify({'error': str(e)})

# API para obtener reportes recientes
@app.route('/api/reportes-recientes')
def api_reportes_recientes():
    try:
        conn = get_db_connection()
        
        reportes = conn.execute('''
            SELECT departamento, municipio, edad, sintomas, frecuencia, fecha_reporte
            FROM reportes_sintomas 
            ORDER BY fecha_reporte DESC 
            LIMIT 20
        ''').fetchall()
        
        conn.close()
        
        reportes_list = []
        for reporte in reportes:
            reportes_list.append({
                'departamento': reporte['departamento'],
                'municipio': reporte['municipio'],
                'edad': reporte['edad'],
                'sintomas': json.loads(reporte['sintomas']),
                'frecuencia': reporte['frecuencia'],
                'fecha': reporte['fecha_reporte']
            })
        
        return jsonify(reportes_list)
        
    except Exception as e:
        return jsonify({'error': str(e)})

if __name__ == '__main__':
    app.run(debug=True)