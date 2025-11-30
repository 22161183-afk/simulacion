"""
Implementación de las 7 fórmulas del análisis epidemiológico
Cálculo de FAP y casos atribuibles a bebidas azucaradas
"""
import numpy as np
from scipy import stats


def formula_1_rr_individual(rr, consumo=0.75):
    """
    Fórmula 1: Riesgo Relativo Individual
    RR_individual = exp(ln(RR) × consumo)

    Args:
        rr: Riesgo relativo del meta-análisis
        consumo: Proporción de consumo (default 0.75 = 75%)

    Returns:
        Riesgo relativo individual ajustado por consumo
    """
    return np.exp(np.log(rr) * consumo)


def formula_2_poblacion(poblacion_base, prevalencia):
    """
    Fórmula 2: Población Expuesta y No Expuesta
    Población_expuesta = Población_base × Prevalencia
    Población_no_expuesta = Población_base × (1 - Prevalencia)

    Args:
        poblacion_base: Población total de referencia
        prevalencia: Proporción de población expuesta

    Returns:
        Diccionario con población expuesta y no expuesta
    """
    expuesta = poblacion_base * prevalencia
    no_expuesta = poblacion_base * (1 - prevalencia)
    return {"expuesta": expuesta, "no_expuesta": no_expuesta}


def formula_3_suma_rr(poblacion_expuesta, rr_individual, poblacion_no_expuesta):
    """
    Fórmula 3: Suma Ponderada de Riesgos
    Suma_RR = (Pob_expuesta × RR_individual) + (Pob_no_expuesta × 1.0)

    Args:
        poblacion_expuesta: Número de personas expuestas
        rr_individual: Riesgo relativo individual
        poblacion_no_expuesta: Número de personas no expuestas

    Returns:
        Suma ponderada de riesgos
    """
    return (poblacion_expuesta * rr_individual) + (poblacion_no_expuesta * 1.0)


def formula_4_rr_promedio(suma_rr, poblacion_base):
    """
    Fórmula 4: Riesgo Relativo Promedio
    RR_promedio = Suma_RR / Población_base

    Args:
        suma_rr: Suma ponderada de riesgos
        poblacion_base: Población total

    Returns:
        Riesgo relativo promedio poblacional
    """
    return suma_rr / poblacion_base


def formula_5_fap(rr_promedio):
    """
    Fórmula 5: Fracción Atribuible Poblacional (FAP)
    FAP = 1 - (1 / RR_promedio)

    Esta es la fórmula principal que determina el porcentaje de casos
    atribuibles al factor de riesgo en la población.

    Args:
        rr_promedio: Riesgo relativo promedio poblacional

    Returns:
        Fracción atribuible poblacional (entre 0 y 1)
    """
    return 1 - (1 / rr_promedio)


def formula_6_casos_atribuibles(fap, casos_totales):
    """
    Fórmula 6: Casos Atribuibles
    Casos_atribuibles = FAP × Casos_totales

    Args:
        fap: Fracción atribuible poblacional
        casos_totales: Total de casos de la enfermedad

    Returns:
        Número de casos atribuibles al factor de riesgo
    """
    return fap * casos_totales


def formula_7_muertes_atribuibles(fap, muertes_totales):
    """
    Fórmula 7: Muertes Atribuibles
    Muertes_atribuibles = FAP × Muertes_totales

    Args:
        fap: Fracción atribuible poblacional
        muertes_totales: Total de muertes por la enfermedad

    Returns:
        Número de muertes atribuibles al factor de riesgo
    """
    return fap * muertes_totales


def validar_distribuciones(data_dict):
    """
    Realiza validación estadística de las distribuciones generadas

    Aplica tres pruebas de normalidad:
    - Shapiro-Wilk: Potente para muestras pequeñas
    - Kolmogorov-Smirnov: Sensible a diferencias en colas
    - D'Agostino-Pearson: Basado en asimetría y curtosis

    Args:
        data_dict: Diccionario con arrays de datos {nombre: array}

    Returns:
        DataFrame con resultados de las pruebas estadísticas
    """
    resultados = []

    for nombre, datos in data_dict.items():
        # Estadísticas descriptivas
        media = np.mean(datos)
        mediana = np.median(datos)
        std = np.std(datos)
        minimo = np.min(datos)
        maximo = np.max(datos)
        ci_95 = np.percentile(datos, [2.5, 97.5])

        # Pruebas de normalidad
        shapiro_stat, shapiro_p = stats.shapiro(datos)
        ks_stat, ks_p = stats.kstest(datos, 'norm',
                                     args=(media, std))
        dagostino_stat, dagostino_p = stats.normaltest(datos)

        resultados.append({
            "Variable": nombre,
            "n": len(datos),
            "Media": media,
            "Mediana": mediana,
            "Std": std,
            "Min": minimo,
            "Max": maximo,
            "IC_95_inferior": ci_95[0],
            "IC_95_superior": ci_95[1],
            "Shapiro_W": shapiro_stat,
            "Shapiro_p": shapiro_p,
            "KS_stat": ks_stat,
            "KS_p": ks_p,
            "DAgostino_stat": dagostino_stat,
            "DAgostino_p": dagostino_p,
            "Es_Normal": shapiro_p > 0.05
        })

    import pandas as pd
    return pd.DataFrame(resultados)
