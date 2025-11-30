# PROMPT PARA CLAUDE CODE - APLICACIÓN STREAMLIT DIABETES OAXACA

---

## 🎯 OBJETIVO GENERAL

Crear una aplicación web profesional con **Streamlit** que implemente el análisis Monte Carlo completo del artículo "Carga de Enfermedad Atribuible al Consumo de Bebidas Azucaradas en Oaxaca" con interfaz de usuario amigable para entrada de datos, procesamiento y visualización de resultados.

---

## 📋 CONTEXTO DEL PROYECTO

**Tema:** Análisis epidemiológico sobre diabetes atribuible a bebidas azucaradas en Oaxaca (población 20+ años)

**Población base:** 2,703,711 habitantes  
**Período:** 2020-2023  

**Dos fórmulas principales con distribución normal truncada:**
- **Fórmula 1 (Prevalencia):** Normal(μ=0.825, σ=0.03), truncada [0.70, 0.95]
- **Fórmula 2 (RR):** Normal(μ=1.37, σ=0.122), truncada [1.15, 1.63]

**Resultados esperados:** Casos atribuibles (77,921 ± IC95%), Muertes atribuibles (535 ± IC95%)

---

## 🛠️ ARQUITECTURA TÉCNICA REQUERIDA

### Estructura de carpetas:
```
proyecto_diabetes_oaxaca/
├── app.py                              # Archivo principal Streamlit (MINIMAL)
├── config.py                           # Configuraciones y constantes
├── requirements.txt                    # Dependencias
│
└── modules/
    ├── __init__.py
    ├── generator.py                    # Generador de datos truncados (REUTILIZAR CÓDIGO EXISTENTE)
    ├── calculations.py                 # Todas las 7 fórmulas del análisis
    ├── data_handler.py                 # Carga/procesamiento/exportación datos
    └── plots.py                        # Visualizaciones (matplotlib/plotly)
```

### Stack tecnológico:
- **Framework UI:** Streamlit
- **Análisis:** NumPy, SciPy, Pandas
- **Visualización:** Matplotlib, Plotly
- **Exportación:** CSV, PDF (reportlab opcional)

---

## 📊 ESPECIFICACIONES TÉCNICAS DETALLADAS

### A. MÓDULO: `config.py` (15-20 líneas)

Centralizar TODAS las constantes:

```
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
```

---

### B. MÓDULO: `generator.py` (REUTILIZAR CÓDIGO EXISTENTE + ADAPTACIONES)

**USAR clase `GeneradorNormalTruncada` del archivo `generador_normales_truncadas.py` EXACTAMENTE COMO ESTÁ**

Únicamente adaptar:
1. Importar desde config.py los parámetros
2. Agregar método `generar_simulacion(n_iteraciones)` que retorne DataFrame con todas las columnas simuladas

**Columnas del DataFrame generado:**
```
- Prevalencia_Consumo (Fórmula 1)
- RR_Diabetes (Fórmula 2)
- RR_Individual (Calculada: exp(ln(RR) * 0.75))
- Poblacion_Expuesta (Calculada: 2703711 * Prevalencia)
- Poblacion_No_Expuesta (Calculada: 2703711 * (1-Prevalencia))
- Suma_RR (Calculada: exp_pop * RR_ind + no_exp_pop * 1)
- RR_Promedio (Calculada: Suma_RR / 2703711)
- FAP (Calculada: 1 - (1/RR_Promedio))
- Casos_Atribuibles (Calculada: FAP * 432581)
- Muertes_Atribuibles (Calculada: FAP * 2971)
```

---

### C. MÓDULO: `calculations.py` (TODAS LAS 7 FÓRMULAS)

**Implementar exactamente las 7 fórmulas del documento "Formulas_Aplicadas_Oaxaca.pdf":**

```python
# Fórmula 1: Riesgo Relativo Individual
def formula_1_rr_individual(rr, consumo=0.75):
    return np.exp(np.log(rr) * consumo)

# Fórmula 2: Población Expuesta y No Expuesta
def formula_2_poblacion(poblacion_base, prevalencia):
    expuesta = poblacion_base * prevalencia
    no_expuesta = poblacion_base * (1 - prevalencia)
    return {"expuesta": expuesta, "no_expuesta": no_expuesta}

# Fórmula 3: Suma Ponderada de Riesgos
def formula_3_suma_rr(poblacion_expuesta, rr_individual, poblacion_no_expuesta):
    return (poblacion_expuesta * rr_individual) + (poblacion_no_expuesta * 1.0)

# Fórmula 4: Riesgo Relativo Promedio
def formula_4_rr_promedio(suma_rr, poblacion_base):
    return suma_rr / poblacion_base

# Fórmula 5: Fracción Atribuible Poblacional (FAP) - FÓRMULA PRINCIPAL
def formula_5_fap(rr_promedio):
    return 1 - (1 / rr_promedio)

# Fórmula 6: Casos Atribuibles
def formula_6_casos_atribuibles(fap, casos_totales):
    return fap * casos_totales

# Fórmula 7: Muertes Atribuibles
def formula_7_muertes_atribuibles(fap, muertes_totales):
    return fap * muertes_totales

# Función VALIDACIÓN ESTADÍSTICA
def validar_distribuciones(data_dict):
    # Retorna p-values de Shapiro-Wilk, K-S, D'Agostino-Pearson
    # Y estadísticas: media, mediana, std, min, max, CI 95%
```

---

### D. MÓDULO: `data_handler.py`

```python
def cargar_archivo_excel(archivo):
    """Carga datos desde Excel"""
    
def procesar_datos_usuario(df_usuario):
    """Valida y procesa datos de entrada"""
    
def exportar_csv(df_resultados, nombre_archivo):
    """Exporta resultados a CSV"""
    
def exportar_pdf(df_resultados, figuras, metadata):
    """Exporta reporte completo en PDF"""
    
def generar_resumen_estadistico(df_resultados):
    """Calcula tabla de estadísticas descriptivas"""
```

---

### E. MÓDULO: `plots.py` (VISUALIZACIONES PROFESIONALES)

```python
def grafico_histograma_prevalencia(datos):
    """Histograma de distribución prevalencia con media/mediana/CI"""
    
def grafico_histograma_rr(datos):
    """Histograma de distribución RR con media/mediana/CI"""
    
def grafico_casos_atribuibles(casos_array):
    """Distribución de casos atribuibles con CI 95%"""
    
def grafico_muertes_atribuibles(muertes_array):
    """Distribución de muertes atribuibles con CI 95%"""
    
def grafico_convergencia_monte_carlo(df_resultados):
    """Gráfico de convergencia: media móvil de FAP vs iteraciones"""
    
def tabla_estadisticas_completa(df_resultados):
    """Tabla interactiva con 4 columnas: Variable, Media, Mediana, IC95%"""
    
def grafico_qq_plot(datos, variable_name):
    """Q-Q plot para verificar normalidad"""
```

---

## 🎨 INTERFAZ STREAMLIT (app.py) - ESTRUCTURA REQUERIDA

### Layout general:

```
┌────────────────────────────────────────────────────────────────┐
│  📊 ANÁLISIS MONTE CARLO - DIABETES OAXACA                     │
│  Carga de Enfermedad Atribuible a Bebidas Azucaradas           │
└────────────────────────────────────────────────────────────────┘

SIDEBAR (izquierda - FORMULARIOS):
├─ 🎲 GENERACIÓN DE DATOS
│  ├─ Selector: [Generar aleatorios] | [Cargar Excel]
│  ├─ Número de simulaciones: slider 100-10000 (default 1000)
│  ├─ Seed para reproducibilidad: number_input (default 42)
│  └─ [🔄 GENERAR ANÁLISIS] (botón principal)
│
├─ ⚙️ PARÁMETROS OPCIONALES
│  ├─ ☑ Usar parámetros por defecto
│  ├─ Si NO:
│  │  ├─ RR Media: 1.37 ±
│  │  ├─ Prevalencia Media: 0.825 ±
│  │  └─ Población base: 2,703,711
│  │
│  └─ ☑ Aplicar validación estadística
│
└─ 📥 OPCIONES DE EXPORTACIÓN
   ├─ [📊 Descargar CSV resultados]
   ├─ [📄 Descargar PDF reporte]
   └─ [📋 Copiar resultados]

ÁREA PRINCIPAL (centro/derecha):

TAB 1: ANÁLISIS DESCRIPTIVO
├─ 📈 [GRÁFICOS LADO A LADO]
│  ├─ Histograma Prevalencia con media/CI
│  └─ Histograma RR con media/CI
│
├─ 📊 Tabla de Estadísticas
│  ├─ Variable | Media | Mediana | σ | Min | Max | IC 95%
│  ├─ Prevalencia_Consumo | ... | ... | ... | ...
│  ├─ RR_Diabetes | ... | ... | ... | ...
│  ├─ FAP | ... | ... | ... | ...
│  ├─ Casos_Atribuibles | ... | ... | ... | ...
│  └─ Muertes_Atribuibles | ... | ... | ... | ...
│
└─ ✅ Validación Estadística
   ├─ Shapiro-Wilk test (p-value)
   ├─ K-S test (p-value)
   └─ Interpretación: "✓ Distribuciones normales"

TAB 2: RESULTADOS PRINCIPALES
├─ 🎯 CASOS ATRIBUIBLES
│  ├─ Valor: 77,921 casos (con IC 95%)
│  ├─ Gráfico: Distribución con intervalo de confianza
│  ├─ Rango: [38,961 - 116,881] casos
│  └─ % del total: 18.01%
│
├─ 💀 MUERTES ATRIBUIBLES
│  ├─ Valor: 535 muertes/año (con IC 95%)
│  ├─ Gráfico: Distribución con intervalo de confianza
│  ├─ Rango: [268 - 802] muertes
│  └─ % del total: 18.01%
│
└─ 📋 TABLA DE RESULTADOS AGREGADA
   ├─ Por grupo de edad (opcional)
   ├─ Sensibilidad del modelo
   └─ Comparativa con benchmark

TAB 3: DIAGNÓSTICOS
├─ 📉 Q-Q Plot (Prevalencia vs Normal)
├─ 📉 Q-Q Plot (RR vs Normal)
├─ 📈 Convergencia Monte Carlo
│  └─ Gráfico: FAP vs número de iteraciones
├─ 🔍 Análisis de Sensibilidad
│  └─ Tabla: Variación de resultados por ±σ
└─ 📊 Matriz de correlación

TAB 4: DOCUMENTACIÓN
├─ 📖 Descripciones de todas las fórmulas
├─ 🔬 Metodología Monte Carlo explicada
├─ 📚 Referencias bibliográficas
│  ├─ Imamura et al. (2015)
│  ├─ ENIGH 2020
│  ├─ ENSANUT 2020
│  └─ Rodriguez Cairoli (2023)
└─ ℹ️ Guía de interpretación
```

---

## 📝 ESPECIFICACIONES FUNCIONALES DETALLADAS

### 1. PANTALLA INICIAL (sidebar + main)

**Inputs obligatorios:**
- Selector "Generar datos": RadioButton [Aleatorios | Cargar Excel]
- Número de simulaciones: Slider (100-10000, default=1000)
- Seed reproducibilidad: Number input (default=42)
- Botón principal: "🔄 GENERAR ANÁLISIS" (button)

**Validaciones:**
- ✓ Validar que n_iteraciones > 0
- ✓ Validar que seed sea entero
- ✓ Mostrar spinner mientras procesa

**Salida (si éxito):**
- Mensaje: "✓ Análisis completado en X segundos"
- Mostrar warning si Shapiro-Wilk p-value < 0.05 (datos no normales)

---

### 2. TAB 1: ANÁLISIS DESCRIPTIVO

**Requerimientos:**

**Gráfico 1 - Histograma Prevalencia:**
- Bins: 30
- Color: #2E86AB (azul)
- Líneas adicionales: media (roja), mediana (verde punteada)
- Título: "Distribución de Prevalencia de Consumo (Fórmula 1)"
- Leyenda con valores numéricos de media/mediana

**Gráfico 2 - Histograma RR:**
- Bins: 30
- Color: #06A77D (verde)
- Líneas adicionales: media (roja), mediana (verde punteada)
- Título: "Distribución del Riesgo Relativo (Fórmula 2)"
- Leyenda con valores numéricos

**Tabla Estadísticas:**
- Columnns: Variable | n | Media | Mediana | σ | Mín | Máx | IC 95%
- Redondeo: 4 decimales para variables, 0 para conteos
- Colores alternados por fila (profesional)
- Clickeable para ver detalles

---

### 3. TAB 2: RESULTADOS PRINCIPALES

**Card 1 - Casos Atribuibles:**
- Métrica grande: "77,921"
- Subtítulo: "Casos de diabetes atribuibles"
- Línea 2: "IC 95%: [38,961 - 116,881]"
- Línea 3: "18.01% del total de casos"
- Color: Verde (#06A77D)

**Card 2 - Muertes Atribuibles:**
- Métrica grande: "535"
- Subtítulo: "Muertes por año (atribuibles)"
- Línea 2: "IC 95%: [268 - 802]"
- Línea 3: "18.01% del total de muertes"
- Color: Rojo (#D62828)

**Gráficos de distribución:** Box plots + violin plots

---

### 4. TAB 3: DIAGNÓSTICOS

**Elemento 1 - Q-Q Plots:**
- 2 gráficos lado a lado (Prevalencia y RR)
- Mostrar línea de identidad
- Color puntos: azul si p-value > 0.05, rojo si p-value < 0.05

**Elemento 2 - Convergencia:**
- Gráfico: Media móvil de FAP vs iteraciones
- Mostrar que converge después de ~500 iteraciones
- Sombreado de IC 95%

**Elemento 3 - Matriz de Correlación:**
- Heatmap con todas las variables
- Color: rojo (negativa) a azul (positiva)

---

### 5. TAB 4: DOCUMENTACIÓN

**Secciones (accordions/expanders):**

**Expander 1: "Fórmulas Aplicadas"**
```
Fórmula 1: RR Individual = exp(ln(RR) × consumo)
   Cálculo: exp(ln(1.37) × 0.75) = 1.2663
   
Fórmula 2: Población Expuesta = Población Base × Prevalencia
   Cálculo: 2,703,711 × 0.825 = 2,230,562
   
... (todas las 7 fórmulas)
```

**Expander 2: "Metodología"**
- Explicación de Monte Carlo
- ¿Por qué truncamos?
- Interpretación de intervalos de confianza

**Expander 3: "Referencias"**
- Lista de referencias con DOI clickeables

---

## 💾 EXPORTACIÓN DE DATOS

### CSV Export:
- Columnas: Iteración | Prevalencia | RR | FAP | Casos | Muertes | ...
- Nombre: `resultados_diabetes_YYYYMMDD_HHmm.csv`

### PDF Export (opcional):
- Portada con título y fecha
- Página 1: Resumen ejecutivo
- Página 2-3: Gráficos principales
- Página 4: Tabla de estadísticas
- Página 5: Metodología
- Página 6: Referencias

---

## 🔧 REQUERIMIENTOS TÉCNICOS

### requirements.txt:
```
streamlit>=1.28.0
pandas>=2.0.0
numpy>=1.24.0
scipy>=1.11.0
matplotlib>=3.8.0
plotly>=5.17.0
openpyxl>=3.1.0
reportlab>=4.0.0  # Para PDF
```

### Configuración Streamlit (config.toml):
```
[theme]
primaryColor = "#2E86AB"
backgroundColor = "#F8F9FA"
secondaryBackgroundColor = "#FFFFFF"
textColor = "#1E1E1E"
font = "sans serif"

[client]
showErrorDetails = false
toolbarMode = "minimal"
```

---

## ✅ CHECKLIST DE VALIDACIÓN

- [ ] Código modular: 5 módulos independientes
- [ ] Sin hardcoding: TODO en config.py
- [ ] Reutiliza GeneradorNormalTruncada original
- [ ] Las 7 fórmulas implementadas exactamente
- [ ] Validación estadística completa
- [ ] 4 tabs funcionales
- [ ] Exportación CSV/PDF
- [ ] Interfaz profesional
- [ ] Comentarios en código
- [ ] requirements.txt completo
- [ ] Sin errores con 1000+ iteraciones
- [ ] Reproducible (seed funciona)

---

## 🚀 INDICACIONES FINALES

1. **Reutiliza sin modificar:** El archivo `generador_normales_truncadas.py` debe ser importado casi idénticamente
2. **Minimalismo en app.py:** Máximo 50 líneas, TODO lo demás en módulos
3. **Token efficiency:** Modularidad permite editar sin recargar contexto
4. **Escalabilidad:** Fácil agregar nuevas fórmulas, gráficos, formatos de exportación
5. **Documentación:** Docstrings en todos los módulos, comentarios en lógica compleja
6. **Testing:** Incluye valores que coincidan con resultados del documento original

---

## 📞 VARIABLES CLAVE A VALIDAR

**En resultados finales, DEBEN coincidir (aprox) con:**
- Casos atribuibles promedio: ~77,921
- Muertes promedio: ~535
- FAP promedio: ~0.1801 (18.01%)
- IC 95% Casos: [38,961 - 116,881]
- IC 95% Muertes: [268 - 802]

---

**NOTA FINAL:** Este prompt está diseñado para ser procesado por Claude Code en 1-2 iteraciones sin necesidad de feedback adicional. La especificación es lo suficientemente clara y detallada para producir código profesional, modular y mantenible.