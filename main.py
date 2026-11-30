import os
from dotenv import load_dotenv
from src.ocr_extractor import extraer_texto_imagen
from src.llm_classifier import clasificar_texto_captura
from src.file_manager import mover_y_registrar

load_dotenv()

CARPETA_ENTRADA = "screenshots_entrada"
CARPETA_SALIDA = "screenshots_organizados"
EXTENSIONES_VALIDAS = (".png", ".jpg", ".jpeg", ".webp")


def procesar_lote():
    os.makedirs(CARPETA_ENTRADA, exist_ok=True)
    os.makedirs(CARPETA_SALIDA, exist_ok=True)

    archivos = [
        f for f in os.listdir(CARPETA_ENTRADA)
        if f.lower().endswith(EXTENSIONES_VALIDAS)
    ]

    if not archivos:
        print(f"No hay imágenes pendientes en '{CARPETA_ENTRADA}'.")
        return

    proveedor = os.getenv("LLM_PROVIDER", "local")
    print(f"\nIniciando clasificación de {len(archivos)} imágenes usando proveedor: [{proveedor.upper()}]")
    print("=" * 60)

    for indice, nombre_archivo in enumerate(archivos, start=1):
        ruta_origen = os.path.join(CARPETA_ENTRADA, nombre_archivo)
        print(f"\n[{indice}/{len(archivos)}] Procesando: {nombre_archivo}")

        # Paso 1: Extraer texto con OCR local
        texto_ocr = extraer_texto_imagen(ruta_origen)

        # Paso 2: Clasificar semánticamente con el LLM
        resultado = clasificar_texto_captura(texto_ocr)
        print(f"   -> Categoría : {resultado['categoria']}")
        print(f"   -> Nuevo nombre: {resultado['nombre_sugerido']}")
        print(f"   -> Resumen   : {resultado['descripcion']}")

        # Paso 3: Mover archivo y guardar log en CSV
        ruta_final = mover_y_registrar(
            ruta_origen=ruta_origen,
            carpeta_base_salida=CARPETA_SALIDA,
            clasificacion=resultado,
            proveedor_llm=proveedor
        )
        print(f"   -> Guardado en: {ruta_final}")

    print("\n" + "=" * 60)
    print("Proceso finalizado. Revisa la carpeta 'screenshots_organizados' y 'historial_clasificacion.csv'.")


if __name__ == "__main__":
    procesar_lote()
