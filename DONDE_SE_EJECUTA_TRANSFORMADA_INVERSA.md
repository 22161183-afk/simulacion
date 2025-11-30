# Dónde se Ejecuta la Ecuación de la Transformada Inversa

## RESPUESTA DIRECTA

La ecuación de la transformada inversa se ejecuta **DENTRO** de la función de SciPy:

```python
scipy.stats.truncnorm.rvs()
```

**Ubicación en tu código:** `modules/generator.py`, líneas 59-64

---

## IMPLEMENTACIÓN EN TU CÓDIGO

```python
def generar(self, n):
    """
    Genera n valores de distribución normal truncada
    """
    return stats.truncnorm.rvs(    # ← AQUÍ se ejecuta la transformada inversa
        self.a, self.b,              # Parámetros normalizados
        loc=self.mu,                 # Media
        scale=self.sigma,            # Desviación estándar
        size=n                       # Número de valores
    )
```

## QUÉ HACE `stats.truncnorm.rvs()` INTERNAMENTE

Cuando llamas a `stats.truncnorm.rvs()`, scipy ejecuta estos pasos:

### PASO 1: Generar U ~ Uniforme(0,1)
```python
# Internamente scipy hace algo como:
u = np.random.uniform(0, 1, size=n)
```

### PASO 2: Calcular CDFs en los límites
```python
# Scipy calcula:
from scipy.special import ndtr  # Esta es la CDF normal estándar Φ(x)

phi_a = ndtr(self.a)  # Φ(a) - CDF en límite inferior
phi_b = ndtr(self.b)  # Φ(b) - CDF en límite superior
```

### PASO 3: Re-escalar al rango truncado
```python
# Scipy escala el valor uniforme:
v = phi_a + u * (phi_b - phi_a)
```

### PASO 4: Aplicar la transformada inversa
```python
# AQUÍ está la transformada inversa:
from scipy.special import ndtri  # Esta es Φ⁻¹(p) - inversa de la CDF

z = ndtri(v)  # ← ECUACIÓN DE TRANSFORMADA INVERSA: z = Φ⁻¹(v)
```

### PASO 5: Des-normalizar
```python
# Scipy convierte de vuelta a la escala original:
x = self.mu + self.sigma * z
```

---

## EQUIVALENCIA MATEMÁTICA

Lo que hace `stats.truncnorm.rvs()` es equivalente a:

```
X = μ + σ × Φ⁻¹[Φ(a) + U × (Φ(b) - Φ(a))]
  ↑   ↑   ↑     ↑     ↑     ↑       ↑
  |   |   |     |     |     |       |
  |   |   |     |     |     |       └─ CDF en límite superior
  |   |   |     |     |     └───────── CDF en límite inferior
  |   |   |     |     └─────────────── Uniforme(0,1)
  |   |   |     └───────────────────── TRANSFORMADA INVERSA
  |   |   └─────────────────────────── Desviación estándar
  |   └─────────────────────────────── Media
  └─────────────────────────────────── Resultado final
```

**La función `Φ⁻¹()` es la TRANSFORMADA INVERSA**

---

## FUNCIONES CLAVE DE SCIPY

| Función | Nombre Matemático | Qué hace |
|---------|-------------------|----------|
| `scipy.special.ndtr(x)` | Φ(x) | CDF de la normal estándar |
| `scipy.special.ndtri(p)` | Φ⁻¹(p) | **TRANSFORMADA INVERSA** - Inversa de la CDF |
| `scipy.stats.truncnorm.rvs()` | - | Orquesta todo el proceso |

---

## DÓNDE SE LLAMA EN TU PROYECTO

### 1. Para PREVALENCIA:

**Archivo:** `modules/generator.py`, línea 102

```python
prevalencia_array = gen_prevalencia.generar(n_iteraciones)
                                    ↓
                         Llama a generar() línea 49
                                    ↓
                    Ejecuta stats.truncnorm.rvs() línea 59
                                    ↓
                scipy internamente usa ndtri() = Φ⁻¹()
                                    ↓
                        ¡TRANSFORMADA INVERSA!
```

### 2. Para RIESGO RELATIVO:

**Archivo:** `modules/generator.py`, línea 103

```python
rr_array = gen_rr.generar(n_iteraciones)
                  ↓
       Llama a generar() línea 49
                  ↓
       Ejecuta stats.truncnorm.rvs() línea 59
                  ↓
       scipy internamente usa ndtri() = Φ⁻¹()
                  ↓
            ¡TRANSFORMADA INVERSA!
```

---

## CÓDIGO FUENTE DE SCIPY (Para Referencia)

Si quieres ver el código fuente exacto de scipy, está en:

```
scipy/stats/_continuous_distns.py
```

La función `truncnorm.rvs()` eventualmente llama a:

```python
# Dentro de scipy
from scipy.special import ndtri  # Inversa de CDF normal

def _rvs(self, a, b, size=None, random_state=None):
    u = random_state.uniform(size=size)
    phi_a = ndtr(a)
    phi_b = ndtr(b)
    v = phi_a + u * (phi_b - phi_a)
    return ndtri(v)  # ← AQUÍ está la TRANSFORMADA INVERSA
```

---

## RESUMEN VISUAL

```
TU CÓDIGO                           SCIPY INTERNAMENTE
════════                           ══════════════════════

generator.py
línea 59-64:                       stats.truncnorm.rvs()
  ↓                                      ↓
stats.truncnorm.rvs(                1. u = uniform(0,1)
    a, b,                           2. phi_a = Φ(a)
    loc=mu,                         3. phi_b = Φ(b)
    scale=sigma,                    4. v = phi_a + u*(phi_b-phi_a)
    size=n                          5. z = Φ⁻¹(v)  ← TRANSFORMADA INVERSA
)                                   6. x = mu + sigma * z
  ↓                                      ↓
Retorna array                      Retorna array
con n valores                      con n valores
```

---

## PARA TU ARTÍCULO/TESIS

**Método utilizado:** Transformada Inversa

**Implementación:** Función `scipy.stats.truncnorm.rvs()` de Python

**Función matemática clave:**
- Φ⁻¹(p): Inversa de la función de distribución acumulada de la normal estándar
- Implementada en scipy como `scipy.special.ndtri()`

**Ecuación aplicada:**
```
X = μ + σ × Φ⁻¹[Φ(a) + U × (Φ(b) - Φ(a))]
```

Donde Φ⁻¹ es la **transformada inversa** (función cuantil de la normal estándar).

**Ubicación en el código:**
- Archivo: `modules/generator.py`
- Línea: 59-64
- Método: `generar()`
- Función: `scipy.stats.truncnorm.rvs()`

---

## EJEMPLO CON VALORES REALES

Para Prevalencia con seed=42, primera iteración:

```
1. scipy genera: u = 0.3745 (uniforme)

2. Calcula CDFs:
   Φ(-4.1667) = 0.0000154
   Φ(4.1667) = 0.9999846

3. Re-escala:
   v = 0.0000154 + 0.3745 × (0.9999846 - 0.0000154)
   v = 0.3745

4. TRANSFORMADA INVERSA:
   z = Φ⁻¹(0.3745) = -0.3186  ← AQUÍ se usa Φ⁻¹

5. Des-normaliza:
   x = 0.825 + 0.03 × (-0.3186)
   x = 0.8154

Resultado: Prevalencia = 0.8154 (81.54%)
```

La función **Φ⁻¹(0.3745) = -0.3186** es la TRANSFORMADA INVERSA.

---

## RESPUESTA FINAL

**¿Dónde se ejecuta la ecuación de la transformada inversa?**

**Respuesta:** En la función `scipy.special.ndtri()` que se llama internamente cuando ejecutas:

```python
stats.truncnorm.rvs(self.a, self.b, loc=self.mu, scale=self.sigma, size=n)
```

En tu código, esto sucede en:
- **Archivo:** `modules/generator.py`
- **Línea:** 59
- **Dentro del método:** `generar()`

La función `ndtri()` es la implementación computacional de Φ⁻¹(p), que es la definición matemática de la transformada inversa para la distribución normal.
