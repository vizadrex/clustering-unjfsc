# 🎓 Clustering UNJFSC — Análisis de riesgo académico con Machine Learning

![Panel de clustering de riesgo académico](docs/captura.png)

Dashboard web que agrupa a los estudiantes de la **Universidad Nacional José Faustino Sánchez Carrión (UNJFSC)** en perfiles de comportamiento usando **clustering no supervisado** (K-Means, DBSCAN y clustering jerárquico), para detectar de forma temprana el riesgo de deserción y bajo rendimiento.

Proyecto del curso *Gestión del Conocimiento y Aprendizaje Organizacional* — Ingeniería de Sistemas.

## ¿Qué hace?

- Procesa un dataset de **12,500 estudiantes** con variables demográficas, académicas y de uso del aula virtual.
- Permite **entrenar en vivo** tres algoritmos de clustering desde el navegador y comparar resultados:
  - **K-Means** (particional, con selección de K)
  - **DBSCAN** (por densidad, detecta outliers)
  - **Jerárquico aglomerativo**
- Calcula métricas de calidad reales: **coeficiente de silueta** y **Calinski-Harabasz**.
- Visualiza los clusters en 2D mediante **PCA** con gráficos interactivos de **Plotly.js**.
- Muestra estadísticas por cluster (promedio ponderado, asistencia, nivel socioeconómico...) para que un tutor pueda interpretar cada perfil.

## Tecnologías

- **Backend:** Python, Flask, scikit-learn, pandas, NumPy
- **Frontend:** HTML + CSS + JavaScript puro, Plotly.js
- **Datos:** dataset generado con un motor de simulación probabilística ([data_extraction.py](data_extraction.py)) calibrado con correlaciones de fuentes oficiales (SUNEDU, INEI), más un dataset real de admisión obtenido con [real_data_scraper.py](real_data_scraper.py)

## Cómo ejecutarlo

```bash
pip install -r requirements.txt
python server.py
```

Abre http://localhost:5000 y usa el panel para elegir algoritmo, parámetros y re-entrenar.

## Estructura del proyecto

```
├── server.py                    # API Flask: /api/stats, /api/cluster (entrena y responde JSON)
├── static/                      # Frontend: index.html, app.js, styles.css
├── data_extraction.py           # Generador del dataset sintético calibrado
├── real_data_scraper.py         # Scraper del dataset real de admisión
├── analisis_datos_inicial.py    # Análisis de calidad/consistencia del dataset
├── dataset_estudiantes_unjfsc.csv
├── dataset_real_admision.csv
└── documentacion_tecnica.md     # Informe técnico completo (fundamentos matemáticos, pipeline, resultados)
```

## Documentación

En [documentacion_tecnica.md](documentacion_tecnica.md) está el informe completo del proyecto: arquitectura, fundamentos matemáticos de cada algoritmo (función objetivo de K-Means, métricas de silueta, etc.), diseño del dataset y conclusiones.

## Lo que aprendí con este proyecto

- Aplicar clustering no supervisado a un problema real de analítica educativa y, sobre todo, **interpretar** los clusters (no solo entrenarlos).
- La importancia de la **estandarización (Z-score)** y de la reducción dimensional (PCA) para visualizar datos multidimensionales.
- Construir una API que entrena modelos en tiempo real y un frontend que consume los resultados.
