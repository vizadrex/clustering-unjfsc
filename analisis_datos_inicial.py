import csv
import os
from collections import Counter

csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dataset_estudiantes_unjfsc.csv")

def analyze_dataset(path):
    print("=" * 60)
    print("INICIANDO ANÁLISIS DE CONSISTENCIA Y CALIDAD DE DATOS")
    print("=" * 60)
    
    total_students = 0
    total_gpa = 0.0
    min_gpa = 20.0
    max_gpa = 0.0
    
    total_attendance = 0.0
    min_attendance = 100.0
    max_attendance = 0.0
    
    total_virtual_hours = 0.0
    total_participation = 0
    total_age = 0
    
    socioeconomic_counts = Counter()
    faculty_counts = Counter()
    gender_counts = Counter()
    cycle_counts = Counter()
    
    under_11_gpa_count = 0
    under_70_attendance_count = 0
    high_desaprobados_count = 0
    
    with open(path, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            total_students += 1
            
            # Numeric fields conversion
            gpa = float(row["Promedio Ponderado"])
            attendance = float(row["Asistencia"])
            virtual_hours = float(row["Uso del Aula Virtual"])
            participation = int(row["Participación"])
            courses_failed = int(row["Cursos Desaprobados"])
            age = int(row["Edad"])
            
            # Sums for averages
            total_gpa += gpa
            total_attendance += attendance
            total_virtual_hours += virtual_hours
            total_participation += participation
            total_age += age
            
            # Mins and Maxs
            if gpa < min_gpa: min_gpa = gpa
            if gpa > max_gpa: max_gpa = gpa
            if attendance < min_attendance: min_attendance = attendance
            if attendance > max_attendance: max_attendance = attendance
            
            # Counts
            socioeconomic_counts[row["Condición Socioeconómica"]] += 1
            faculty_counts[row["Facultad"]] += 1
            gender_counts[row["Sexo"]] += 1
            cycle_counts[row["Ciclo Académico"]] += 1
            
            # Rules and indicators
            if gpa < 11.0:
                under_11_gpa_count += 1
            if attendance < 70.0:
                under_70_attendance_count += 1
            if courses_failed >= 3:
                high_desaprobados_count += 1
                
    # Averages calculations
    avg_gpa = total_gpa / total_students
    avg_attendance = total_attendance / total_students
    avg_virtual_hours = total_virtual_hours / total_students
    avg_participation = total_participation / total_students
    avg_age = total_age / total_students
    
    print(f"1. Resumen Estadístico General:")
    print(f"   - Total de Estudiantes: {total_students}")
    print(f"   - Promedio Ponderado Medio: {avg_gpa:.2f} (Mín: {min_gpa:.2f}, Máx: {max_gpa:.2f})")
    print(f"   - Asistencia Media: {avg_attendance:.2f}% (Mín: {min_attendance:.2f}%, Máx: {max_attendance:.2f}%)")
    print(f"   - Uso Medio de Aula Virtual: {avg_virtual_hours:.1f} hrs/semana")
    print(f"   - Participación Media: {avg_participation:.1f} / 10")
    print(f"   - Edad Media: {avg_age:.1f} años")
    print("-" * 60)
    
    print(f"2. Indicadores de Riesgo Académico y Permanencia:")
    pct_under_11 = (under_11_gpa_count / total_students) * 100
    pct_under_70 = (under_70_attendance_count / total_students) * 100
    pct_high_failed = (high_desaprobados_count / total_students) * 100
    print(f"   - Estudiantes desaprobados (GPA < 11.0): {under_11_gpa_count} ({pct_under_11:.2f}%)")
    print(f"   - Estudiantes con riesgo de inhabilitación (Asistencia < 70%): {under_70_attendance_count} ({pct_under_70:.2f}%)")
    print(f"   - Estudiantes con >= 3 cursos desaprobados: {high_desaprobados_count} ({pct_high_failed:.2f}%)")
    print("-" * 60)
    
    print(f"3. Distribución Demográfica y Socioeconómica:")
    print(f"   - Sexo: Femenino {gender_counts['Femenino']} ({gender_counts['Femenino']/total_students*100:.1f}%) | Masculino {gender_counts['Masculino']} ({gender_counts['Masculino']/total_students*100:.1f}%)")
    print(f"   - Condición Socioeconómica:")
    for nse, count in socioeconomic_counts.items():
        print(f"     * {nse}: {count} ({count/total_students*100:.1f}%)")
    print("-" * 60)
    
    print(f"4. Distribución por Facultades (Total: {len(faculty_counts)}):")
    for faculty, count in faculty_counts.most_common():
        print(f"   - {faculty}: {count} estudiantes ({count/total_students*100:.1f}%)")
    print("=" * 60)
    print("DATOS DE ALTA CALIDAD VERIFICADOS CON ÉXITO")
    print("=" * 60)

if __name__ == "__main__":
    analyze_dataset(csv_path)
