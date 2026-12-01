import os
import json
import re
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

CATEGORIAS_PERMITIDAS = [
    "Codigo_y_Errores",
    "Comprobantes_y_Pagos",
    "Documentacion_y_Estudio",
    "Redes_y_Entretenimiento",
    "Conversaciones_y_Notas",
    "Otros"
]


def _obtener_cliente_y_modelo() -> tuple[OpenAI, str]:
    """Configura el cliente OpenAI según el proveedor elegido en .env."""
    proveedor = os.getenv("LLM_PROVIDER", "local").strip().lower()

    if proveedor == "deepseek":
        cliente = OpenAI(
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            base_url="https://api.deepseek.com"
        )
        return cliente, "deepseek-chat"

    elif proveedor == "local":
        cliente = OpenAI(
            api_key="no-necesaria-en-local",
            base_url=os.getenv("LOCAL_BASE_URL", "http://localhost:8080/v1")
        )
        modelo = os.getenv("LOCAL_MODEL_NAME", "qwen3.5")
        return cliente, modelo

    else:
        raise ValueError(f"Proveedor no válido en .env: '{proveedor}'. Usa 'local' o 'deepseek'.")


def _limpiar_json(respuesta_cruda: str) -> dict:
    """Extrae y parsea el JSON incluso si el modelo añade texto o etiquetas markdown."""
    texto = respuesta_cruda.strip()
    # Eliminar bloques ```json ... ``` si el modelo local los incluye
    texto = re.sub(r"^```(?:json)?\s*", "", texto)
    texto = re.sub(r"\s*```$", "", texto)
    return json.loads(texto)


def clasificar_texto_captura(texto_ocr: str) -> dict:
    """
    Envía el texto extraído por OCR al LLM y devuelve un diccionario con:
    - categoria
    - nombre_sugerido (snake_case, sin extensión)
    - descripcion
    """
    if not texto_ocr or len(texto_ocr.strip()) < 5:
        return {
            "categoria": "Imagenes_Sin_Texto",
            "nombre_sugerido": "captura_sin_texto",
            "descripcion": "Imagen sin texto legible detectado por OCR."
        }

    cliente, modelo = _obtener_cliente_y_modelo()

    system_prompt = f"""Eres un sistema automatizado de clasificación documental.
Analiza el texto extraído por OCR de una captura de pantalla (ten en cuenta que el OCR puede tener errores tipográficos o ruido de interfaz como hora y batería).

Debes responder ÚNICAMENTE con un objeto JSON válido con exactamente estas 3 llaves:
1. "categoria": Debe ser UNA de las siguientes opciones exactas: {json.dumps(CATEGORIAS_PERMITIDAS)}
2. "nombre_sugerido": Un nombre de archivo corto, descriptivo, en español, usando solo minúsculas y guiones bajos (snake_case), sin extensión ni caracteres especiales (ej. "tira_comica_mafalda_tortuga").
3. "descripcion": Una oración breve (máximo 15 palabras) explicando qué contiene la captura.

No incluyas explicaciones fuera del JSON."""

    try:
        response = cliente.chat.completions.create(
            model=modelo,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Texto OCR de la captura:\n\n{texto_ocr[:3000]}"}
            ],
            temperature=0.1,
            response_format={"type": "json_object"}
        )

        contenido = response.choices[0].message.content
        resultado = _limpiar_json(contenido)

        # Validación de seguridad por si el modelo inventa una categoría fuera de la lista
        if resultado.get("categoria") not in CATEGORIAS_PERMITIDAS:
            resultado["categoria"] = "Otros"

        return resultado

    except Exception as e:
        print(f"Error al clasificar con LLM ({os.getenv('LLM_PROVIDER')}): {e}")
        return {
            "categoria": "Error_Clasificacion",
            "nombre_sugerido": "captura_no_clasificada",
            "descripcion": f"Fallo en la inferencia: {str(e)[:60]}"
        }


# Bloque de prueba rápida
if __name__ == "__main__":
    texto_ejemplo = """
    2:47 AM
    ://imgur.com
    ESTÁ PENSANDO SI CONVIENE SALIR O NO
    TODTUGA! TORRRTUGA! LA PATEO?
    """
    print(f"Probando clasificación con proveedor: {os.getenv('LLM_PROVIDER')}...")
    resultado = clasificar_texto_captura(texto_ejemplo)
    print(json.dumps(resultado, indent=2, ensure_ascii=False))
