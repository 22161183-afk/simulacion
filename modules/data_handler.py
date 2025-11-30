"""
Módulo para manejo de datos: carga, procesamiento y exportación
"""
import pandas as pd
import numpy as np
from datetime import datetime
from io import BytesIO


def cargar_archivo_excel(archivo):
    """
    Carga datos desde archivo Excel

    Args:
        archivo: Objeto UploadedFile de Streamlit

    Returns:
        DataFrame con los datos cargados

    Raises:
        ValueError: Si el archivo no tiene el formato correcto
    """
    try:
        df = pd.read_excel(archivo)

        # Validar columnas requeridas
        columnas_requeridas = [
            "Prevalencia_Consumo",
            "RR_Diabetes"
        ]

        columnas_faltantes = [col for col in columnas_requeridas
                             if col not in df.columns]

        if columnas_faltantes:
            raise ValueError(
                f"Columnas faltantes: {', '.join(columnas_faltantes)}"
            )

        return df

    except Exception as e:
        raise ValueError(f"Error al cargar archivo: {str(e)}")


def procesar_datos_usuario(df_usuario):
    """
    Valida y procesa datos cargados por el usuario

    Args:
        df_usuario: DataFrame con datos del usuario

    Returns:
        DataFrame procesado y validado

    Raises:
        ValueError: Si los datos no son válidos
    """
    # Validar rangos
    if df_usuario["Prevalencia_Consumo"].min() < 0 or \
       df_usuario["Prevalencia_Consumo"].max() > 1:
        raise ValueError(
            "Prevalencia debe estar entre 0 y 1"
        )

    if df_usuario["RR_Diabetes"].min() < 1:
        raise ValueError(
            "Riesgo Relativo debe ser >= 1"
        )

    # Eliminar valores nulos
    df_limpio = df_usuario.dropna()

    if len(df_limpio) < 100:
        raise ValueError(
            "Se requieren al menos 100 observaciones válidas"
        )

    return df_limpio


def exportar_csv(df_resultados):
    """
    Exporta resultados a formato CSV

    Args:
        df_resultados: DataFrame con resultados

    Returns:
        BytesIO con el contenido CSV
    """
    buffer = BytesIO()
    df_resultados.to_csv(buffer, index=False, encoding='utf-8')
    buffer.seek(0)
    return buffer


def exportar_excel(df_resultados, df_estadisticas=None):
    """
    Exporta resultados a formato Excel con múltiples hojas

    Args:
        df_resultados: DataFrame con resultados de simulación
        df_estadisticas: DataFrame con estadísticas (opcional)

    Returns:
        BytesIO con el contenido Excel
    """
    buffer = BytesIO()

    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        # Hoja 1: Resultados completos
        df_resultados.to_excel(
            writer,
            sheet_name='Resultados',
            index=False
        )

        # Hoja 2: Estadísticas (si se proporciona)
        if df_estadisticas is not None:
            df_estadisticas.to_excel(
                writer,
                sheet_name='Estadisticas',
                index=False
            )

        # Hoja 3: Resumen
        resumen = generar_resumen_estadistico(df_resultados)
        resumen.to_excel(
            writer,
            sheet_name='Resumen',
            index=False
        )

    buffer.seek(0)
    return buffer


def generar_resumen_estadistico(df_resultados):
    """
    Calcula tabla de estadísticas descriptivas

    Args:
        df_resultados: DataFrame con resultados

    Returns:
        DataFrame con estadísticas resumidas
    """
    variables_principales = [
        "Prevalencia_Consumo",
        "RR_Diabetes",
        "FAP",
        "Casos_Atribuibles",
        "Muertes_Atribuibles"
    ]

    resumen = []

    for var in variables_principales:
        if var in df_resultados.columns:
            datos = df_resultados[var]

            resumen.append({
                "Variable": var,
                "n": len(datos),
                "Media": np.mean(datos),
                "Mediana": np.median(datos),
                "Desv_Std": np.std(datos),
                "Min": np.min(datos),
                "Max": np.max(datos),
                "P2.5": np.percentile(datos, 2.5),
                "P97.5": np.percentile(datos, 97.5),
                "CV_%": (np.std(datos) / np.mean(datos)) * 100
            })

    return pd.DataFrame(resumen)


def generar_nombre_archivo(extension="csv"):
    """
    Genera nombre de archivo con timestamp

    Args:
        extension: Extensión del archivo (csv, xlsx, pdf)

    Returns:
        String con nombre de archivo
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"resultados_diabetes_oaxaca_{timestamp}.{extension}"


def validar_parametros_entrada(params):
    """
    Valida parámetros de entrada del usuario

    Args:
        params: Diccionario con parámetros

    Returns:
        Tuple (es_valido, mensaje_error)
    """
    # Validar población base
    if params.get("poblacion_base", 0) <= 0:
        return False, "Población base debe ser mayor a 0"

    # Validar parámetros de prevalencia
    if "prevalencia_mu" in params:
        if not (0 < params["prevalencia_mu"] < 1):
            return False, "Media de prevalencia debe estar entre 0 y 1"

    # Validar parámetros de RR
    if "rr_mu" in params:
        if params["rr_mu"] < 1:
            return False, "Media de RR debe ser >= 1"

    # Validar número de simulaciones
    if "n_simulaciones" in params:
        if not (100 <= params["n_simulaciones"] <= 10000):
            return False, "Número de simulaciones debe estar entre 100 y 10,000"

    return True, ""
