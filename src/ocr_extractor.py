import os
import warnings
import easyocr

# Silenciamos las advertencias técnicas de PyTorch en consola para una salida limpia
warnings.filterwarnings("ignore", category=UserWarning)

print("Cargando motor OCR (EasyOCR)...")
reader = easyocr.Reader(['es', 'en'], gpu=False)


def extraer_texto_imagen(ruta_imagen: str) -> str:
    """
    Lee una imagen y extrae todo el texto visible concatenado en un solo string.
    Retorna una cadena vacía si no detecta texto o si ocurre un error.
    """
    if not os.path.exists(ruta_imagen):
        raise FileNotFoundError(f"No se encontró la imagen: {ruta_imagen}")

    try:
        resultados = reader.readtext(ruta_imagen, detail=0)
        texto_limpio = "\n".join(resultados).strip()
        return texto_limpio

    except Exception as e:
        print(f"Error al procesar OCR en {ruta_imagen}: {e}")
        return ""


if __name__ == "__main__":
    carpeta_prueba = "screenshots_entrada"
    imagenes = [
        f for f in os.listdir(carpeta_prueba)
        if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))
    ]

    if not imagenes:
        print(f"Mete capturas de pantalla en '{carpeta_prueba}' y vuelve a correr este script.")
    else:
        for nombre_archivo in imagenes:
            ruta_test = os.path.join(carpeta_prueba, nombre_archivo)
            print(f"\n{'='*50}")
            print(f"Analizando: {nombre_archivo}")
            texto = extraer_texto_imagen(ruta_test)
            print("--- TEXTO EXTRAÍDO ---")
            print(texto if texto else "[Sin texto detectado]")
