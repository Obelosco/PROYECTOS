import cv2
import sqlite3
import numpy as np
from deepface import DeepFace
import os

def registrar_usuario():
    conn = sqlite3.connect('asistencia.db')
    cursor = conn.cursor()

    nombre = input("Nombre del usuario: ")
    rol = input("Rol (Estudiante/Empleado): ")

    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW) # Usamos DSHOW para evitar tu error anterior

    print("Enfoca tu rostro y presiona 'S' para registrar.")

    while True:
        ret, frame = cap.read()
        if not ret: break

        cv2.imshow("Registro con DeepFace", frame)
        
        if cv2.waitKey(1) & 0xFF == ord('S'):
            try:
                # DeepFace extrae los rasgos numéricos (embeddings)
                registros = DeepFace.represent(frame, model_name="VGG-Face", enforce_detection=False)
                
                
                if registros:
                    # Obtenemos los 128 o 2622 números que representan tu cara
                    embedding = registros[0]["embedding"]
                    embedding_array = np.array(embedding, dtype=np.float64)
                    
                    # Lo guardamos como binario en la base de datos
                    cursor.execute("INSERT INTO usuarios (nombre, rol, rostro_encoding) VALUES (?, ?, ?)",
                                 (nombre, rol, embedding_array.tobytes()))
                    
                    conn.commit()
                    print(f"✅ Usuario {nombre} registrado exitosamente.")
                    break
            except Exception as e:
                print(f"⚠️ No se detectó rostro o hubo un error: {e}")

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    conn.close()

if __name__ == "__main__":
    registrar_usuario()