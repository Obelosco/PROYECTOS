import sqlite3

def marcar_asistencia(usuario_id, tipo_evento):
    """
    tipo_evento: 'ENTRADA' o 'SALIDA'
    """
    try:
        conn = sqlite3.connect('asistencia.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO registros (usuario_id, tipo) 
            VALUES (?, ?)
        ''', (usuario_id, tipo_evento))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error al registrar: {e}")
        return False

def inicializar_db():
    # Conexión (si no existe el archivo, se crea automáticamente)
    conexion = sqlite3.connect('asistencia.db')
    cursor = conexion.cursor()

    # 1. Tabla de Usuarios (Empleados/Estudiantes)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            rol TEXT,
            rostro_encoding BLOB NOT NULL  -- Aquí guardaremos el vector numérico del rostro
        )
    ''')

    # 2. Tabla de Asistencia (Logs de entradas y salidas)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS registros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER,
            tipo TEXT NOT NULL, -- 'ENTRADA' o 'SALIDA'
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
        )
    ''')

    
    conexion.commit()
    conexion.close()
    print("Base de datos inicializada correctamente.")

if __name__ == "__main__":
    inicializar_db()

    