import cv2
from deepface import DeepFace
import sqlite3
import numpy as np
import os

# --- VÍNCULO CON LA BASE DE DATOS ---
def verificar_rostro(frame_rostro):
    """Compara el rostro actual con los de la base de datos."""
    try:
        conn = sqlite3.connect('asistencia.db')
        cursor = conn.cursor()
        cursor.execute("SELECT id, nombre, rostro_encoding FROM usuarios")
        usuarios = cursor.fetchall()
        
        for u_id, nombre, encoding_blob in usuarios:
            # Convertimos el blob de la DB a array
            encoding_db = np.frombuffer(encoding_blob, dtype=np.float64)
            
            # DeepFace hace la comparación
            # Nota: Aquí usamos una verificación directa
            resultado = DeepFace.verify(frame_rostro, encoding_db, 
                                      model_name="VGG-Face", 
                                      enforce_detection=False)
            
            if resultado['verified']:
                conn.close()
                return u_id, nombre
        
        conn.close()
    except Exception as e:
        print(f"Error en DB: {e}")
    return None, "Desconocido"

def registrar_asistencia(u_id):
    conn = sqlite3.connect('asistencia.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO registros (usuario_id, tipo) VALUES (?, 'ENTRADA')", (u_id,))
    conn.commit()
    conn.close()
    print(f"¡Asistencia registrada para ID {u_id}!")

# --- BUCLE DE VIDEO ---
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

while True:
    ret, frame = cap.read()
    if not ret: break

    # Opcional: Detectar caras cada N frames para no saturar
    # Por ahora, presionaremos 'A' para analizar el rostro frente a la cámara
    cv2.putText(frame, "Presiona 'A' para marcar asistencia", (10, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    cv2.imshow("Sistema de Asistencia - Ronny", frame)
    
    key = cv2.waitKey(1) & 0xFF
    if key == ord('a'):
        print("Analizando...")
        uid, nombre = verificar_rostro(frame)
        if uid:
            registrar_asistencia(uid)
            cv2.putText(frame, f"Hola {nombre}", (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        else:
            print("Usuario no reconocido.")

    if key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()