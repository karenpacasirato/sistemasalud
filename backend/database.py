import sqlite3
import bcrypt

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario TEXT NOT NULL UNIQUE,
    contraseña TEXT NOT NULL,
    rol TEXT NOT NULL
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS datos_usuario (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario TEXT,
    sintomas TEXT,
    disponibilidad TEXT
)
''')


# Nueva tabla para reportes de síntomas
cursor.execute('''
CREATE TABLE IF NOT EXISTS reportes_sintomas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario TEXT,
    departamento TEXT NOT NULL,
    municipio TEXT NOT NULL,
    edad INTEGER NOT NULL,
    sintomas TEXT NOT NULL,
    frecuencia TEXT NOT NULL,
    comentarios TEXT,
    fecha_reporte DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
''')
cursor.execute('''
CREATE TABLE campañas (
     id INTEGER PRIMARY KEY AUTOINCREMENT,
     nombre_campana TEXT NOT NULL,
     fecha_inicio TEXT NOT NULL,
     fecha_fin TEXT NOT NULL,
     departamento TEXT NOT NULL,
     municipio TEXT NOT NULL,
     direccion TEXT,
     tipo_vacuna TEXT NOT NULL,
     poblacion TEXT NOT NULL,
     estado TEXT NOT NULL CHECK (estado IN ('Activa', 'Realizada')),
     meta_estimada INTEGER NOT NULL,
     descripcion TEXT,
     fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')

# ========================================
    # TABLA DE MUNICIPIOS DE COLOMBIA
    # ========================================
print("📍 Creando tabla de municipios...")
cursor.execute('''
        CREATE TABLE IF NOT EXISTS municipios_colombia (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            departamento TEXT NOT NULL,
            municipio TEXT NOT NULL
)
''')
# Usuario administrador
contraseña = bcrypt.hashpw('salud2025'.encode('utf-8'), bcrypt.gensalt())
cursor.execute('INSERT OR IGNORE INTO usuarios (usuario, contraseña, rol) VALUES (?, ?, ?)', ('admin', contraseña, 'admin'))

conn.commit()
conn.close()

print("Base de datos actualizada correctamente!")

# Datos del nuevo usuario
nuevo_usuario = "juan"           # 👉 cámbialo
contraseña_plana = "123456"      # 👉 cámbiala
rol = "usuario"                  # 👉 puede ser "usuario" o "admin"

# Encriptar contraseña
contraseña_hash = bcrypt.hashpw(contraseña_plana.encode('utf-8'), bcrypt.gensalt())

# Insertar en la tabla
cursor.execute(
    "INSERT INTO usuarios (usuario, contraseña, rol) VALUES (?, ?, ?)",
    (nuevo_usuario, contraseña_hash, rol)
)

conn.commit()
conn.close()

print(f"✅ Usuario '{nuevo_usuario}' creado con rol '{rol}'")