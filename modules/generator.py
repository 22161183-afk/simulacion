"""
Generador de datos con distribución normal truncada
Implementa simulación Monte Carlo para análisis de diabetes
"""
import numpy as np
import pandas as pd
from scipy import stats
from config import DATOS_DEMOGRAFICOS, FORMULAS_PARAMETROS
from modules.calculations import (
    formula_1_rr_individual,
    formula_2_poblacion,
    formula_3_suma_rr,
    formula_4_rr_promedio,
    formula_5_fap,
    formula_6_casos_atribuibles,
    formula_7_muertes_atribuibles
)


class GeneradorNormalTruncada:
    """
    Genera valores aleatorios siguiendo distribución normal truncada
    para simulaciones Monte Carlo
    """

    def __init__(self, mu, sigma, lower, upper, seed=None):
        """
        Inicializa el generador

        Args:
            mu: Media de la distribución normal
            sigma: Desviación estándar
            lower: Límite inferior de truncamiento
            upper: Límite superior de truncamiento
            seed: Semilla para reproducibilidad
        """
        self.mu = mu
        self.sigma = sigma
        self.lower = lower
        self.upper = upper

        if seed is not None:
            np.random.seed(seed)

        # Calcular parámetros normalizados para scipy
        self.a = (lower - mu) / sigma
        self.b = (upper - mu) / sigma

    def generar(self, n):
        """
        Genera n valores de distribución normal truncada

        Args:
            n: Número de valores a generar

        Returns:
            Array numpy con n valores
        """
        return stats.truncnorm.rvs(
            self.a, self.b,
            loc=self.mu,
            scale=self.sigma,
            size=n
        )


def generar_simulacion(n_iteraciones, seed=42):
    """
    Genera simulación completa Monte Carlo con todas las columnas calculadas

    Args:
        n_iteraciones: Número de iteraciones de Monte Carlo
        seed: Semilla para reproducibilidad

    Returns:
        DataFrame con todas las variables simuladas
    """
    # Parámetros desde config
    params_prev = FORMULAS_PARAMETROS["prevalencia"]
    params_rr = FORMULAS_PARAMETROS["rr_diabetes"]
    poblacion_base = DATOS_DEMOGRAFICOS["poblacion_base"]
    casos_totales = DATOS_DEMOGRAFICOS["casos_totales_diabetes"]
    muertes_totales = DATOS_DEMOGRAFICOS["muertes_totales"]

    # Generar valores aleatorios truncados
    gen_prevalencia = GeneradorNormalTruncada(
        mu=params_prev["mu"],
        sigma=params_prev["sigma"],
        lower=params_prev["lower"],
        upper=params_prev["upper"],
        seed=seed
    )

    gen_rr = GeneradorNormalTruncada(
        mu=params_rr["mu"],
        sigma=params_rr["sigma"],
        lower=params_rr["lower"],
        upper=params_rr["upper"],
        seed=seed + 1 if seed else None
    )

    prevalencia_array = gen_prevalencia.generar(n_iteraciones)
    rr_array = gen_rr.generar(n_iteraciones)

    # Calcular todas las columnas usando las fórmulas
    resultados = []

    for i in range(n_iteraciones):
        prevalencia = prevalencia_array[i]
        rr = rr_array[i]

        # Fórmula 1: RR Individual
        rr_individual = formula_1_rr_individual(rr)

        # Fórmula 2: Población Expuesta y No Expuesta
        poblaciones = formula_2_poblacion(poblacion_base, prevalencia)
        pob_expuesta = poblaciones["expuesta"]
        pob_no_expuesta = poblaciones["no_expuesta"]

        # Fórmula 3: Suma RR
        suma_rr = formula_3_suma_rr(pob_expuesta, rr_individual, pob_no_expuesta)

        # Fórmula 4: RR Promedio
        rr_promedio = formula_4_rr_promedio(suma_rr, poblacion_base)

        # Fórmula 5: FAP
        fap = formula_5_fap(rr_promedio)

        # Fórmula 6: Casos Atribuibles
        casos_atribuibles = formula_6_casos_atribuibles(fap, casos_totales)

        # Fórmula 7: Muertes Atribuibles
        muertes_atribuibles = formula_7_muertes_atribuibles(fap, muertes_totales)

        resultados.append({
            "Iteracion": i + 1,
            "Prevalencia_Consumo": prevalencia,
            "RR_Diabetes": rr,
            "RR_Individual": rr_individual,
            "Poblacion_Expuesta": pob_expuesta,
            "Poblacion_No_Expuesta": pob_no_expuesta,
            "Suma_RR": suma_rr,
            "RR_Promedio": rr_promedio,
            "FAP": fap,
            "Casos_Atribuibles": casos_atribuibles,
            "Muertes_Atribuibles": muertes_atribuibles
        })

    return pd.DataFrame(resultados)
