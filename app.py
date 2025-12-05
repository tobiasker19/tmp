import streamlit as st
import requests
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import date, timedelta

st.set_page_config(page_title="Analisis Meteorologico - Open-Meteo", layout="wide")

# ----------------------------
# 1. Utilidades (Funciones de carga y transformación)
# ----------------------------
def fetch_weather(lat, lon, start_date, end_date):
    """Consulta la API de Open-Meteo, cambiando entre Forecast y Archive segun la fecha."""
    
    # Determinamos que API usar basandonos en la antiguedad de la fecha de inicio
    # La API de Forecast solo aguanta hasta ~90 dias hacia atras.
    d_start = date.fromisoformat(start_date)
    d_today = date.today()
    delta_days = (d_today - d_start).days

    if delta_days > 80: # Usamos un margen seguro
        base = "https://archive-api.open-meteo.com/v1/archive"
        # Nota: La API de archivo a veces tarda unos dias en tener la data de "hoy",
        # pero es necesaria para fechas antiguas (ej: 2024).
    else:
        base = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "temperature_2m,relativehumidity_2m,precipitation,windspeed_10m",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
        "start_date": start_date,
        "end_date": end_date,
        "timezone": "auto"
    }
    
    try:
        r = requests.get(base, params=params, timeout=15)
        r.raise_for_status()
        return r.json()
    except requests.RequestException as e:
        st.error(f"Error al conectar con la API ({base}): {e}")
        if delta_days > 80:
            st.warning("Estas consultando datos historicos. Asegurate de que la API de Archivo este disponible.")
        return None

def hourly_to_df(hourly_json):
    """Convierte JSON horario a DataFrame."""
    df = pd.DataFrame(hourly_json)
    df['time'] = pd.to_datetime(df['time'])
    return df

def daily_to_df(daily_json):
    """Convierte JSON diario a DataFrame."""
    df = pd.DataFrame(daily_json)
    df['time'] = pd.to_datetime(df['time'])
    return df

# ----------------------------
# 2. UI: Sidebar - Selección de Parámetros
# ----------------------------
st.sidebar.title("Parametros de Consulta")

# Lista de ciudades para facilitar la entrada
cities = {
    "Santiago, Chile": (-33.45, -70.6667),
    "Valparaiso, Chile": (-33.0472, -71.6127),
    "Buenos Aires, Argentina": (-34.6037, -58.3816),
    "Madrid, Espana": (40.4168, -3.7038),
    "Londres, UK": (51.5074, -0.1278),
    "Tokio, Japon": (35.6762, 139.6503),
    "Personalizar (ingresar coordenadas)": None
}

city = st.sidebar.selectbox("Selecciona ciudad", list(cities.keys()))

if cities[city] is None:
    lat = st.sidebar.number_input("Latitud", value=-33.45, format="%.6f")
    lon = st.sidebar.number_input("Longitud", value=-70.6667, format="%.6f")
else:
    lat, lon = cities[city]

# Rango de fechas
today = date.today()
default_start = today - timedelta(days=7)
start_date = st.sidebar.date_input("Fecha inicio", default_start)
end_date = st.sidebar.date_input("Fecha fin", today)

if start_date > end_date:
    st.sidebar.error("La fecha inicio no puede ser posterior a la fecha fin.")

# Opciones de procesamiento
st.sidebar.markdown("---")
st.sidebar.subheader("Opciones de Procesamiento")
resample_hours = st.sidebar.slider("Re-muestreo (horas)", 1, 24, 1, help="Agrupa los datos horarios en intervalos más grandes.")
apply_smoothing = st.sidebar.checkbox("Aplicar suavizado (media movil)", value=False, help="Suaviza las curvas usando una ventana de 3 periodos.")

# ----------------------------
# 3. Lógica de Estado y Ejecución
# ----------------------------
if 'weather_data' not in st.session_state:
    st.session_state.weather_data = None
if 'weather_city' not in st.session_state:
    st.session_state.weather_city = ""

if st.sidebar.button("Descargar y analizar"):
    with st.spinner("Consultando API y procesando datos..."):
        raw_data = fetch_weather(lat, lon, start_date.isoformat(), end_date.isoformat())
        if raw_data:
            st.session_state.weather_data = raw_data
            st.session_state.weather_city = city
        else:
            st.stop()

# ----------------------------
# 4. Visualización y Análisis
# ----------------------------
if st.session_state.weather_data is not None:
    data = st.session_state.weather_data
    current_city = st.session_state.weather_city
    
    # Validacion basica de respuesta
    if "hourly" not in data or "time" not in data["hourly"]:
        st.error("La API devolvio datos pero no contienen la serie horaria esperada.")
        st.stop()

    hourly = hourly_to_df(data["hourly"])
    
    # Re-muestreo
    if resample_hours > 1:
        numeric_cols = ['temperature_2m', 'precipitation', 'windspeed_10m', 'relativehumidity_2m']
        cols_to_resample = [c for c in numeric_cols if c in hourly.columns]
        hourly = hourly.set_index('time')[cols_to_resample].resample(f"{resample_hours}H").mean().reset_index()

    # Suavizado
    if apply_smoothing:
        for c in ['temperature_2m', 'windspeed_10m', 'precipitation', 'relativehumidity_2m']:
            if c in hourly.columns:
                hourly[c] = hourly[c].rolling(window=3, min_periods=1).mean()

    # Datos diarios
    daily = None
    if "daily" in data and "time" in data["daily"]:
        daily = daily_to_df(data["daily"])

    # Header y KPIs
    st.title(f"Analisis Meteorologico: {current_city}")
    
    col1, col2, col3, col4 = st.columns(4)
    avg_temp = hourly['temperature_2m'].mean()
    total_precip = hourly['precipitation'].sum()
    max_wind = hourly['windspeed_10m'].max()
    
    col1.metric("Temperatura Promedio", f"{avg_temp:.1f} C")
    col2.metric("Precipitacion Total", f"{total_precip:.1f} mm")
    col3.metric("Viento Maximo", f"{max_wind:.1f} km/h")
    col4.metric("Lat/Lon", f"{lat}/{lon}")

    # Interpretacion Textual
    st.markdown("---")
    st.subheader("Interpretacion de Resultados")
    analisis_txt = f"""
    Durante el periodo del **{start_date} al {end_date}**, la temperatura media fue de **{avg_temp:.1f} C**. 
    Se acumularon **{total_precip:.2f} mm** de precipitacion. 
    Los vientos maximos registrados fueron de **{max_wind} km/h**.
    """
    st.info(analisis_txt)

    # Tabs de Graficos
    st.markdown("---")
    tab1, tab2, tab3 = st.tabs(["Variables Temporales", "Correlaciones", "Resumen Diario"])

    with tab1:
        st.subheader("Evolucion Temporal")
        if 'temperature_2m' in hourly.columns:
            fig_temp = px.line(hourly, x='time', y='temperature_2m', 
                               labels={'time': 'Hora', 'temperature_2m': 'Temp (C)'},
                               title='Temperatura')
            st.plotly_chart(fig_temp, use_container_width=True)

        if 'precipitation' in hourly.columns:
            fig_prec = px.bar(hourly, x='time', y='precipitation',
                              labels={'time': 'Hora', 'precipitation': 'Lluvia (mm)'},
                              title='Precipitacion')
            st.plotly_chart(fig_prec, use_container_width=True)

    with tab2:
        col_a, col_b = st.columns(2)
        with col_a:
            # NOTA: trendline="ols" requiere 'statsmodels' instalado.
            if 'relativehumidity_2m' in hourly.columns and 'temperature_2m' in hourly.columns:
                try:
                    fig_scatter = px.scatter(hourly, x='temperature_2m', y='relativehumidity_2m',
                                            trendline="ols",
                                            title='Correlacion: Temp vs Humedad')
                except Exception:
                    # Fallback por si no esta statsmodels instalado
                    fig_scatter = px.scatter(hourly, x='temperature_2m', y='relativehumidity_2m',
                                            title='Correlacion: Temp vs Humedad (Sin linea de tendencia)')
                st.plotly_chart(fig_scatter, use_container_width=True)

        with col_b:
            if 'windspeed_10m' in hourly.columns:
                hourly['fecha_solo'] = hourly['time'].dt.date
                fig_box = px.box(hourly, x='fecha_solo', y='windspeed_10m',
                                 title='Distribucion del Viento')
                st.plotly_chart(fig_box, use_container_width=True)

    with tab3:
        if daily is not None:
            st.subheader("Resumen Diario")
            fig_daily = px.line(daily, x='time', y=['temperature_2m_max', 'temperature_2m_min'],
                                title='Temperaturas Extremas', markers=True)
            st.plotly_chart(fig_daily, use_container_width=True)
        else:
            st.warning("Sin datos diarios disponibles.")

    # Explorador
    st.markdown("---")
    st.subheader("Explorador de Datos")
    rango_horas = st.slider("Rango de filas:", 0, len(hourly)-1, (0, min(24, len(hourly)-1)))
    st.dataframe(hourly.iloc[rango_horas[0]:rango_horas[1]+1], use_container_width=True)

    # Exportar
    csv = hourly.to_csv(index=False).encode('utf-8')
    st.download_button("Descargar CSV", csv, "datos_clima.csv", "text/csv")

else:
    st.title("Bienvenido al Analizador Meteorologico")
    st.markdown("Selecciona una ciudad y un rango de fechas en el panel lateral.")
    st.info("Soporta fechas historicas (Archive API) y pronosticos recientes (Forecast API).")