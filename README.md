# 🎯 Face Scanner — Detección Facial en Tiempo Real

Proyecto Python para detectar rostros y ojos en tiempo real usando tu webcam.
Usa **OpenCV** con clasificadores Haar Cascade (incluidos en OpenCV, sin descargas extra).

---

## 📦 Requisitos

- Python 3.8 o superior
- Webcam conectada

---

## ⚙️ Instalación

### 1. Crear entorno virtual (recomendado)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

---

## ▶️ Ejecutar

```bash
python face_detector.py
```

---

## 🎮 Controles

| Tecla | Acción                      |
|-------|-----------------------------|
| `Q`   | Salir                       |
| `S`   | Guardar captura como .jpg   |

---

## 🔍 ¿Cómo funciona?

1. **Captura** frames de la webcam en tiempo real.
2. **Convierte** cada frame a escala de grises (más eficiente para detección).
3. **Aplica** el clasificador Haar Cascade sobre el frame.
4. **Dibuja** rectángulos sobre los rostros detectados.
5. **Detecta ojos** dentro del área de cada rostro encontrado.
6. **Muestra** FPS, resolución y conteo de rostros en pantalla.

---

## 🛠️ Personalización

En `face_detector.py` puedes ajustar estos parámetros en la función `detectar_rostros()`:

| Parámetro   | Descripción                                    | Default |
|-------------|------------------------------------------------|---------|
| `escala`    | Qué tanto reduce la imagen en cada paso        | `1.1`   |
| `vecinos`   | Más alto = menos falsos positivos, más lento   | `5`     |
| `minSize`   | Tamaño mínimo del rostro a detectar (píxeles)  | `60x60` |

---

## 🚀 Posibles mejoras

- [ ] Reconocimiento facial (identificar personas con `face_recognition`)
- [ ] Guardar video en lugar de capturas
- [ ] Detección de emociones con `deepface`
- [ ] Interfaz gráfica con `tkinter` o `PyQt`
