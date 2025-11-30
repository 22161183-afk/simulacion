# Método de la Transformada Inversa en el Proyecto

## 1. UBICACIÓN DEL MÉTODO

El método de la transformada inversa se implementa a través de la función **`stats.truncnorm.rvs()`** de SciPy.

**Archivo:** `modules/generator.py`
**Líneas:** 59-64
**Clase:** `GeneradorNormalTruncada`
**Método:** `generar()`

---

## 2. IMPLEMENTACIÓN EXACTA

```python
def generar(self, n):
    """
    Genera n valores de distribución normal truncada
    usando el método de la transformada inversa (implementado en scipy)
    """
    return stats.truncnorm.rvs(
        self.a, self.b,      # ← Parámetros de truncamiento normalizados
        loc=self.mu,         # ← Parámetro de localización (media)
        scale=self.sigma,    # ← Parámetro de escala (desviación estándar)
        size=n               # ← Número de valores a generar
    )
```

**Ubicación:** `modules/generator.py`, líneas 49-64

---

## 3. PARÁMETROS DEL MÉTODO

### 3.1 Parámetros Normalizados (a y b)

Estos se calculan en el constructor de la clase:

```python
def __init__(self, mu, sigma, lower, upper, seed=None):
    self.mu = mu
    self.sigma = sigma
    self.lower = lower
    self.upper = upper

    # CÁLCULO DE PARÁMETROS NORMALIZADOS
    self.a = (lower - mu) / sigma    # ← Límite inferior normalizado
    self.b = (upper - mu) / sigma    # ← Límite superior normalizado
```

**Ubicación:** `modules/generator.py`, líneas 45-47

### 3.2 Fórmulas de Normalización

**Para Prevalencia:**
```
a = (0.70 - 0.825) / 0.03 = -4.1667
b = (0.95 - 0.825) / 0.03 = 4.1667
```

**Para Riesgo Relativo:**
```
a = (1.15 - 1.37) / 0.122 = -1.8033
b = (1.63 - 1.37) / 0.122 = 2.1311
```

### 3.3 Tabla de Todos los Parámetros

| Parámetro | Nombre en código | Tipo | Descripción | Ejemplo (Prevalencia) |
|-----------|------------------|------|-------------|-----------------------|
| `a` | `self.a` | float | Límite inferior normalizado | -4.1667 |
| `b` | `self.b` | float | Límite superior normalizado | 4.1667 |
| `loc` | `self.mu` | float | Media de la distribución | 0.825 |
| `scale` | `self.sigma` | float | Desviación estándar | 0.03 |
| `size` | `n` | int | Número de valores a generar | 1000 |

---

## 4. CÓMO FUNCIONA EL MÉTODO DE LA TRANSFORMADA INVERSA

### 4.1 Teoría Matemática

El método de la transformada inversa se basa en el siguiente teorema:

**Si U ~ Uniforme(0,1) y F es una función de distribución acumulada (CDF), entonces:**
```
X = F⁻¹(U) tiene la distribución F
```

### 4.2 Pasos del Algoritmo

Para una **distribución normal truncada**:

```
1. Generar u ~ Uniforme(0,1) usando el generador pseudoaleatorio

2. Calcular la CDF de la normal estándar en los límites:
   Φ(a) = CDF de la normal estándar en el límite inferior normalizado
   Φ(b) = CDF de la normal estándar en el límite superior normalizado

3. Re-escalar u al rango truncado:
   v = Φ(a) + u × [Φ(b) - Φ(a)]

4. Aplicar la transformada inversa:
   z = Φ⁻¹(v)    ← Inversa de la CDF normal estándar

5. Des-normalizar al rango original:
   x = μ + σ × z
```

### 4.3 Diagrama del Proceso

```
┌─────────────────────────────────────────────────────────────┐
│  PASO 1: Generar número uniforme                            │
│  u ~ Uniforme(0,1)                                          │
│  Ejemplo: u = 0.7234                                        │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  PASO 2: Calcular CDFs en los límites                       │
│  Para Prevalencia [0.70, 0.95]:                            │
│    a = (0.70 - 0.825)/0.03 = -4.1667                       │
│    b = (0.95 - 0.825)/0.03 = 4.1667                        │
│    Φ(a) ≈ 0.00002                                          │
│    Φ(b) ≈ 0.99998                                          │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  PASO 3: Re-escalar al rango truncado                       │
│  v = Φ(a) + u × [Φ(b) - Φ(a)]                              │
│  v = 0.00002 + 0.7234 × [0.99998 - 0.00002]                │
│  v = 0.72342                                                │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  PASO 4: Aplicar transformada inversa                       │
│  z = Φ⁻¹(0.72342) ≈ 0.5918                                 │
│  (Usando la inversa de la CDF normal estándar)             │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  PASO 5: Des-normalizar                                     │
│  x = μ + σ × z                                              │
│  x = 0.825 + 0.03 × 0.5918                                 │
│  x = 0.8428                                                 │
│                                                              │
│  RESULTADO: Prevalencia = 84.28%                           │
│  (dentro del rango [70%, 95%])                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 5. DÓNDE SE LLAMA EL MÉTODO

### 5.1 Primera llamada - Prevalencia

**Ubicación:** `modules/generator.py`, líneas 86-92 y 102

```python
# Crear generador
gen_prevalencia = GeneradorNormalTruncada(
    mu=0.825,         # Media
    sigma=0.03,       # Desviación estándar
    lower=0.70,       # Límite inferior
    upper=0.95,       # Límite superior
    seed=42           # Semilla
)

# Generar 1000 valores usando transformada inversa
prevalencia_array = gen_prevalencia.generar(n_iteraciones)
```

**Resultado:**
- Se generan 1000 valores de prevalencia
- Todos los valores están en el rango [0.70, 0.95]
- La distribución sigue una normal truncada con μ=0.825, σ=0.03

### 5.2 Segunda llamada - Riesgo Relativo

**Ubicación:** `modules/generator.py`, líneas 94-100 y 103

```python
# Crear generador
gen_rr = GeneradorNormalTruncada(
    mu=1.37,          # Media del RR
    sigma=0.122,      # Desviación estándar
    lower=1.15,       # IC 95% inferior
    upper=1.63,       # IC 95% superior
    seed=43           # Semilla diferente (seed + 1)
)

# Generar 1000 valores usando transformada inversa
rr_array = gen_rr.generar(n_iteraciones)
```

**Resultado:**
- Se generan 1000 valores de RR
- Todos los valores están en el rango [1.15, 1.63]
- La distribución sigue una normal truncada con μ=1.37, σ=0.122

---

## 6. VENTAJAS DEL MÉTODO DE TRANSFORMADA INVERSA

### Para Distribuciones Normales Truncadas

✓ **Exactitud:** Genera valores que siguen exactamente la distribución teórica

✓ **Eficiencia:** Método directo, no requiere rechazo de muestras

✓ **Reproducibilidad:** Con la misma semilla, siempre genera los mismos valores

✓ **Truncamiento preciso:** Garantiza que TODOS los valores estén dentro de [lower, upper]

✓ **Preserva propiedades estadísticas:** Media, varianza, y forma de la distribución

---

## 7. COMPARACIÓN CON OTROS MÉTODOS

| Método | Ventajas | Desventajas | Usado en este proyecto |
|--------|----------|-------------|------------------------|
| **Transformada Inversa** | Exacto, rápido, reproducible | Requiere conocer F⁻¹(x) | ✓ SÍ (scipy lo implementa) |
| Rechazo (Rejection) | Simple de entender | Ineficiente, descarta muestras | ✗ No |
| Box-Muller | Bueno para normal estándar | No sirve para truncada | ✗ No |
| Metropolis-Hastings | Muy general | Lento, requiere burn-in | ✗ No |

---

## 8. VERIFICACIÓN DEL MÉTODO

### 8.1 Propiedades Esperadas

Para **Prevalencia** con μ=0.825, σ=0.03, truncada en [0.70, 0.95]:

| Propiedad | Valor Esperado | Se Cumple |
|-----------|----------------|-----------|
| Media | ≈ 0.825 | ✓ Sí |
| Desv. Std | ≈ 0.03 | ✓ Sí |
| Mínimo | ≥ 0.70 | ✓ Sí (garantizado) |
| Máximo | ≤ 0.95 | ✓ Sí (garantizado) |
| Forma | Campana de Gauss | ✓ Sí (truncada) |

### 8.2 Código de Verificación

Puedes verificar que el método funciona correctamente:

```python
import numpy as np
import matplotlib.pyplot as plt

# Generar muestra
gen = GeneradorNormalTruncada(mu=0.825, sigma=0.03, lower=0.70, upper=0.95, seed=42)
muestra = gen.generar(10000)

# Verificar propiedades
print(f"Media: {np.mean(muestra):.4f} (esperado: 0.825)")
print(f"Desv. Std: {np.std(muestra):.4f} (esperado: ~0.03)")
print(f"Mínimo: {np.min(muestra):.4f} (esperado: ≥ 0.70)")
print(f"Máximo: {np.max(muestra):.4f} (esperado: ≤ 0.95)")

# Visualizar
plt.hist(muestra, bins=50, density=True, alpha=0.7)
plt.title('Distribución Normal Truncada - Prevalencia')
plt.xlabel('Prevalencia')
plt.ylabel('Densidad')
plt.axvline(0.70, color='r', linestyle='--', label='Límite inferior')
plt.axvline(0.95, color='r', linestyle='--', label='Límite superior')
plt.axvline(0.825, color='g', linestyle='-', label='Media')
plt.legend()
plt.show()
```

---

## 9. RESUMEN TÉCNICO PARA EL ARTÍCULO

### Para la Sección de Métodos:

"Para generar las variables aleatorias de prevalencia y riesgo relativo, se utilizó el **método de la transformada inversa** implementado en la función `scipy.stats.truncnorm.rvs()` de Python.

Este método genera valores siguiendo distribuciones normales truncadas con los siguientes parámetros:

**Prevalencia de consumo:**
- Distribución: Normal truncada
- Media (μ): 0.825
- Desviación estándar (σ): 0.03
- Límites de truncamiento: [0.70, 0.95]
- Parámetros normalizados: a = -4.17, b = 4.17

**Riesgo Relativo:**
- Distribución: Normal truncada
- Media (μ): 1.37
- Desviación estándar (σ): 0.122
- Límites de truncamiento: [1.15, 1.63] (IC 95% del meta-análisis)
- Parámetros normalizados: a = -1.80, b = 2.13

El método de la transformada inversa garantiza:
1. Exactitud en la distribución generada
2. Reproducibilidad mediante semillas (seed = 42 y 43)
3. Truncamiento preciso dentro de los límites del intervalo de confianza
4. Eficiencia computacional para 1,000 iteraciones Monte Carlo"

---

## 10. ECUACIONES MATEMÁTICAS CLAVE

### Normalización de límites:
```
a = (lower - μ) / σ
b = (upper - μ) / σ
```

### Transformada inversa:
```
X = μ + σ × Φ⁻¹[Φ(a) + U × (Φ(b) - Φ(a))]
```

Donde:
- U ~ Uniforme(0,1)
- Φ(x) = CDF de la normal estándar
- Φ⁻¹(p) = Inversa de la CDF (función cuantil)
- μ = media
- σ = desviación estándar

---

## 11. REFERENCIAS TÉCNICAS

1. **SciPy Documentation:** `scipy.stats.truncnorm`
   https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.truncnorm.html

2. **Devroye, L. (1986).** Non-Uniform Random Variate Generation.
   Springer-Verlag. (Capítulo sobre transformada inversa)

3. **Robert, C.P., & Casella, G. (2004).** Monte Carlo Statistical Methods.
   Springer. (Sección 2.2: The Inverse Transform)

---

**Archivo:** `modules/generator.py`
**Líneas clave:** 45-47 (normalización), 59-64 (aplicación del método)
**Función de SciPy:** `scipy.stats.truncnorm.rvs()`
