# Guía de Variables y Semillas del Proyecto

## Resumen del Flujo de Datos

```
Usuario (app.py) → config.py → generator.py → calculations.py → Resultados
                      ↓
                 Semilla (seed)
```

---

## 1. SEMILLAS PARA NÚMEROS PSEUDOALEATORIOS

### 1.1 Configuración en la Interfaz (app.py)

**Ubicación:** `app.py`, líneas 70-76

```python
seed = st.sidebar.number_input(
    "Seed para reproducibilidad:",
    min_value=0,
    value=42,        # ← VALOR POR DEFECTO DE LA SEMILLA
    step=1
)
```

**Características:**
- **Valor por defecto:** 42
- **Rango permitido:** 0 a infinito
- **Propósito:** Garantizar reproducibilidad de resultados
- **Ubicación en interfaz:** Panel lateral (sidebar)

### 1.2 Uso de la Semilla en la Simulación

**Ubicación:** `app.py`, líneas 107-109

```python
df_resultados = generar_simulacion(
    n_iteraciones=n_simulaciones,
    seed=seed    # ← Se pasa la semilla configurada por el usuario
)
```

### 1.3 Aplicación de Semillas en el Generador

**Ubicación:** `modules/generator.py`, líneas 67-100

```python
def generar_simulacion(n_iteraciones, seed=42):
    # Generador para PREVALENCIA
    gen_prevalencia = GeneradorNormalTruncada(
        mu=params_prev["mu"],
        sigma=params_prev["sigma"],
        lower=params_prev["lower"],
        upper=params_prev["upper"],
        seed=seed    # ← Semilla para prevalencia
    )

    # Generador para RIESGO RELATIVO
    gen_rr = GeneradorNormalTruncada(
        mu=params_rr["mu"],
        sigma=params_rr["sigma"],
        lower=params_rr["lower"],
        upper=params_rr["upper"],
        seed=seed + 1    # ← Semilla diferente (seed+1) para RR
    )
```

**¿Por qué seed + 1 para RR?**
- Se usa `seed + 1` para el generador de Riesgo Relativo
- Esto garantiza que las dos distribuciones sean independientes
- Si usáramos la misma semilla, ambas generarían la misma secuencia

### 1.4 Implementación Interna de la Semilla

**Ubicación:** `modules/generator.py`, líneas 26-43

```python
class GeneradorNormalTruncada:
    def __init__(self, mu, sigma, lower, upper, seed=None):
        self.mu = mu
        self.sigma = sigma
        self.lower = lower
        self.upper = upper

        if seed is not None:
            np.random.seed(seed)    # ← Aquí se establece la semilla en NumPy

        # Parámetros normalizados para scipy
        self.a = (lower - mu) / sigma
        self.b = (upper - mu) / sigma
```

**Función de la semilla:**
- `np.random.seed(seed)` inicializa el generador de números aleatorios de NumPy
- Con la misma semilla, siempre se generarán los mismos números
- Esto hace que los resultados sean **reproducibles**

---

## 2. VARIABLES PRINCIPALES DEL PROYECTO

### 2.1 Variables de Entrada (Datos Demográficos)

**Ubicación:** `config.py`, líneas 6-11

```python
DATOS_DEMOGRAFICOS = {
    "poblacion_base": 2703711,           # Población total 20+ años en Oaxaca
    "tasa_mortalidad": 11.0,             # Por cada 10,000 habitantes
    "casos_totales_diabetes": 432581,    # Total de casos de diabetes
    "muertes_totales": 2971              # Total de muertes por diabetes
}
```

**Descripción de cada variable:**

| Variable | Valor | Significado |
|----------|-------|-------------|
| `poblacion_base` | 2,703,711 | Población total de 20+ años en Oaxaca |
| `tasa_mortalidad` | 11.0 | Tasa de mortalidad por diabetes (por 10,000 hab.) |
| `casos_totales_diabetes` | 432,581 | Total de casos de diabetes en la población |
| `muertes_totales` | 2,971 | Total de muertes anuales por diabetes |

**¿Dónde se usan?**
- `modules/generator.py`, líneas 81-83
- Se extraen al inicio de la función `generar_simulacion()`

### 2.2 Variables de Distribuciones (Parámetros de Monte Carlo)

**Ubicación:** `config.py`, líneas 21-36

```python
FORMULAS_PARAMETROS = {
    "prevalencia": {
        "mu": 0.825,        # Media de la distribución
        "sigma": 0.03,      # Desviación estándar
        "lower": 0.70,      # Límite inferior (truncamiento)
        "upper": 0.95,      # Límite superior (truncamiento)
        "description": "Prevalencia de consumo de bebidas azucaradas"
    },
    "rr_diabetes": {
        "mu": 1.37,         # Media del Riesgo Relativo
        "sigma": 0.122,     # Desviación estándar
        "lower": 1.15,      # Límite inferior del IC 95%
        "upper": 1.63,      # Límite superior del IC 95%
        "description": "Riesgo Relativo (IC 95% de meta-análisis Imamura 2015)"
    }
}
```

#### 2.2.1 Parámetros de PREVALENCIA

| Parámetro | Valor | Significado |
|-----------|-------|-------------|
| `mu` | 0.825 | Proporción promedio de población que consume bebidas azucaradas (82.5%) |
| `sigma` | 0.03 | Incertidumbre estadística en la prevalencia |
| `lower` | 0.70 | Límite inferior plausible (70%) |
| `upper` | 0.95 | Límite superior plausible (95%) |

**Interpretación:**
- En promedio, el 82.5% de la población consume bebidas azucaradas
- La distribución se trunca entre 70% y 95% (valores extremos no plausibles)

#### 2.2.2 Parámetros de RIESGO RELATIVO (RR)

| Parámetro | Valor | Significado |
|-----------|-------|-------------|
| `mu` | 1.37 | Riesgo relativo promedio de desarrollar diabetes |
| `sigma` | 0.122 | Incertidumbre en el RR |
| `lower` | 1.15 | Límite inferior del intervalo de confianza 95% |
| `upper` | 1.63 | Límite superior del intervalo de confianza 95% |

**Interpretación:**
- Las personas que consumen bebidas azucaradas tienen 1.37 veces más riesgo de diabetes
- El IC 95% del meta-análisis es [1.15, 1.63]
- Fuente: Imamura et al. (2015), BMJ

**¿Dónde se usan?**
- `modules/generator.py`, líneas 79-80
- Se extraen al inicio de `generar_simulacion()`
- Se pasan a los generadores de números aleatorios (líneas 86-100)

---

## 3. VARIABLES CALCULADAS (Resultados)

### 3.1 Flujo de Cálculo

**Ubicación:** `modules/generator.py`, líneas 108-140

```python
for i in range(n_iteraciones):
    prevalencia = prevalencia_array[i]    # Variable aleatoria 1
    rr = rr_array[i]                      # Variable aleatoria 2

    # FÓRMULA 1: RR Individual
    rr_individual = formula_1_rr_individual(rr)

    # FÓRMULA 2: Población Expuesta y No Expuesta
    poblaciones = formula_2_poblacion(poblacion_base, prevalencia)
    pob_expuesta = poblaciones["expuesta"]
    pob_no_expuesta = poblaciones["no_expuesta"]

    # FÓRMULA 3: Suma RR
    suma_rr = formula_3_suma_rr(pob_expuesta, rr_individual, pob_no_expuesta)

    # FÓRMULA 4: RR Promedio
    rr_promedio = formula_4_rr_promedio(suma_rr, poblacion_base)

    # FÓRMULA 5: FAP (Variable clave)
    fap = formula_5_fap(rr_promedio)

    # FÓRMULA 6: Casos Atribuibles
    casos_atribuibles = formula_6_casos_atribuibles(fap, casos_totales)

    # FÓRMULA 7: Muertes Atribuibles
    muertes_atribuibles = formula_7_muertes_atribuibles(fap, muertes_totales)
```

### 3.2 Variables de Salida (DataFrame final)

**Ubicación:** `modules/generator.py`, líneas 133-145

El DataFrame `df_resultados` contiene estas **11 columnas**:

| Columna | Tipo | Descripción |
|---------|------|-------------|
| `Iteracion` | int | Número de iteración (1 a n_iteraciones) |
| `Prevalencia_Consumo` | float | Valor aleatorio de prevalencia [0.70-0.95] |
| `RR_Diabetes` | float | Valor aleatorio de RR [1.15-1.63] |
| `RR_Individual` | float | RR ajustado por consumo (Fórmula 1) |
| `Poblacion_Expuesta` | float | Número de personas expuestas (Fórmula 2) |
| `Poblacion_No_Expuesta` | float | Número de personas no expuestas (Fórmula 2) |
| `Suma_RR` | float | Suma ponderada de riesgos (Fórmula 3) |
| `RR_Promedio` | float | Riesgo relativo promedio poblacional (Fórmula 4) |
| `FAP` | float | Fracción Atribuible Poblacional (Fórmula 5) ★★★ |
| `Casos_Atribuibles` | float | Casos de diabetes atribuibles (Fórmula 6) |
| `Muertes_Atribuibles` | float | Muertes atribuibles (Fórmula 7) |

**Variable más importante:** `FAP` (Fracción Atribuible Poblacional)
- Representa el % de casos atribuibles al consumo de bebidas azucaradas
- Es el resultado clave del análisis

---

## 4. PARÁMETROS DE CONTROL DE LA SIMULACIÓN

### 4.1 Número de Simulaciones

**Ubicación:** `app.py`, líneas 61-68

```python
n_simulaciones = st.sidebar.slider(
    "Número de simulaciones:",
    min_value=100,
    max_value=10000,
    value=1000,     # ← VALOR POR DEFECTO
    step=100
)
```

**Características:**
- **Valor por defecto:** 1,000 iteraciones
- **Rango permitido:** 100 a 10,000
- **Propósito:** Controlar la precisión del análisis Monte Carlo
- Más iteraciones = Mayor precisión pero más tiempo de cálculo

### 4.2 Resumen de Parámetros Configurables

| Parámetro | Ubicación en UI | Valor Default | Rango | Propósito |
|-----------|----------------|---------------|-------|-----------|
| `n_simulaciones` | Sidebar | 1,000 | 100-10,000 | Precisión del análisis |
| `seed` | Sidebar | 42 | 0-∞ | Reproducibilidad |
| `usar_defecto` | Sidebar | True | Checkbox | Usar parámetros predefinidos |
| `validar_estadisticas` | Sidebar | True | Checkbox | Aplicar tests de normalidad |

---

## 5. DIAGRAMA DE FLUJO DE VARIABLES

```
┌─────────────────────────────────────────────────────────────┐
│                        USUARIO                               │
│  Configura: n_simulaciones (1000) y seed (42)              │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                      CONFIG.PY                               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ DATOS_DEMOGRAFICOS:                                  │   │
│  │  - poblacion_base: 2,703,711                        │   │
│  │  - casos_totales_diabetes: 432,581                  │   │
│  │  - muertes_totales: 2,971                           │   │
│  └─────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ FORMULAS_PARAMETROS:                                 │   │
│  │  - prevalencia: mu=0.825, sigma=0.03, [0.70-0.95]  │   │
│  │  - rr_diabetes: mu=1.37, sigma=0.122, [1.15-1.63]  │   │
│  └─────────────────────────────────────────────────────┘   │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    GENERATOR.PY                              │
│  1. Crear generador de Prevalencia (seed = 42)             │
│  2. Crear generador de RR (seed = 43)                      │
│                                                              │
│  Para cada iteración (i = 1 hasta 1000):                   │
│    a) Generar prevalencia[i] ~ Normal_truncada(0.825, 0.03)│
│    b) Generar rr[i] ~ Normal_truncada(1.37, 0.122)         │
│    c) Calcular 7 fórmulas epidemiológicas                  │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   CALCULATIONS.PY                            │
│  Fórmula 1: RR_individual = exp(ln(RR) × 0.75)            │
│  Fórmula 2: Pob_expuesta = Poblacion × Prevalencia        │
│  Fórmula 3: Suma_RR = Pob_exp×RR + Pob_no_exp×1           │
│  Fórmula 4: RR_promedio = Suma_RR / Poblacion             │
│  Fórmula 5: FAP = 1 - (1/RR_promedio)        ★ CLAVE ★    │
│  Fórmula 6: Casos_atribuibles = FAP × 432,581             │
│  Fórmula 7: Muertes_atribuibles = FAP × 2,971             │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                 RESULTADOS (DataFrame)                       │
│  1000 filas × 11 columnas                                   │
│  - Prevalencia_Consumo, RR_Diabetes, FAP, etc.            │
│                                                              │
│  Estadísticas calculadas:                                   │
│  - Casos atribuibles: ~77,921 (IC 95%: 38,961-116,881)    │
│  - Muertes atribuibles: ~535 (IC 95%: 268-802)            │
│  - FAP promedio: ~18.01%                                    │
└─────────────────────────────────────────────────────────────┘
```

---

## 6. CÓMO EXPLICAR EL FUNCIONAMIENTO

### Para explicar la SEMILLA:

"La semilla (seed) es un número inicial que controla la generación de números pseudoaleatorios.
- Usamos **seed = 42** por defecto
- Si ejecutas el análisis dos veces con la misma semilla, obtendrás **exactamente los mismos resultados**
- Esto es importante para **reproducibilidad científica**
- Internamente, usamos dos semillas: **42 para prevalencia** y **43 para riesgo relativo** (para que sean independientes)"

### Para explicar las VARIABLES:

"El análisis tiene tres tipos de variables:

1. **Variables de entrada fijas** (en `config.py`):
   - Población base: 2,703,711 personas
   - Casos totales de diabetes: 432,581
   - Muertes totales: 2,971

2. **Variables aleatorias** (generadas en cada simulación):
   - Prevalencia de consumo: varía entre 70% y 95% (promedio 82.5%)
   - Riesgo relativo: varía entre 1.15 y 1.63 (promedio 1.37)

3. **Variables calculadas** (resultados de las 7 fórmulas):
   - FAP (Fracción Atribuible Poblacional): ~18%
   - Casos atribuibles: ~77,921
   - Muertes atribuibles: ~535"

### Para explicar el FLUJO:

"El programa funciona así:

1. El usuario configura número de simulaciones (ej: 1000) y semilla (ej: 42)
2. Se lee la configuración de `config.py` (población, parámetros de distribuciones)
3. Se generan 1000 valores aleatorios de prevalencia y 1000 de RR
4. Para cada par de valores, se calculan las 7 fórmulas epidemiológicas
5. Se obtienen 1000 resultados de FAP, casos y muertes atribuibles
6. Se calculan estadísticas: media, mediana, IC 95%, etc.
7. Se muestran gráficos y se permite exportar los resultados"

---

## 7. ARCHIVOS DE REFERENCIA RÁPIDA

| Archivo | Contiene | Líneas clave |
|---------|----------|--------------|
| `config.py` | Variables demográficas y parámetros | 6-36 |
| `app.py` | Configuración de seed y n_simulaciones | 61-76, 107-109 |
| `modules/generator.py` | Aplicación de semillas y generación | 26-43, 67-100 |
| `modules/calculations.py` | Las 7 fórmulas epidemiológicas | Todo el archivo |

---

**Última actualización:** 2024
**Versión:** 1.0
