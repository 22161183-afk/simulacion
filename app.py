"""
Aplicación Streamlit - Análisis Monte Carlo Diabetes Oaxaca
Carga de Enfermedad Atribuible a Bebidas Azucaradas
"""
import streamlit as st
import pandas as pd
import numpy as np
import time
from modules.generator import generar_simulacion
from modules.calculations import validar_distribuciones
from modules.data_handler import (
    exportar_csv, exportar_excel, generar_resumen_estadistico,
    generar_nombre_archivo
)
from modules.plots import (
    grafico_histograma_prevalencia, grafico_histograma_rr,
    grafico_casos_atribuibles, grafico_muertes_atribuibles,
    grafico_convergencia_monte_carlo, tabla_estadisticas_completa,
    grafico_qq_plot, grafico_matriz_correlacion, grafico_boxplot_comparativo
)
from config import DATOS_DEMOGRAFICOS, REFERENCIAS, COLORES

# Configuración de página
st.set_page_config(
    page_title="Análisis Monte Carlo - Diabetes Oaxaca",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilos CSS personalizados
st.markdown(f"""
    <style>
    .main {{
        background-color: {COLORES['bg_light']};
    }}
    .stMetric {{
        background-color: white;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }}
    </style>
    """, unsafe_allow_html=True)

# Título principal
st.title("ANÁLISIS MONTE CARLO - DIABETES OAXACA")
st.markdown("**Carga de Enfermedad Atribuible a Bebidas Azucaradas**")
st.markdown("---")

# ========================= SIDEBAR =========================
st.sidebar.header("GENERACIÓN DE DATOS")

# Selector de modo
modo_datos = st.sidebar.radio(
    "Seleccione el origen de datos:",
    ["Generar aleatorios", "Cargar Excel"],
    index=0
)

# Número de simulaciones
n_simulaciones = st.sidebar.slider(
    "Número de simulaciones:",
    min_value=100,
    max_value=10000,
    value=1000,
    step=100
)

# Seed para reproducibilidad
seed = st.sidebar.number_input(
    "Seed para reproducibilidad:",
    min_value=0,
    value=42,
    step=1
)

# Parámetros opcionales
st.sidebar.markdown("---")
st.sidebar.header("PARÁMETROS OPCIONALES")

usar_defecto = st.sidebar.checkbox(
    "Usar parámetros por defecto",
    value=True
)

validar_estadisticas = st.sidebar.checkbox(
    "Aplicar validación estadística",
    value=True
)

# Botón principal de análisis
ejecutar_analisis = st.sidebar.button(
    "GENERAR ANÁLISIS",
    type="primary",
    use_container_width=True
)

# ========================= PROCESAMIENTO =========================
if ejecutar_analisis or 'df_resultados' in st.session_state:

    if ejecutar_analisis:
        with st.spinner('Ejecutando simulación Monte Carlo...'):
            inicio = time.time()

            # Generar simulación
            df_resultados = generar_simulacion(
                n_iteraciones=n_simulaciones,
                seed=seed
            )

            fin = time.time()
            tiempo_ejecucion = fin - inicio

            # Guardar en session state
            st.session_state['df_resultados'] = df_resultados
            st.session_state['tiempo_ejecucion'] = tiempo_ejecucion

            # Validación estadística si está activada
            if validar_estadisticas:
                data_validacion = {
                    "Prevalencia": df_resultados["Prevalencia_Consumo"],
                    "RR": df_resultados["RR_Diabetes"],
                    "FAP": df_resultados["FAP"]
                }
                df_validacion = validar_distribuciones(data_validacion)
                st.session_state['df_validacion'] = df_validacion

            st.success(f'Análisis completado en {tiempo_ejecucion:.2f} segundos')

            # Advertencias si datos no son normales
            if validar_estadisticas:
                shapiro_prev = df_validacion[
                    df_validacion["Variable"] == "Prevalencia"
                ]["Shapiro_p"].values[0]

                if shapiro_prev < 0.05:
                    st.warning(
                        "Advertencia: Distribución de prevalencia "
                        "no pasa test de normalidad (Shapiro-Wilk p < 0.05)"
                    )

    # Recuperar datos de session state
    df_resultados = st.session_state['df_resultados']

    # ========================= OPCIONES DE EXPORTACIÓN =========================
    st.sidebar.markdown("---")
    st.sidebar.header("OPCIONES DE EXPORTACIÓN")

    # Exportar CSV
    csv_data = exportar_csv(df_resultados)
    st.sidebar.download_button(
        label="Descargar CSV resultados",
        data=csv_data,
        file_name=generar_nombre_archivo("csv"),
        mime="text/csv",
        use_container_width=True
    )

    # Exportar Excel
    if 'df_validacion' in st.session_state:
        excel_data = exportar_excel(
            df_resultados,
            st.session_state['df_validacion']
        )
    else:
        excel_data = exportar_excel(df_resultados)

    st.sidebar.download_button(
        label="Descargar Excel completo",
        data=excel_data,
        file_name=generar_nombre_archivo("xlsx"),
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )

    # ========================= TABS PRINCIPALES =========================
    tab1, tab2, tab3, tab4 = st.tabs([
        "ANÁLISIS DESCRIPTIVO",
        "RESULTADOS PRINCIPALES",
        "DIAGNÓSTICOS",
        "DOCUMENTACIÓN"
    ])

    # ==================== TAB 1: ANÁLISIS DESCRIPTIVO ====================
    with tab1:
        st.header("Análisis Descriptivo de las Distribuciones")

        # Gráficos lado a lado
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Distribución de Prevalencia")
            fig_prev = grafico_histograma_prevalencia(
                df_resultados["Prevalencia_Consumo"]
            )
            st.pyplot(fig_prev)

        with col2:
            st.subheader("Distribución de Riesgo Relativo")
            fig_rr = grafico_histograma_rr(
                df_resultados["RR_Diabetes"]
            )
            st.pyplot(fig_rr)

        # Tabla de estadísticas
        st.markdown("---")
        st.subheader("Tabla de Estadísticas Descriptivas")
        tabla_stats = tabla_estadisticas_completa(df_resultados)
        st.dataframe(
            tabla_stats,
            use_container_width=True,
            hide_index=True
        )

        # Validación estadística
        if validar_estadisticas and 'df_validacion' in st.session_state:
            st.markdown("---")
            st.subheader("Validación Estadística")

            df_val = st.session_state['df_validacion']

            # Mostrar solo variables principales
            df_val_display = df_val[[
                "Variable", "Shapiro_p", "KS_p", "Es_Normal"
            ]].copy()

            # Formatear
            df_val_display["Shapiro_p"] = df_val_display["Shapiro_p"].apply(
                lambda x: f"{x:.4f}"
            )
            df_val_display["KS_p"] = df_val_display["KS_p"].apply(
                lambda x: f"{x:.4f}"
            )
            df_val_display["Es_Normal"] = df_val_display["Es_Normal"].apply(
                lambda x: "Sí" if x else "No"
            )

            st.dataframe(df_val_display, use_container_width=True, hide_index=True)

            # Interpretación
            todas_normales = df_val["Es_Normal"].all()
            if todas_normales:
                st.success(
                    "Todas las distribuciones pasan las pruebas de normalidad"
                )
            else:
                st.info(
                    "Algunas distribuciones no pasan pruebas de normalidad. "
                    "Esto es común en distribuciones truncadas."
                )

    # ==================== TAB 2: RESULTADOS PRINCIPALES ====================
    with tab2:
        st.header("Resultados Principales del Análisis")

        # Calcular estadísticas principales
        casos_mean = df_resultados["Casos_Atribuibles"].mean()
        casos_ci = np.percentile(
            df_resultados["Casos_Atribuibles"],
            [2.5, 97.5]
        )
        casos_pct = (casos_mean / DATOS_DEMOGRAFICOS["casos_totales_diabetes"]) * 100

        muertes_mean = df_resultados["Muertes_Atribuibles"].mean()
        muertes_ci = np.percentile(
            df_resultados["Muertes_Atribuibles"],
            [2.5, 97.5]
        )
        muertes_pct = (muertes_mean / DATOS_DEMOGRAFICOS["muertes_totales"]) * 100

        fap_mean = df_resultados["FAP"].mean()
        fap_ci = np.percentile(df_resultados["FAP"], [2.5, 97.5])

        # Métricas principales en columnas
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                label="Casos Atribuibles",
                value=f"{casos_mean:,.0f}",
                delta=f"{casos_pct:.2f}% del total"
            )
            st.caption(
                f"IC 95%: [{casos_ci[0]:,.0f} - {casos_ci[1]:,.0f}]"
            )

        with col2:
            st.metric(
                label="Muertes Atribuibles",
                value=f"{muertes_mean:,.0f}",
                delta=f"{muertes_pct:.2f}% del total"
            )
            st.caption(
                f"IC 95%: [{muertes_ci[0]:,.0f} - {muertes_ci[1]:,.0f}]"
            )

        with col3:
            st.metric(
                label="FAP Promedio",
                value=f"{fap_mean:.4f}",
                delta=f"{fap_mean * 100:.2f}%"
            )
            st.caption(
                f"IC 95%: [{fap_ci[0]:.4f} - {fap_ci[1]:.4f}]"
            )

        # Gráficos de distribución
        st.markdown("---")
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Distribución de Casos Atribuibles")
            fig_casos = grafico_casos_atribuibles(
                df_resultados["Casos_Atribuibles"]
            )
            st.plotly_chart(fig_casos, use_container_width=True)

        with col2:
            st.subheader("Distribución de Muertes Atribuibles")
            fig_muertes = grafico_muertes_atribuibles(
                df_resultados["Muertes_Atribuibles"]
            )
            st.plotly_chart(fig_muertes, use_container_width=True)

        # Tabla de resumen
        st.markdown("---")
        st.subheader("Resumen Estadístico Completo")
        resumen = generar_resumen_estadistico(df_resultados)
        st.dataframe(resumen, use_container_width=True, hide_index=True)

    # ==================== TAB 3: DIAGNÓSTICOS ====================
    with tab3:
        st.header("Diagnósticos y Validación del Modelo")

        # Q-Q Plots
        st.subheader("Q-Q Plots - Verificación de Normalidad")
        col1, col2 = st.columns(2)

        with col1:
            fig_qq_prev = grafico_qq_plot(
                df_resultados["Prevalencia_Consumo"],
                "Prevalencia de Consumo"
            )
            st.pyplot(fig_qq_prev)

        with col2:
            fig_qq_rr = grafico_qq_plot(
                df_resultados["RR_Diabetes"],
                "Riesgo Relativo"
            )
            st.pyplot(fig_qq_rr)

        # Convergencia Monte Carlo
        st.markdown("---")
        st.subheader("Convergencia de Monte Carlo")
        fig_conv = grafico_convergencia_monte_carlo(df_resultados)
        st.plotly_chart(fig_conv, use_container_width=True)

        st.info(
            "La convergencia se observa cuando la media acumulada se estabiliza. "
            "Típicamente ocurre después de ~500 iteraciones."
        )

        # Matriz de correlación
        st.markdown("---")
        st.subheader("Matriz de Correlación")
        fig_corr = grafico_matriz_correlacion(df_resultados)
        st.plotly_chart(fig_corr, use_container_width=True)

        # Box plot comparativo
        st.markdown("---")
        st.subheader("Distribución Comparativa (Normalizada)")
        fig_box = grafico_boxplot_comparativo(df_resultados)
        st.plotly_chart(fig_box, use_container_width=True)

    # ==================== TAB 4: DOCUMENTACIÓN ====================
    with tab4:
        st.header("Documentación del Análisis")

        # Fórmulas aplicadas
        with st.expander("Fórmulas Aplicadas", expanded=True):
            st.markdown("""
            ### Fórmulas del Modelo Epidemiológico

            **Fórmula 1: RR Individual**
            ```
            RR_individual = exp(ln(RR) × consumo)
            Donde: consumo = 0.75 (75% de exposición)
            Ejemplo: exp(ln(1.37) × 0.75) = 1.2663
            ```

            **Fórmula 2: Población Expuesta**
            ```
            Población_expuesta = Población_base × Prevalencia
            Población_no_expuesta = Población_base × (1 - Prevalencia)
            Ejemplo: 2,703,711 × 0.825 = 2,230,562
            ```

            **Fórmula 3: Suma Ponderada de Riesgos**
            ```
            Suma_RR = (Pob_expuesta × RR_individual) + (Pob_no_expuesta × 1.0)
            ```

            **Fórmula 4: Riesgo Relativo Promedio**
            ```
            RR_promedio = Suma_RR / Población_base
            ```

            **Fórmula 5: Fracción Atribuible Poblacional (FAP)**
            ```
            FAP = 1 - (1 / RR_promedio)

            Esta es la fórmula clave que determina el % de casos atribuibles
            ```

            **Fórmula 6: Casos Atribuibles**
            ```
            Casos_atribuibles = FAP × Casos_totales_diabetes
            Ejemplo: 0.1801 × 432,581 = 77,921 casos
            ```

            **Fórmula 7: Muertes Atribuibles**
            ```
            Muertes_atribuibles = FAP × Muertes_totales
            Ejemplo: 0.1801 × 2,971 = 535 muertes
            ```
            """)

        # Metodología
        with st.expander("Metodología Monte Carlo"):
            st.markdown("""
            ### ¿Qué es el Análisis Monte Carlo?

            El método Monte Carlo es una técnica de simulación que utiliza
            muestreo aleatorio repetido para obtener resultados numéricos.

            **Pasos del análisis:**

            1. **Definir distribuciones:** Se definen las distribuciones de
               probabilidad para las variables de entrada (prevalencia y RR)

            2. **Generar muestras aleatorias:** Se generan N valores aleatorios
               de cada distribución (N = número de simulaciones)

            3. **Aplicar truncamiento:** Las distribuciones normales se truncan
               en los límites del IC 95% para reflejar la incertidumbre real

            4. **Calcular resultados:** Para cada iteración, se calculan todas
               las fórmulas del modelo

            5. **Analizar distribución:** Los resultados forman distribuciones
               que reflejan la incertidumbre del modelo

            **¿Por qué truncamos?**

            El truncamiento se aplica porque los intervalos de confianza del
            meta-análisis representan los límites plausibles de los parámetros.
            Valores fuera de estos rangos son estadísticamente improbables.

            **Interpretación de Intervalos de Confianza:**

            El IC 95% significa que tenemos 95% de confianza de que el valor
            verdadero está dentro de ese rango. En este análisis:

            - IC 95% Casos: [38,961 - 116,881]
            - IC 95% Muertes: [268 - 802]

            Esto refleja la incertidumbre inherente a los datos epidemiológicos.
            """)

        # Referencias
        with st.expander("Referencias Bibliográficas"):
            st.markdown(f"""
            ### Fuentes de Datos y Metodología

            1. **Meta-análisis de Riesgo Relativo:**
               {REFERENCIAS['imamura']}

            2. **Datos demográficos y socioeconómicos:**
               {REFERENCIAS['enigh']}

            3. **Datos de prevalencia de diabetes:**
               {REFERENCIAS['ensanut']}

            4. **Metodología de cálculo de FAP:**
               {REFERENCIAS['rodriguez']}

            ### Datos del Análisis

            - **Población base:** {DATOS_DEMOGRAFICOS['poblacion_base']:,} habitantes
            - **Casos totales diabetes:** {DATOS_DEMOGRAFICOS['casos_totales_diabetes']:,}
            - **Muertes totales:** {DATOS_DEMOGRAFICOS['muertes_totales']:,}
            - **Período de estudio:** 2020-2023
            - **Población objetivo:** 20+ años
            """)

        # Guía de interpretación
        with st.expander("Guía de Interpretación"):
            st.markdown("""
            ### Cómo Interpretar los Resultados

            **Fracción Atribuible Poblacional (FAP):**
            - Representa la proporción de casos que podrían prevenirse si se
              eliminara la exposición al factor de riesgo
            - FAP = 18.01% significa que 18 de cada 100 casos de diabetes
              son atribuibles al consumo de bebidas azucaradas

            **Casos Atribuibles:**
            - Número estimado de casos de diabetes causados por el consumo
              de bebidas azucaradas en la población
            - ~77,921 casos podrían prevenirse reduciendo el consumo

            **Muertes Atribuibles:**
            - Número estimado de muertes por diabetes causadas por bebidas
              azucaradas
            - ~535 muertes/año podrían prevenirse

            **Intervalos de Confianza:**
            - Reflejan la incertidumbre estadística del modelo
            - Rangos más amplios indican mayor incertidumbre
            - Los límites superior e inferior representan escenarios
              optimista y pesimista

            **Validación Estadística:**
            - Tests de normalidad verifican que las distribuciones sean
              apropiadas
            - Q-Q plots permiten inspección visual de normalidad
            - Convergencia Monte Carlo confirma suficientes iteraciones
            """)

else:
    # Pantalla de bienvenida
    st.info("""
    **Configure los parámetros en el panel lateral y presione
    "GENERAR ANÁLISIS" para comenzar.**

    Esta aplicación implementa un análisis Monte Carlo completo para estimar
    la carga de enfermedad atribuible al consumo de bebidas azucaradas en
    Oaxaca.

    **Características:**
    - Simulación Monte Carlo con distribuciones truncadas
    - Implementación de las 7 fórmulas epidemiológicas
    - Validación estadística completa
    - Visualizaciones profesionales interactivas
    - Exportación de resultados (CSV/Excel)
    """)

    # Mostrar parámetros del modelo
    st.markdown("---")
    st.subheader("Parámetros del Modelo")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(f"""
        **Población y Datos Demográficos:**
        - Población base: {DATOS_DEMOGRAFICOS['poblacion_base']:,}
        - Casos totales diabetes: {DATOS_DEMOGRAFICOS['casos_totales_diabetes']:,}
        - Muertes totales: {DATOS_DEMOGRAFICOS['muertes_totales']:,}
        """)

    with col2:
        st.markdown("""
        **Distribuciones de Entrada:**
        - Prevalencia: Normal(0.825, 0.03) truncada [0.70, 0.95]
        - RR: Normal(1.37, 0.122) truncada [1.15, 1.63]
        """)
