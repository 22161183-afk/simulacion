"""
Configuración y constantes del proyecto de análisis Monte Carlo
Diabetes atribuible a bebidas azucaradas en Oaxaca
"""

DATOS_DEMOGRAFICOS = {
    "poblacion_base": 2703711,
    "tasa_mortalidad": 11.0,  # por 10,000
    "casos_totales_diabetes": 432581,
    "muertes_totales": 2971
}

GRUPOS_EDAD = {
    "20-29": {"poblacion": 638913, "prevalencia": 0.045},
    "30-39": {"poblacion": 558178, "prevalencia": 0.045},
    "40-49": {"poblacion": 483743, "prevalencia": 0.228},
    "50-59": {"poblacion": 436140, "prevalencia": 0.228},
    "60+": {"poblacion": 586737, "prevalencia": 0.288}
}

FORMULAS_PARAMETROS = {
    "prevalencia": {
        "mu": 0.825,
        "sigma": 0.03,
        "lower": 0.70,
        "upper": 0.95,
        "description": "Prevalencia de consumo de bebidas azucaradas"
    },
    "rr_diabetes": {
        "mu": 1.37,
        "sigma": 0.122,
        "lower": 1.15,
        "upper": 1.63,
        "description": "Riesgo Relativo (IC 95% de meta-análisis Imamura 2015)"
    }
}

COLORES = {
    "primary": "#2E86AB",      # Azul profesional
    "success": "#06A77D",      # Verde
    "warning": "#D62828",      # Rojo
    "info": "#F77F00",         # Naranja
    "bg_light": "#F8F9FA",
    "border": "#E0E0E0"
}

REFERENCIAS = {
    "imamura": "Imamura et al. (2015). BMJ, 351, h3576",
    "enigh": "ENIGH 2020 (INEGI)",
    "ensanut": "ENSANUT 2020-COVID",
    "rodriguez": "Rodriguez Cairoli et al. (2023)"
}
