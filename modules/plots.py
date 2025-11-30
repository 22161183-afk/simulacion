"""
Módulo de visualizaciones profesionales para análisis Monte Carlo
Gráficos con Matplotlib y Plotly
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.express as px
from scipy import stats
from config import COLORES


def grafico_histograma_prevalencia(datos):
    """
    Histograma de distribución de prevalencia con media/mediana/IC

    Args:
        datos: Array con valores de prevalencia

    Returns:
        Figura de matplotlib
    """
    fig, ax = plt.subplots(figsize=(10, 6))

    # Calcular estadísticas
    media = np.mean(datos)
    mediana = np.median(datos)
    ci_95 = np.percentile(datos, [2.5, 97.5])

    # Histograma
    ax.hist(datos, bins=30, color=COLORES["primary"],
            alpha=0.7, edgecolor='black', density=True)

    # Líneas de referencia
    ax.axvline(media, color='red', linestyle='--', linewidth=2,
               label=f'Media: {media:.4f}')
    ax.axvline(mediana, color='green', linestyle=':', linewidth=2,
               label=f'Mediana: {mediana:.4f}')

    # Sombreado IC 95%
    ax.axvspan(ci_95[0], ci_95[1], alpha=0.2, color='gray',
               label=f'IC 95%: [{ci_95[0]:.4f}, {ci_95[1]:.4f}]')

    ax.set_xlabel('Prevalencia de Consumo', fontsize=12, fontweight='bold')
    ax.set_ylabel('Densidad', fontsize=12, fontweight='bold')
    ax.set_title('Distribución de Prevalencia de Consumo (Fórmula 1)',
                 fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='upper right', fontsize=10)
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    return fig


def grafico_histograma_rr(datos):
    """
    Histograma de distribución RR con media/mediana/IC

    Args:
        datos: Array con valores de RR

    Returns:
        Figura de matplotlib
    """
    fig, ax = plt.subplots(figsize=(10, 6))

    # Calcular estadísticas
    media = np.mean(datos)
    mediana = np.median(datos)
    ci_95 = np.percentile(datos, [2.5, 97.5])

    # Histograma
    ax.hist(datos, bins=30, color=COLORES["success"],
            alpha=0.7, edgecolor='black', density=True)

    # Líneas de referencia
    ax.axvline(media, color='red', linestyle='--', linewidth=2,
               label=f'Media: {media:.4f}')
    ax.axvline(mediana, color='green', linestyle=':', linewidth=2,
               label=f'Mediana: {mediana:.4f}')

    # Sombreado IC 95%
    ax.axvspan(ci_95[0], ci_95[1], alpha=0.2, color='gray',
               label=f'IC 95%: [{ci_95[0]:.4f}, {ci_95[1]:.4f}]')

    ax.set_xlabel('Riesgo Relativo', fontsize=12, fontweight='bold')
    ax.set_ylabel('Densidad', fontsize=12, fontweight='bold')
    ax.set_title('Distribución del Riesgo Relativo (Fórmula 2)',
                 fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='upper right', fontsize=10)
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    return fig


def grafico_casos_atribuibles(casos_array):
    """
    Distribución de casos atribuibles con IC 95%

    Args:
        casos_array: Array con casos atribuibles

    Returns:
        Figura de plotly
    """
    media = np.mean(casos_array)
    ci_95 = np.percentile(casos_array, [2.5, 97.5])

    fig = go.Figure()

    # Histograma
    fig.add_trace(go.Histogram(
        x=casos_array,
        nbinsx=40,
        name='Casos Atribuibles',
        marker_color=COLORES["success"],
        opacity=0.7
    ))

    # Líneas de referencia
    fig.add_vline(x=media, line_dash="dash", line_color="red",
                  annotation_text=f"Media: {media:,.0f}",
                  annotation_position="top right")

    fig.add_vrect(x0=ci_95[0], x1=ci_95[1],
                  fillcolor="gray", opacity=0.2,
                  annotation_text=f"IC 95%",
                  annotation_position="top left")

    fig.update_layout(
        title="Distribución de Casos Atribuibles",
        xaxis_title="Número de Casos",
        yaxis_title="Frecuencia",
        showlegend=False,
        template="plotly_white",
        height=500
    )

    return fig


def grafico_muertes_atribuibles(muertes_array):
    """
    Distribución de muertes atribuibles con IC 95%

    Args:
        muertes_array: Array con muertes atribuibles

    Returns:
        Figura de plotly
    """
    media = np.mean(muertes_array)
    ci_95 = np.percentile(muertes_array, [2.5, 97.5])

    fig = go.Figure()

    # Histograma
    fig.add_trace(go.Histogram(
        x=muertes_array,
        nbinsx=40,
        name='Muertes Atribuibles',
        marker_color=COLORES["warning"],
        opacity=0.7
    ))

    # Líneas de referencia
    fig.add_vline(x=media, line_dash="dash", line_color="red",
                  annotation_text=f"Media: {media:,.0f}",
                  annotation_position="top right")

    fig.add_vrect(x0=ci_95[0], x1=ci_95[1],
                  fillcolor="gray", opacity=0.2,
                  annotation_text=f"IC 95%",
                  annotation_position="top left")

    fig.update_layout(
        title="Distribución de Muertes Atribuibles",
        xaxis_title="Número de Muertes",
        yaxis_title="Frecuencia",
        showlegend=False,
        template="plotly_white",
        height=500
    )

    return fig


def grafico_convergencia_monte_carlo(df_resultados):
    """
    Gráfico de convergencia: media móvil de FAP vs iteraciones

    Args:
        df_resultados: DataFrame con resultados

    Returns:
        Figura de plotly
    """
    # Calcular media acumulada
    fap_acumulado = df_resultados["FAP"].expanding().mean()

    fig = go.Figure()

    # Línea de convergencia
    fig.add_trace(go.Scatter(
        x=df_resultados["Iteracion"],
        y=fap_acumulado,
        mode='lines',
        name='Media Acumulada FAP',
        line=dict(color=COLORES["primary"], width=2)
    ))

    # Banda de confianza
    rolling_std = df_resultados["FAP"].expanding().std()
    fig.add_trace(go.Scatter(
        x=df_resultados["Iteracion"],
        y=fap_acumulado + 1.96 * rolling_std,
        mode='lines',
        name='IC 95% Superior',
        line=dict(width=0),
        showlegend=False
    ))

    fig.add_trace(go.Scatter(
        x=df_resultados["Iteracion"],
        y=fap_acumulado - 1.96 * rolling_std,
        mode='lines',
        name='IC 95% Inferior',
        fill='tonexty',
        line=dict(width=0),
        fillcolor='rgba(46, 134, 171, 0.2)',
        showlegend=False
    ))

    fig.update_layout(
        title="Convergencia Monte Carlo - FAP",
        xaxis_title="Número de Iteraciones",
        yaxis_title="FAP (Media Acumulada)",
        template="plotly_white",
        height=500
    )

    return fig


def tabla_estadisticas_completa(df_resultados):
    """
    Tabla interactiva con estadísticas de todas las variables

    Args:
        df_resultados: DataFrame con resultados

    Returns:
        DataFrame formateado para mostrar
    """
    variables = [
        "Prevalencia_Consumo",
        "RR_Diabetes",
        "FAP",
        "Casos_Atribuibles",
        "Muertes_Atribuibles"
    ]

    tabla = []

    for var in variables:
        if var in df_resultados.columns:
            datos = df_resultados[var]
            ci_95 = np.percentile(datos, [2.5, 97.5])

            tabla.append({
                "Variable": var.replace("_", " "),
                "n": len(datos),
                "Media": f"{np.mean(datos):.4f}",
                "Mediana": f"{np.median(datos):.4f}",
                "σ": f"{np.std(datos):.4f}",
                "Mín": f"{np.min(datos):.4f}",
                "Máx": f"{np.max(datos):.4f}",
                "IC 95%": f"[{ci_95[0]:.4f}, {ci_95[1]:.4f}]"
            })

    return pd.DataFrame(tabla)


def grafico_qq_plot(datos, variable_name):
    """
    Q-Q plot para verificar normalidad

    Args:
        datos: Array de datos
        variable_name: Nombre de la variable

    Returns:
        Figura de matplotlib
    """
    fig, ax = plt.subplots(figsize=(8, 8))

    # Generar Q-Q plot
    stats.probplot(datos, dist="norm", plot=ax)

    # Realizar test de Shapiro-Wilk
    shapiro_stat, shapiro_p = stats.shapiro(datos)

    # Color según resultado del test
    color = COLORES["success"] if shapiro_p > 0.05 else COLORES["warning"]

    ax.get_lines()[0].set_marker('o')
    ax.get_lines()[0].set_markerfacecolor(color)
    ax.get_lines()[0].set_markeredgecolor('black')
    ax.get_lines()[0].set_markersize(5)

    ax.set_title(
        f'Q-Q Plot: {variable_name}\n'
        f'Shapiro-Wilk p-value: {shapiro_p:.4f}',
        fontsize=12,
        fontweight='bold'
    )
    ax.set_xlabel('Cuantiles Teóricos', fontsize=11)
    ax.set_ylabel('Cuantiles Observados', fontsize=11)
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    return fig


def grafico_matriz_correlacion(df_resultados):
    """
    Heatmap de matriz de correlación

    Args:
        df_resultados: DataFrame con resultados

    Returns:
        Figura de plotly
    """
    # Seleccionar variables numéricas principales
    columnas = [
        "Prevalencia_Consumo",
        "RR_Diabetes",
        "RR_Individual",
        "FAP",
        "Casos_Atribuibles"
    ]

    df_subset = df_resultados[columnas]
    correlacion = df_subset.corr()

    fig = go.Figure(data=go.Heatmap(
        z=correlacion.values,
        x=[col.replace("_", " ") for col in correlacion.columns],
        y=[col.replace("_", " ") for col in correlacion.index],
        colorscale='RdBu',
        zmid=0,
        text=correlacion.values,
        texttemplate='%{text:.3f}',
        textfont={"size": 10},
        colorbar=dict(title="Correlación")
    ))

    fig.update_layout(
        title="Matriz de Correlación de Variables",
        template="plotly_white",
        height=600,
        width=700
    )

    return fig


def grafico_boxplot_comparativo(df_resultados):
    """
    Box plots comparativos de las principales variables

    Args:
        df_resultados: DataFrame con resultados

    Returns:
        Figura de plotly
    """
    # Normalizar datos para comparación visual
    variables = ["FAP", "Prevalencia_Consumo", "RR_Diabetes"]

    datos_normalizados = []
    for var in variables:
        if var in df_resultados.columns:
            datos = df_resultados[var]
            # Normalizar a escala 0-1
            norm = (datos - datos.min()) / (datos.max() - datos.min())
            for val in norm:
                datos_normalizados.append({
                    "Variable": var.replace("_", " "),
                    "Valor Normalizado": val
                })

    df_norm = pd.DataFrame(datos_normalizados)

    fig = px.box(df_norm, x="Variable", y="Valor Normalizado",
                 color="Variable",
                 color_discrete_sequence=[
                     COLORES["primary"],
                     COLORES["success"],
                     COLORES["info"]
                 ])

    fig.update_layout(
        title="Distribución Comparativa (Valores Normalizados)",
        template="plotly_white",
        height=500,
        showlegend=False
    )

    return fig
