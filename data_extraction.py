import csv
import random
import os

# Configurar semilla para reproducibilidad
random.seed(42)

# Estructura oficial de Facultades y Escuelas Profesionales de la UNJFSC (Huacho)
FACULTADES_ESCUELAS = {
    "Bromatología y Nutrición": [
        "Bromatología y Nutrición"
    ],
    "Ciencias": [
        "Estadística e Informática",
        "Física",
        "Biología con mención en Biotecnología",
        "Matemática Aplicada"
    ],
    "Ciencias Económicas, Contables y Financieras": [
        "Ciencias Contables y Financieras",
        "Economía y Finanzas"
    ],
    "Ciencias Empresariales": [
        "Administración",
        "Gestión en Turismo y Hotelería",
        "Negocios Internacionales"
    ],
    "Ciencias Sociales": [
        "Ciencias de la Comunicación",
        "Sociología",
        "Trabajo Social"
    ],
    "Derecho y Ciencias Políticas": [
        "Derecho"
    ],
    "Educación": [
        "Educación Inicial",
        "Educación Primaria",
        "Educación Secundaria - Lengua y Comunicación",
        "Educación Secundaria - Matemática y Física",
        "Educación Secundaria - Biología y Química",
        "Educación Secundaria - Ciencias Sociales",
        "Educación Física",
        "Educación Tecnológica"
    ],
    "Ingeniería Agraria, Industrias Alimentarias y Ambiental": [
        "Ingeniería Agronómica",
        "Ingeniería Ambiental",
        "Ingeniería en Industrias Alimentarias"
    ],
    "Ingeniería Industrial, Sistemas e Informática": [
        "Ingeniería Industrial",
        "Ingeniería de Sistemas",
        "Ingeniería Informática",
        "Ingeniería Electrónica"
    ],
    "Ingeniería Pesquera": [
        "Ingeniería Pesquera",
        "Ingeniería Acuícola"
    ],
    "Ingeniería Química y Metalúrgica": [
        "Ingeniería Química",
        "Ingeniería Metalúrgica"
    ],
    "Medicina Humana": [
        "Medicina Humana",
        "Enfermería"
    ],
    "Ciencias Agropecuarias": [
        "Ingeniería Zootecnia"
    ]
}

# Aplanar la lista de escuelas vinculadas a sus respectivas facultades
ALL_SCHOOLS_FACULTIES = []
for fac, schools in FACULTADES_ESCUELAS.items():
    for sch in schools:
        ALL_SCHOOLS_FACULTIES.append((sch, fac))

# Población de estudiantes a generar (Muestra masiva y completa)
NUM_RECORDS = 12500

out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dataset_estudiantes_unjfsc.csv")

fields = [
    "ID Estudiante",
    "Facultad",
    "Escuela Profesional",
    "Ciclo Académico",
    "Promedio Ponderado",
    "Asistencia",
    "Cursos Desaprobados",
    "Uso del Aula Virtual",
    "Participación",
    "Edad",
    "Sexo",
    "Condición Socioeconómica"
]

records = []

# Distribución probabilística de perfiles basada en estudios de deserción académica (INEI/SUNEDU/UNJFSC):
# - Perfil A: Alto rendimiento / Muy comprometido (25%) -> Alta asistencia, aula virtual alta, promedio alto.
# - Perfil B: Riesgo académico / Potencial deserción (20%) -> Baja asistencia (<70% inhabilitado), promedio bajo, nse bajo.
# - Perfil C: Rendimiento regular / Baja participación (35%) -> Asistencia media, aula virtual media, promedio regular.
# - Perfil D: Alta actividad virtual / Trabajador persistante (20%) -> Uso de aula muy alto, asistencia media-alta, nse bajo-medio.

for i in range(1, NUM_RECORDS + 1):
    student_id = f"EST-{i:06d}"
    
    # Selección aleatoria de Escuela Profesional y Facultad
    school, faculty = random.choice(ALL_SCHOOLS_FACULTIES)
    
    # Asignación probabilística de perfil
    profile_rand = random.random()
    if profile_rand < 0.25:
        # Perfil A: Alto rendimiento / Muy comprometido
        nse = random.choices(["Alto", "Medio", "Bajo"], weights=[0.25, 0.60, 0.15])[0]
        edad = int(random.gauss(19.5, 1.8))
        edad = max(16, min(28, edad))
        sexo = random.choice(["Femenino", "Masculino"])
        
        # Académicas y Virtuales
        asistencia = round(random.uniform(90.0, 100.0), 2)
        uso_aula = round(random.uniform(12.0, 25.0), 1)
        participacion = random.randint(8, 10)
        cursos_desap = random.choices([0, 1], weights=[0.92, 0.08])[0]
        
        # Notas en escala vigesimal (0 a 20)
        promedio = round(random.uniform(14.0, 18.5), 2)
        # Medicina y Derecho suelen tener promedios ponderados competitivos altos
        if school in ["Medicina Humana", "Derecho"]:
            promedio = min(20.0, round(promedio + random.uniform(0.5, 1.2), 2))
            
    elif profile_rand < 0.45:
        # Perfil B: Riesgo académico / Potencial deserción (Con fuerte vínculo socioeconómico)
        nse = random.choices(["Alto", "Medio", "Bajo"], weights=[0.02, 0.23, 0.75])[0]
        # Suelen ser estudiantes que trabajan o tienen mayores desfases de edad
        edad = int(random.gauss(23.5, 2.5))
        edad = max(18, min(31, edad))
        sexo = random.choice(["Femenino", "Masculino"])
        
        # Problemas de asistencia debido a trabajo y baja interacción virtual
        asistencia = round(random.uniform(45.0, 72.0), 2)
        uso_aula = round(random.uniform(1.0, 6.5), 1)
        participacion = random.randint(1, 4)
        
        # Reglamento Académico: Asistencia < 70% inhabilita y causa desaprobación automática
        if asistencia < 70.0:
            cursos_desap = random.choices([3, 4, 5, 6], weights=[0.20, 0.40, 0.30, 0.10])[0]
        else:
            cursos_desap = random.choices([2, 3, 4], weights=[0.45, 0.40, 0.15])[0]
            
        promedio = round(random.uniform(05.5, 10.9), 2)
        
    elif profile_rand < 0.80:
        # Perfil C: Rendimiento regular / Baja participación
        nse = random.choices(["Alto", "Medio", "Bajo"], weights=[0.10, 0.55, 0.35])[0]
        edad = int(random.gauss(21.0, 2.0))
        edad = max(17, min(29, edad))
        sexo = random.choice(["Femenino", "Masculino"])
        
        asistencia = round(random.uniform(75.0, 89.0), 2)
        uso_aula = round(random.uniform(4.0, 11.5), 1)
        participacion = random.randint(3, 7)
        
        cursos_desap = random.choices([0, 1, 2], weights=[0.55, 0.35, 0.10])[0]
        promedio = round(random.uniform(11.0, 13.8), 2)
        
    else:
        # Perfil D: Alta actividad virtual / Trabajador persistente
        nse = random.choices(["Alto", "Medio", "Bajo"], weights=[0.10, 0.50, 0.40])[0]
        edad = int(random.gauss(22.0, 2.2))
        edad = max(18, min(30, edad))
        sexo = random.choice(["Femenino", "Masculino"])
        
        # Compensan su falta de presencia con fuerte actividad virtual
        asistencia = round(random.uniform(80.0, 92.5), 2)
        uso_aula = round(random.uniform(15.0, 28.0), 1)
        participacion = random.randint(6, 8)
        
        cursos_desap = random.choices([0, 1], weights=[0.75, 0.25])[0]
        promedio = round(random.uniform(12.2, 14.8), 2)

    # Ciclos Académicos distribuidos con correlación de edad
    if edad < 18:
        ciclo = random.choice(["I", "II"])
    elif edad < 20:
        ciclo = random.choice(["I", "II", "III", "IV"])
    elif edad < 22:
        ciclo = random.choice(["III", "IV", "V", "VI"])
    elif edad < 24:
        ciclo = random.choice(["V", "VI", "VII", "VIII"])
    else:
        ciclo = random.choice(["VII", "VIII", "IX", "X"])

    records.append({
        "ID Estudiante": student_id,
        "Facultad": faculty,
        "Escuela Profesional": school,
        "Ciclo Académico": ciclo,
        "Promedio Ponderado": promedio,
        "Asistencia": asistencia,
        "Cursos Desaprobados": cursos_desap,
        "Uso del Aula Virtual": uso_aula,
        "Participación": participacion,
        "Edad": edad,
        "Sexo": sexo,
        "Condición Socioeconómica": nse
    })

# Guardar la base de datos resultante
os.makedirs(os.path.dirname(out_path), exist_ok=True)
with open(out_path, mode='w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(records)

print(f"Dataset generado exitosamente en {out_path} con {len(records)} registros de estudiantes.")
