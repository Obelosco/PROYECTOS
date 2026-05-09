import cv2
import time
import sys


def cargar_clasificadores():
    """Carga los clasificadores de rostro y ojos de OpenCV."""
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    )
    eye_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_eye.xml'
    )

    if face_cascade.empty():
        print("[ERROR] No se pudo cargar el clasificador de rostros.")
        sys.exit(1)

    return face_cascade, eye_cascade


def detectar_rostros(frame, face_cascade, eye_cascade, escala=1.1, vecinos=5):
    """
    Detecta rostros y ojos en un frame.

    Returns:
        frame con los recuadros dibujados, cantidad de rostros detectados.
    """
    gris = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gris = cv2.equalizeHist(gris)  # Mejora el contraste

    rostros = face_cascade.detectMultiScale(
        gris,
        scaleFactor=escala,
        minNeighbors=vecinos,
        minSize=(60, 60),
        flags=cv2.CASCADE_SCALE_IMAGE
    )

    for (x, y, w, h) in rostros:
        # Dibujar recuadro del rostro
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 100), 2)

        # Etiqueta "Rostro"
        cv2.rectangle(frame, (x, y - 28), (x + w, y), (0, 255, 100), -1)
        cv2.putText(frame, "Rostro", (x + 5, y - 8),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)

        # Detectar ojos dentro del área del rostro
        roi_gris = gris[y:y + h, x:x + w]
        roi_color = frame[y:y + h, x:x + w]

        ojos = eye_cascade.detectMultiScale(
            roi_gris,
            scaleFactor=1.1,
            minNeighbors=10,
            minSize=(20, 20)
        )

        for (ex, ey, ew, eh) in ojos:
            cv2.circle(roi_color, (ex + ew // 2, ey + eh // 2),
                       ew // 2, (255, 200, 0), 2)

    return frame, len(rostros)


def mostrar_info(frame, rostros, fps, alto, ancho):
    """Muestra información en pantalla (FPS, resolución, rostros detectados)."""
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (260, 90), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)

    color_rostros = (0, 255, 100) if rostros > 0 else (100, 100, 100)

    cv2.putText(frame, f"FPS: {fps:.1f}", (10, 25),
                cv2.FONT_HERSHEY_SIMPLEX, 0.65, (200, 200, 200), 1)
    cv2.putText(frame, f"Resolucion: {ancho}x{alto}", (10, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1)
    cv2.putText(frame, f"Rostros: {rostros}", (10, 78),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, color_rostros, 2)

    # Instrucciones abajo
    h, w = frame.shape[:2]
    cv2.putText(frame, "Presiona 'Q' para salir  |  'S' para captura",
                (10, h - 12), cv2.FONT_HERSHEY_SIMPLEX,
                0.45, (180, 180, 180), 1)

    return frame


def main():
    print("=" * 50)
    print("   FACE SCANNER - Detección en Tiempo Real")
    print("=" * 50)
    print("[INFO] Iniciando cámara...")

    face_cascade, eye_cascade = cargar_clasificadores()

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("[ERROR] No se pudo acceder a la webcam.")
        print("        Verifica que esté conectada y no en uso.")
        sys.exit(1)

    # Configurar resolución
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    print("[OK]   Cámara iniciada correctamente.")
    print("[INFO] Presiona 'Q' para salir, 'S' para guardar captura.")
    print("-" * 50)

    capturas = 0
    prev_time = time.time()

    while True:
        ret, frame = cap.read()

        if not ret:
            print("[ERROR] No se pudo leer el frame.")
            break

        frame = cv2.flip(frame, 1)  # Espejo para experiencia natural
        alto, ancho = frame.shape[:2]

        # Calcular FPS
        curr_time = time.time()
        fps = 1 / (curr_time - prev_time + 1e-9)
        prev_time = curr_time

        # Detección
        frame, n_rostros = detectar_rostros(frame, face_cascade, eye_cascade)

        # Info en pantalla
        frame = mostrar_info(frame, n_rostros, fps, alto, ancho)

        cv2.imshow("Face Scanner", frame)

        tecla = cv2.waitKey(1) & 0xFF

        if tecla == ord('q') or tecla == ord('Q'):
            print("\n[INFO] Cerrando Face Scanner...")
            break

        elif tecla == ord('s') or tecla == ord('S'):
            nombre = f"captura_{capturas:03d}.jpg"
            cv2.imwrite(nombre, frame)
            capturas += 1
            print(f"[OK]   Captura guardada: {nombre}")

    cap.release()
    cv2.destroyAllWindows()
    print(f"[INFO] Sesión terminada. Capturas guardadas: {capturas}")


if __name__ == "__main__":
    main()
