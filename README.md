# Smart Screenshot Classifier (OCR + LLM Pipeline)

Sistema automatizado de clasificación, renombrado y auditoría documental de capturas de pantalla mediante una arquitectura híbrida en dos etapas: extracción local de texto (OCR) y clasificación semántica estructurada (JSON Mode) compatible con modelos locales (`llama.cpp` / Qwen) y APIs remotas (`DeepSeek`).

## Arquitectura del Sistema

1. **Extracción Local (`src/ocr_extractor.py`):** Procesa imágenes (`.png`, `.jpg`, `.jpeg`, `.webp`) de forma privada y sin costo de API mediante `EasyOCR` (español/inglés).
2. **Clasificación Semántica (`src/llm_classifier.py`):** Analiza el texto extraído (tolerando ruido de interfaz o errores tipográficos del OCR) y fuerza una salida JSON estricta con categoría, nombre descriptivo en `snake_case` y resumen ejecutivo. Incluye interruptor dinámico (`LLM_PROVIDER`) para alternar entre inferencia local y nube.
3. **Gestión Documental y Auditoría (`src/file_manager.py`):** Organiza los archivos en directorios por categoría, previene colisiones de nombres con sufijos incrementales y registra cada movimiento en `historial_clasificacion.csv`.

## Estructura del Proyecto

```text
smart-screenshot-classifier/
├── .env                  # Configuración de proveedor (local / deepseek) y credenciales
├── .gitignore            # Exclusión de claves, caché y datos personales
├── requirements.txt      # Dependencias del proyecto
├── main.py               # Orquestador del procesamiento por lotes
└── src/
    ├── ocr_extractor.py  # Módulo de visión / OCR local
    ├── llm_classifier.py # Cliente LLM desacoplado con validación JSON
    └── file_manager.py   # Renombrado seguro y bitácora CSV
```

## Ejemplo de Ejecución

Salida real procesando un lote de capturas de pantalla mediante inferencia remota:

![Demostración de ejecución en terminal](assets/demo_terminal_local.png)

Salida real procesando un lote de capturas de pantalla mediante consumo de API para inferencia remota:

![Demostración de ejecución en terminal](assets/demo_terminal_deepseek.png)

## Instalación y Uso

1. Clonar el repositorio e instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```
2. Configurar el archivo `.env` en la raíz:
   ```env
   LLM_PROVIDER=local
   LOCAL_BASE_URL=http://localhost:8080/v1
   LOCAL_MODEL_NAME=qwen3.5
   DEEPSEEK_API_KEY=tu_api_key
   ```
3. Colocar las capturas en `screenshots_entrada/` y ejecutar:
   ```bash
   python main.py
   ```
