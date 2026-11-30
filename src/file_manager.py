import os
import csv
import shutil
from datetime import datetime


def _generar_ruta_unica(carpeta_destino: str, nombre_base: str, extension: str) -> str:
    """Evita sobrescribir archivos existentes agregando un sufijo numérico si hace falta."""
    fecha_hoy = datetime.now().strftime("%Y-%m-%d")
    nombre_limpio = f"{fecha_hoy}_{nombre_base}{extension}"
    ruta_candidata = os.path.join(carpeta_destino, nombre_limpio)

    contador = 1
    while os.path.exists(ruta_candidata):
        nombre_limpio = f"{fecha_hoy}_{nombre_base}_{contador}{extension}"
        ruta_candidata = os.path.join(carpeta_destino, nombre_limpio)
        contador += 1

    return ruta_candidata


def mover_y_registrar(
    ruta_origen: str,
    carpeta_base_salida: str,
    clasificacion: dict,
    proveedor_llm: str,
    ruta_csv: str = "historial_clasificacion.csv"
) -> str:
    """
    Mueve la imagen a su carpeta de categoría con el nuevo nombre
    y registra la operación en un archivo CSV de auditoría.
    """
    categoria = clasificacion.get("categoria", "Otros")
    nombre_sugerido = clasificacion.get("nombre_sugerido", "captura_sin_nombre")
    descripcion = clasificacion.get("descripcion", "")

    carpeta_categoria = os.path.join(carpeta_base_salida, categoria)
    os.makedirs(carpeta_categoria, exist_ok=True)

    _, extension = os.path.splitext(ruta_origen)
    ruta_destino = _generar_ruta_unica(carpeta_categoria, nombre_sugerido, extension.lower())

    # Copiamos (o movemos) el archivo. Usamos shutil.move para organizar la bandeja de entrada.
    shutil.move(ruta_origen, ruta_destino)

    # Registrar en CSV de auditoría
    archivo_nuevo = not os.path.exists(ruta_csv)
    with open(ruta_csv, mode="a", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        if archivo_nuevo:
            escritor.writerow([
                "timestamp",
                "archivo_original",
                "archivo_nuevo",
                "categoria",
                "descripcion",
                "proveedor_llm"
            ])
        escritor.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            os.path.basename(ruta_origen),
            os.path.basename(ruta_destino),
            categoria,
            descripcion,
            proveedor_llm
        ])

    return ruta_destino
