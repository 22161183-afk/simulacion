# Análisis Monte Carlo - Diabetes Oaxaca

Aplicación web profesional con Streamlit para análisis Monte Carlo de la carga de enfermedad atribuible al consumo de bebidas azucaradas en Oaxaca.

## Descripción

Esta aplicación implementa un análisis epidemiológico completo utilizando el método Monte Carlo para estimar:
- Casos de diabetes atribuibles a bebidas azucaradas
- Muertes atribuibles
- Fracción Atribuible Poblacional (FAP)

**Población objetivo:** 2,703,711 habitantes (20+ años)
**Período:** 2020-2023

## Instalación

### 1. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 2. Ejecutar la aplicación

```bash
streamlit run app.py
```

La aplicación se abrirá automáticamente en su navegador en `http://localhost:8501`

## Estructura del Proyecto

```
proyecto_diabetes_oaxaca/
├── app.py                      # Aplicación principal Streamlit
├── config.py                   # Configuraciones y constantes
├── requirements.txt            # Dependencias del proyecto
├── README.md                   # Este archivo
│
├── .streamlit/
│   └── config.toml             # Configuración de tema Streamlit
│
└── modules/
    ├── __init__.py
    ├── generator.py            # Generador Monte Carlo con distribuciones truncadas
    ├── calculations.py         # Las 7 fórmulas epidemiológicas
    ├── data_handler.py         # Manejo y exportación de datos
    └── plots.py                # Visualizaciones profesionales
```

## Características Principales

### Análisis Monte Carlo
- Simulación con 100-10,000 iteraciones
- Distribuciones normales truncadas para prevalencia y RR
- Semilla de reproducibilidad
- Validación estadística completa

### Visualizaciones
- Histogramas de distribuciones con IC 95%
- Gráficos de convergencia Monte Carlo
- Q-Q plots para verificación de normalidad
- Matriz de correlación de variables
- Box plots comparativos

### Exportación de Datos
- CSV con resultados completos
- Excel con múltiples hojas (Resultados, Estadísticas, Resumen)

## Uso de la Aplicación

### 1. Configurar Parámetros (Sidebar)

**Generación de Datos:**
- Seleccionar "Generar aleatorios" o "Cargar Excel"
- Ajustar número de simulaciones (100-10,000)
- Configurar semilla para reproducibilidad

**Opciones:**
- Usar parámetros por defecto (recomendado)
- Activar validación estadística

### 2. Generar Análisis

Presionar el botón **"GENERAR ANÁLISIS"**

### 3. Explorar Resultados

La aplicación tiene 4 pestañas principales:

#### Tab 1: Análisis Descriptivo
- Histogramas de prevalencia y RR
- Tabla de estadísticas descriptivas
- Validación estadística (Shapiro-Wilk, K-S, D'Agostino)

#### Tab 2: Resultados Principales
- Métricas clave: Casos y Muertes atribuibles
- Distribuciones con intervalos de confianza
- Resumen estadístico completo

#### Tab 3: Diagnósticos
- Q-Q plots para verificar normalidad
- Convergencia de Monte Carlo
- Matriz de correlación
- Box plots comparativos

#### Tab 4: Documentación
- Explicación de las 7 fórmulas aplicadas
- Metodología Monte Carlo
- Referencias bibliográficas
- Guía de interpretación

### 4. Exportar Resultados

**Opciones disponibles en el sidebar:**
- Descargar CSV con resultados
- Descargar Excel completo (múltiples hojas)

## Metodología

### Fórmulas Implementadas

1. **RR Individual:** `exp(ln(RR) × consumo)`
2. **Población Expuesta:** `Población × Prevalencia`
3. **Suma RR:** `(Pob_exp × RR_ind) + (Pob_no_exp × 1.0)`
4. **RR Promedio:** `Suma_RR / Población`
5. **FAP:** `1 - (1 / RR_promedio)` ← Fórmula clave
6. **Casos Atribuibles:** `FAP × Casos_totales`
7. **Muertes Atribuibles:** `FAP × Muertes_totales`

### Distribuciones de Entrada

- **Prevalencia:** Normal(μ=0.825, σ=0.03) truncada [0.70, 0.95]
- **Riesgo Relativo:** Normal(μ=1.37, σ=0.122) truncada [1.15, 1.63]

## Resultados Esperados

Con los parámetros por defecto (1000 simulaciones, seed=42):

- **Casos atribuibles:** ~77,921 (IC 95%: 38,961 - 116,881)
- **Muertes atribuibles:** ~535 (IC 95%: 268 - 802)
- **FAP promedio:** ~0.1801 (18.01%)

## Referencias

1. **Imamura et al. (2015).** BMJ, 351, h3576 - Meta-análisis de RR
2. **ENIGH 2020 (INEGI)** - Datos demográficos
3. **ENSANUT 2020-COVID** - Prevalencia de diabetes
4. **Rodriguez Cairoli et al. (2023)** - Metodología FAP

## Requisitos del Sistema

- Python 3.8 o superior
- 4 GB RAM mínimo (recomendado 8 GB)
- Navegador web moderno (Chrome, Firefox, Safari, Edge)

## Dependencias

```
streamlit>=1.28.0
pandas>=2.0.0
numpy>=1.24.0
scipy>=1.11.0
matplotlib>=3.8.0
plotly>=5.17.0
openpyxl>=3.1.0
```

## Solución de Problemas

### Error: "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

### La aplicación no se abre en el navegador
Abrir manualmente: `http://localhost:8501`

### Resultados diferentes en cada ejecución
Verificar que el valor de "seed" sea el mismo

## Contacto y Soporte

Para reportar problemas o sugerir mejoras, por favor crear un issue en el repositorio del proyecto.

## Licencia

Este proyecto es de código abierto y está disponible para fines académicos y de investigación.

---

**Desarrollado para:** Análisis epidemiológico de diabetes en Oaxaca
**Versión:** 1.0.0
**Fecha:** 2024
