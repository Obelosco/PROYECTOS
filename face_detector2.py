import cv2
import face_recognition
import sqlite3
import numpy as np
from datetime import datetime

# --- CONFIGURACIÓN DE BASE DE DATOS ---
def obtener_usuarios_registrados():
    """Recupera los rostros conocidos de la DB y los carga en memoria."""
    conn = sqlite3.connect('asistencia.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id, nombre, rostro_encoding FROM usuarios")
    filas = cursor.fetchall()
    
    ids, nombres, encodings = [], [], []
    for fila in filas:
        ids.append(fila[0])
        nombres.append(fila[1])
        # Convertimos el BLOB de la DB de vuelta a un array de numpy
        encodings.append(np.frombuffer(fila[2], dtype=np.float64))
    
    conn.close()
    return ids, nombres, encodings

def registrar_asistencia(usuario_id):
    """Inserta un registro de entrada en la tabla de asistencia."""
    conn = sqlite3.connect('asistencia.db')
    cursor = conn.cursor()
    # En este ejemplo registramos siempre como 'ENTRADA'
    cursor.execute("INSERT INTO registros (usuario_id, tipo) VALUES (?, 'ENTRADA')", (usuario_id,))
    conn.commit()
    conn.close()
    print(f"[DB] Marcación registrada para ID: {usuario_id}")

# --- BUCLE PRINCIPAL DE VIDEO ---
def main():
    # 1. Cargar datos de la DB
    ids_db, nombres_db, encodings_db = obtener_usuarios_registrados()
    
    cap = cv2.VideoCapture(0)
    print(">>> Sistema de Asistencia Activo...")

    while True:
        ret, frame = cap.read()
        if not ret: break

        # Reducir el frame para procesar más rápido
        frame_pequeno = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_frame = cv2.cvtColor(frame_pequeno, cv2.COLOR_BGR2RGB)

        # Localizar rostros y sacar sus encodings (firmas digitales)
        loc_rostros = face_recognition.face_locations(rgb_frame)
        encodings_rostros = face_recognition.face_encodings(rgb_frame, loc_rostros)

        for encoding, loc in zip(encodings_rostros, loc_rostros):
            # Comparar el rostro de la cámara con TODA la base de datos
            coincidencias = face_recognition.compare_faces(encodings_db, encoding, tolerance=0.6)
            nombre = "Desconocido"
            color = (0, 0, 255) # Rojo para desconocidos

            if True in coincidencias:
                indice = coincidencias.index(True)
                nombre = nombres_db[indice]
                id_usuario = ids_db[indice]
                color = (0, 255, 0) # Verde para conocidos
                
                # Ejemplo: Registrar asistencia al presionar 'A' si está detectado
                if cv2.waitKey(1) & 0xFF == ord('a'):
                    registrar_asistencia(id_usuario)

            # Dibujar el recuadro (escalando de vuelta al tamaño original)
            y1, x2, y2, x1 = [v * 4 for v in loc]
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(frame, nombre, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        cv2.imshow('Control de Asistencia - Ronny System', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()