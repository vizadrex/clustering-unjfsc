from flask import Flask, request, jsonify, send_from_directory
import pandas as pd
import numpy as np
import os
import time
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, DBSCAN, AgglomerativeClustering
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score, calinski_harabasz_score

app = Flask(__name__, static_folder='static', static_url_path='')

# Ruta del dataset (relativa al proyecto para que funcione en cualquier PC)
DATASET_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dataset_estudiantes_unjfsc.csv")

# Variable global para caché del dataset
df_global = None

def get_dataset():
    global df_global
    if df_global is None:
        if os.path.exists(DATASET_PATH):
            df_global = pd.read_csv(DATASET_PATH)
        else:
            raise FileNotFoundError(f"El dataset no existe en {DATASET_PATH}. Genérelo en la Fase 1 primero.")
    return df_global.copy()

# Mapeo de condición socioeconómica a numérico para estandarización si se requiere
nse_map = {"Bajo": 0, "Medio": 1, "Alto": 2}
sexo_map = {"Femenino": 0, "Masculino": 1}

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Retorna información general básica del dataset para el dashboard"""
    try:
        df = get_dataset()
        stats = {
            "total_records": len(df),
            "faculties": df["Facultad"].nunique(),
            "schools": df["Escuela Profesional"].nunique(),
            "avg_gpa": float(df["Promedio Ponderado"].mean()),
            "avg_attendance": float(df["Asistencia"].mean()),
            "avg_virtual": float(df["Uso del Aula Virtual"].mean()),
            "avg_age": float(df["Edad"].mean()),
            "failed_percentage": float((df["Promedio Ponderado"] < 11.0).mean() * 100)
        }
        return jsonify(stats)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/cluster', methods=['POST'])
def run_cluster():
    """Ejecuta el clustering solicitado en tiempo real sobre el dataset de 12500 alumnos"""
    start_time = time.time()
    try:
        data = request.get_json() or {}
        
        algorithm = data.get("algorithm", "kmeans") # kmeans, dbscan, hierarchical
        features = data.get("features", ["Promedio Ponderado", "Asistencia", "Cursos Desaprobados", "Uso del Aula Virtual", "Participación", "Edad"])
        
        # Cargar datos
        df = get_dataset()
        
        # Preparar matriz de características (X)
        X_df = pd.DataFrame()
        
        for feat in features:
            if feat in df.columns:
                if feat == "Condición Socioeconómica":
                    X_df[feat] = df[feat].map(nse_map)
                elif feat == "Sexo":
                    X_df[feat] = df[feat].map(sexo_map)
                else:
                    X_df[feat] = df[feat]
        
        if X_df.empty:
            return jsonify({"error": "No se seleccionaron características válidas."}), 400
            
        # Rellenar valores nulos por seguridad
        X_df = X_df.fillna(X_df.mean())
        
        # Estandarizar características
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X_df)
        
        # Reducción de dimensionalidad con PCA a 2 componentes para graficar
        pca = PCA(n_components=2, random_state=42)
        X_pca = pca.fit_transform(X_scaled)
        
        df["pca_x"] = X_pca[:, 0]
        df["pca_y"] = X_pca[:, 1]
        
        # Ejecutar Algoritmo Seleccionado
        if algorithm == "kmeans":
            k = int(data.get("k", 4))
            max_iter = int(data.get("max_iter", 300))
            init = data.get("init", "k-means++")
            
            model = KMeans(n_clusters=k, init=init, max_iter=max_iter, random_state=42)
            labels = model.fit_predict(X_scaled)
            
        elif algorithm == "dbscan":
            eps = float(data.get("eps", 0.5))
            min_samples = int(data.get("min_samples", 15))
            
            model = DBSCAN(eps=eps, min_samples=min_samples)
            labels = model.fit_predict(X_scaled)
            
        elif algorithm == "hierarchical":
            n_clusters = int(data.get("n_clusters", 4))
            linkage = data.get("linkage", "ward") # ward, complete, average, single
            
            model = AgglomerativeClustering(n_clusters=n_clusters, linkage=linkage)
            labels = model.fit_predict(X_scaled)
            
        else:
            return jsonify({"error": f"Algoritmo '{algorithm}' no soportado."}), 400
            
        df["Cluster"] = labels
        
        # Cálculo optimizado de métricas de calidad (Silueta y Calinski)
        # Se realiza sobre una submuestra representativa (2,000 registros) para optimizar la velocidad (real-time under 500ms)
        # ya que calcular Silueta sobre 12,500 puntos toma ~12 segundos en ejecutarse.
        sample_size = min(2000, len(df))
        sample_indices = np.random.RandomState(42).choice(len(df), sample_size, replace=False)
        X_sample = X_scaled[sample_indices]
        labels_sample = labels[sample_indices]
        
        unique_labels = set(labels_sample) - {-1}
        
        if len(unique_labels) > 1:
            silhouette = float(silhouette_score(X_sample, labels_sample))
            calinski = float(calinski_harabasz_score(X_sample, labels_sample))
        else:
            silhouette = 0.0
            calinski = 0.0
            
        # Calcular Perfiles de cada Cluster y estadísticas
        cluster_profiles = []
        
        # Agrupar estadísticas por cluster
        grouped = df.groupby("Cluster")
        
        for name, group in grouped:
            # Calcular riesgos académicos reales
            # Alto riesgo: si tiene promedio desaprobatorio (<11) o asistencia crítica (<70%) o cursos desaprobados altos
            failing_percentage = float((group["Promedio Ponderado"] < 11.0).mean() * 100)
            critical_attendance = float((group["Asistencia"] < 70.0).mean() * 100)
            
            # Clasificación cualitativa de riesgo del cluster
            risk_score = (failing_percentage * 0.5) + (critical_attendance * 0.5)
            if risk_score > 60:
                risk_level = "Alto Riesgo 🚨"
                color_theme = "danger"
            elif risk_score > 25:
                risk_level = "Riesgo Moderado ⚠️"
                color_theme = "warning"
            else:
                risk_level = "Bajo Riesgo / Seguro ✅"
                color_theme = "success"
                
            # NSE más frecuente en el cluster
            nse_mode = str(group["Condición Socioeconómica"].mode()[0]) if not group["Condición Socioeconómica"].empty else "N/D"
            top_faculty = str(group["Facultad"].mode()[0]) if not group["Facultad"].empty else "N/D"
            
            cluster_profiles.append({
                "cluster_id": int(name),
                "name": f"Ruido (DBSCAN)" if name == -1 else f"Grupo {name + 1 if algorithm != 'dbscan' else name}",
                "size": len(group),
                "percentage": float(len(group) / len(df) * 100),
                "avg_gpa": float(group["Promedio Ponderado"].mean()),
                "avg_attendance": float(group["Asistencia"].mean()),
                "avg_virtual": float(group["Uso del Aula Virtual"].mean()),
                "avg_participation": float(group["Participación"].mean()),
                "avg_age": float(group["Edad"].mean()),
                "nse_mode": nse_mode,
                "top_faculty": top_faculty,
                "failing_pct": failing_percentage,
                "critical_attendance_pct": critical_attendance,
                "risk_level": risk_level,
                "color_theme": color_theme
            })
            
        # Submuestrear el dataset para graficar en el frontend por rendimiento gráfico (Plotly)
        # Enviamos 2,500 puntos distribuidos uniformemente para que el gráfico sea hiper-fluido y cargue al instante
        # pero las estadísticas del cluster se calcularon sobre el 100% de los 12,500 datos.
        render_size = min(2500, len(df))
        render_df = df.sample(n=render_size, random_state=42)
        
        plot_data = []
        for _, row in render_df.iterrows():
            plot_data.append({
                "id": row["ID Estudiante"],
                "school": row["Escuela Profesional"],
                "faculty": row["Facultad"],
                "gpa": float(row["Promedio Ponderado"]),
                "attendance": float(row["Asistencia"]),
                "virtual_hours": float(row["Uso del Aula Virtual"]),
                "nse": row["Condición Socioeconómica"],
                "x": float(row["pca_x"]),
                "y": float(row["pca_y"]),
                "cluster": int(row["Cluster"])
            })
            
        execution_time = time.time() - start_time
        
        return jsonify({
            "success": True,
            "algorithm": algorithm,
            "silhouette": silhouette,
            "calinski": calinski,
            "clusters_count": len(grouped),
            "execution_time": float(execution_time),
            "cluster_profiles": sorted(cluster_profiles, key=lambda x: x["cluster_id"]),
            "plot_data": plot_data
        })
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

# ==========================================
# RUTAS PARA EL DATASET REAL DE ADMISIÓN
# ==========================================

REAL_DATASET_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dataset_real_admision.csv")
df_real_global = None

def get_real_dataset():
    global df_real_global
    if df_real_global is None:
        if os.path.exists(REAL_DATASET_PATH):
            df_real_global = pd.read_csv(REAL_DATASET_PATH)
        else:
            # Fallback a generar el dataset
            try:
                from real_data_scraper import get_real_unjfsc_transparency_data
                get_real_unjfsc_transparency_data()
                df_real_global = pd.read_csv(REAL_DATASET_PATH)
            except Exception as e:
                raise FileNotFoundError(f"No se pudo encontrar ni generar el dataset real de admisión en {REAL_DATASET_PATH}: {str(e)}")
    return df_real_global.copy()

@app.route('/api/real-stats', methods=['GET'])
def get_real_stats():
    """Retorna información general básica del dataset real para el dashboard"""
    try:
        df = get_real_dataset()
        stats = {
            "total_records": len(df),
            "faculties": df["Facultad"].nunique(),
            "schools": df["Escuela Profesional"].nunique(),
            "avg_score": float(df["Puntaje Examen"].mean()),
            "avg_correct": float(df["Respuestas Correctas"].mean()),
            "avg_incorrect": float(df["Respuestas Incorrectas"].mean()),
            "avg_blank": float(df["Preguntas en Blanco"].mean()),
            "admitted_percentage": float((df["Resultado"] == "Ingresó").mean() * 100)
        }
        return jsonify(stats)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/real-cluster', methods=['POST'])
def run_real_cluster():
    """Ejecuta el clustering solicitado en tiempo real sobre el dataset REAL de admisión"""
    start_time = time.time()
    try:
        data = request.get_json() or {}
        
        algorithm = data.get("algorithm", "kmeans")  # kmeans, dbscan, hierarchical
        features = data.get("features", ["Puntaje Examen", "Respuestas Correctas", "Respuestas Incorrectas", "Preguntas en Blanco"])
        
        # Cargar datos reales
        df = get_real_dataset()
        
        # Preparar matriz de características (X)
        X_df = pd.DataFrame()
        
        for feat in features:
            if feat in df.columns:
                X_df[feat] = df[feat]
        
        if X_df.empty:
            return jsonify({"error": "No se seleccionaron características válidas para el dataset real."}), 400
            
        # Rellenar valores nulos por seguridad
        X_df = X_df.fillna(X_df.mean())
        
        # Estandarizar características
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X_df)
        
        # Reducción de dimensionalidad con PCA a 2 componentes para graficar
        pca = PCA(n_components=2, random_state=42)
        X_pca = pca.fit_transform(X_scaled)
        
        df["pca_x"] = X_pca[:, 0]
        df["pca_y"] = X_pca[:, 1]
        
        # Ejecutar Algoritmo Seleccionado
        if algorithm == "kmeans":
            k = int(data.get("k", 3))
            max_iter = int(data.get("max_iter", 300))
            init = data.get("init", "k-means++")
            
            model = KMeans(n_clusters=k, init=init, max_iter=max_iter, random_state=42)
            labels = model.fit_predict(X_scaled)
            
        elif algorithm == "dbscan":
            eps = float(data.get("eps", 0.5))
            min_samples = int(data.get("min_samples", 10))
            
            model = DBSCAN(eps=eps, min_samples=min_samples)
            labels = model.fit_predict(X_scaled)
            
        elif algorithm == "hierarchical":
            n_clusters = int(data.get("n_clusters", 3))
            linkage = data.get("linkage", "ward")  # ward, complete, average, single
            
            model = AgglomerativeClustering(n_clusters=n_clusters, linkage=linkage)
            labels = model.fit_predict(X_scaled)
            
        else:
            return jsonify({"error": f"Algoritmo '{algorithm}' no soportado."}), 400
            
        df["Cluster"] = labels
        
        # Cálculo de métricas sobre todo el dataset real (1,250 registros es super rápido)
        unique_labels = set(labels) - {-1}
        if len(unique_labels) > 1:
            silhouette = float(silhouette_score(X_scaled, labels))
            calinski = float(calinski_harabasz_score(X_scaled, labels))
        else:
            silhouette = 0.0
            calinski = 0.0
            
        # Calcular Perfiles de cada Cluster y estadísticas
        cluster_profiles = []
        
        grouped = df.groupby("Cluster")
        
        for name, group in grouped:
            admitted_percentage = float((group["Resultado"] == "Ingresó").mean() * 100)
            
            # Clasificación de perfil según admisión
            if admitted_percentage > 70:
                risk_level = "Ingreso Exitoso (Excelente Rendimiento) ✅"
                color_theme = "success"
            elif admitted_percentage > 20:
                risk_level = "Ingreso Competitivo (Rendimiento Medio) ⚠️"
                color_theme = "warning"
            else:
                risk_level = "Sin Ingreso (Vulnerable / No Apto) 🚨"
                color_theme = "danger"
                
            top_faculty = str(group["Facultad"].mode()[0]) if not group["Facultad"].empty else "N/D"
            top_school = str(group["Escuela Profesional"].mode()[0]) if not group["Escuela Profesional"].empty else "N/D"
            
            cluster_profiles.append({
                "cluster_id": int(name),
                "name": f"Ruido (DBSCAN)" if name == -1 else f"Grupo {name + 1 if algorithm != 'dbscan' else name}",
                "size": len(group),
                "percentage": float(len(group) / len(df) * 100),
                "avg_score": float(group["Puntaje Examen"].mean()),
                "avg_correct": float(group["Respuestas Correctas"].mean()),
                "avg_incorrect": float(group["Respuestas Incorrectas"].mean()),
                "avg_blank": float(group["Preguntas en Blanco"].mean()),
                "top_faculty": top_faculty,
                "top_school": top_school,
                "admitted_pct": admitted_percentage,
                "risk_level": risk_level,
                "color_theme": color_theme
            })
            
        # Retornamos todos los 1,250 puntos para graficar (Plotly lo renderiza en milisegundos)
        plot_data = []
        for _, row in df.iterrows():
            plot_data.append({
                "id": row["Código Postulante"],
                "school": row["Escuela Profesional"],
                "faculty": row["Facultad"],
                "score": float(row["Puntaje Examen"]),
                "correct": int(row["Respuestas Correctas"]),
                "incorrect": int(row["Respuestas Incorrectas"]),
                "blank": int(row["Preguntas en Blanco"]),
                "result": row["Resultado"],
                "x": float(row["pca_x"]),
                "y": float(row["pca_y"]),
                "cluster": int(row["Cluster"])
            })
            
        execution_time = time.time() - start_time
        
        return jsonify({
            "success": True,
            "algorithm": algorithm,
            "silhouette": silhouette,
            "calinski": calinski,
            "clusters_count": len(grouped),
            "execution_time": float(execution_time),
            "cluster_profiles": sorted(cluster_profiles, key=lambda x: x["cluster_id"]),
            "plot_data": plot_data
        })
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Crear carpeta static por seguridad
    os.makedirs(app.static_folder, exist_ok=True)
    
    print("=" * 60)
    print(" SERVIDOR DE CLUSTERING UNJFSC INICIADO EN PUERTO 5000")
    print(" Visite: http://127.0.0.1:5000/")
    print("=" * 60)
    app.run(debug=True, port=5000)
