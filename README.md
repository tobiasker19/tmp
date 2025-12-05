# Aplicación de Análisis Meteorológico con Streamlit

## Descripción del proyecto

Esta aplicación web interactiva ha sido desarrollada como parte de la evaluación Solemne 3 para la asignatura Taller de Programación II. Su objetivo principal es consumir datos meteorológicos históricos y de pronóstico desde la API pública Open-Meteo, procesarlos y visualizarlos mediante gráficos interactivos.

La herramienta permite a los usuarios seleccionar ciudades predefinidas o ingresar coordenadas geográficas personalizadas para analizar variables como temperatura, precipitación, velocidad del viento y humedad relativa.

## Características principales

- **Consumo de API REST:** Conexión directa a Open-Meteo sin necesidad de credenciales privadas.
- **Visualización interactiva:** Uso de la librería Plotly para generar gráficos dinámicos de líneas, barras y dispersión.
- **Análisis de datos:** Cálculo de estadísticas descriptivas y generación automática de conclusiones preliminares basadas en los datos consultados.
- **Persistencia de estado:** Implementación de `session_state` para mantener los datos visibles durante la interacción con los filtros.
- **Exportación de datos:** Funcionalidad para descargar los datos procesados en formato CSV.

## Requisitos del sistema

- Python 3.8 o superior.
- Conexión a internet estable (para consultar la API).

## Instrucciones de instalación

1.  Asegúrese de tener Python instalado en su sistema.
2.  Descargue o clone los archivos de este proyecto en una carpeta local.
3.  Abra una terminal o línea de comandos en la carpeta del proyecto.
4.  Instale las dependencias necesarias ejecutando el siguiente comando:

```bash
pip install -r requirements.txt
```

## Instrucciones de ejecución

Desde la terminal, dentro de la carpeta del proyecto, ejecute el siguiente comando para iniciar la aplicación:

```bash
streamlit run app.py
```

La aplicación se abrirá automáticamente en su navegador web predeterminado. Si no sucede, copie y pegue la dirección URL que aparece en la terminal (usualmente `http://localhost:8501`).

## Uso de la aplicación

- **Menú lateral:** Utilice el panel izquierdo para configurar los parámetros de búsqueda (ciudad, fechas, opciones de suavizado).
- **Descargar y analizar:** Presione el botón para realizar la consulta a la API.
- **Pestañas de visualización:** Navegue entre las pestañas "Variables Temporales", "Correlaciones y Distribución" y "Datos Diarios" para ver los diferentes gráficos.
- **Explorador de datos:** En la parte inferior, utilice el deslizador para filtrar la tabla de datos crudos y presione el botón de descarga si desea guardar el archivo CSV.

## Estructura del proyecto

- `pp.py`: Código fuente principal de la aplicación Streamlit.
- `requirements.txt`: Lista de librerías de Python necesarias.
- `README.md`: Archivo de documentación.

## Autores

- Martín Lemus y Milovan Retamales - Universidad San Sebastián
- Asignatura: Taller de Programación II
- Fecha: Diciembre 2025
