import pandas as pd
import numpy as np
import json
import os
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, DBSCAN, AgglomerativeClustering
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score, calinski_harabasz_score

DATASET_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dataset_estudiantes_unjfsc.csv")
df = pd.read_csv(DATASET_PATH)

features = ["Promedio Ponderado", "Asistencia", "Cursos Desaprobados", "Uso del Aula Virtual", "Participación", "Edad"]
X = df[features].fillna(df[features].mean())

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Subsample for metrics calculation (to avoid slow silhouette score execution on 12500 points)
sample_size = min(2000, len(df))
sample_indices = np.random.RandomState(42).choice(len(df), sample_size, replace=False)
X_sample = X_scaled[sample_indices]

results = {}

# 1. K-Means
print("Running K-Means...")
kmeans = KMeans(n_clusters=4, init="k-means++", max_iter=300, random_state=42)
labels_km = kmeans.fit_predict(X_scaled)
labels_km_sample = labels_km[sample_indices]
sil_km = silhouette_score(X_sample, labels_km_sample)
cal_km = calinski_harabasz_score(X_sample, labels_km_sample)

df["km_cluster"] = labels_km
results["kmeans"] = {
    "silhouette": float(sil_km),
    "calinski": float(cal_km),
    "sizes": df["km_cluster"].value_counts().to_dict()
}

# 2. DBSCAN
print("Running DBSCAN...")
dbscan = DBSCAN(eps=0.5, min_samples=15)
labels_db = dbscan.fit_predict(X_scaled)
labels_db_sample = labels_db[sample_indices]
unique_labels_db = set(labels_db_sample) - {-1}
if len(unique_labels_db) > 1:
    sil_db = silhouette_score(X_sample, labels_db_sample)
    cal_db = calinski_harabasz_score(X_sample, labels_db_sample)
else:
    sil_db = 0.0
    cal_db = 0.0

df["db_cluster"] = labels_db
results["dbscan"] = {
    "silhouette": float(sil_db),
    "calinski": float(cal_db),
    "sizes": df["db_cluster"].value_counts().to_dict()
}

# 3. Hierarchical
print("Running Hierarchical...")
hierarchical = AgglomerativeClustering(n_clusters=4, linkage="ward")
labels_hier = hierarchical.fit_predict(X_scaled)
labels_hier_sample = labels_hier[sample_indices]
sil_hier = silhouette_score(X_sample, labels_hier_sample)
cal_hier = calinski_harabasz_score(X_sample, labels_hier_sample)

df["hier_cluster"] = labels_hier
results["hierarchical"] = {
    "silhouette": float(sil_hier),
    "calinski": float(cal_hier),
    "sizes": df["hier_cluster"].value_counts().to_dict()
}

print("\n--- RESULTS ---")
print(json.dumps(results, indent=4))

# Let's also print statistics per cluster for KMeans to document them nicely
print("\n--- K-MEANS PROFILES ---")
for cluster in sorted(df["km_cluster"].unique()):
    group = df[df["km_cluster"] == cluster]
    print(f"\nCluster {cluster + 1}:")
    print(f"  Size: {len(group)} ({len(group)/len(df)*100:.1f}%)")
    print(f"  Avg GPA: {group['Promedio Ponderado'].mean():.2f}")
    print(f"  Avg Attendance: {group['Asistencia'].mean():.1f}%")
    print(f"  Avg Virtual Hours: {group['Uso del Aula Virtual'].mean():.1f}")
    print(f"  Avg Participation: {group['Participación'].mean():.1f}/10")
    print(f"  Avg Age: {group['Edad'].mean():.1f}")
    print(f"  NSE Mode: {group['Condición Socioeconómica'].mode()[0]}")
    failing = (group['Promedio Ponderado'] < 11.0).mean() * 100
    critical_att = (group['Asistencia'] < 70.0).mean() * 100
    print(f"  Failing %: {failing:.1f}%")
    print(f"  Critical Attendance %: {critical_att:.1f}%")
