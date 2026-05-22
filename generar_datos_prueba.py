"""
Script de generación de datos de prueba para el evento Interclubes Sabaneta.

Genera inscripciones masivas con datos realistas colombianos:
- 10 deportes con disciplinas específicas
- ~200 deportistas
- ~100 acompañantes
- 1 entrenador por deporte (10)
- 10 dirigentes de club
- 35 staff del evento
- 5 actividades programadas

Total aproximado: ~360 registros
"""

import random
import os
from db import get_db, init_db

# ============================================================
# CONFIGURACIÓN DE DATOS REALISTAS
# ============================================================

# Clubes deportivos de Sabaneta y municipios cercanos
CLUBES = [
    "Club Deportivo Sabaneta",
    "Academia Deportiva Itagüí",
    "Club Atlético Envigado",
    "Deportivo La Estrella",
    "Club Sport Caldas",
    "Leones del Sur FC",
    "Club Águilas Doradas",
    "Halcones Deportivos",
    "Club Panteras del Valle",
    "Titanes Sport Club",
    "Club Deportivo Medellín Sur",
    "Academia Champions",
]

# 10 deportes con sus disciplinas específicas
DEPORTES = {
    "Fútbol": {
        "disciplinas": ["Fútbol 11", "Fútbol 7", "Futsal"],
        "peso_rango": (50, 90),
        "estatura_rango": (1.55, 1.90),
        "deportistas_por_club": [3, 5],  # rango aleatorio
    },
    "Baloncesto": {
        "disciplinas": ["Baloncesto 5x5", "Baloncesto 3x3"],
        "peso_rango": (55, 100),
        "estatura_rango": (1.60, 2.00),
        "deportistas_por_club": [2, 4],
    },
    "Voleibol": {
        "disciplinas": ["Voleibol de Sala", "Voleibol Playa"],
        "peso_rango": (50, 85),
        "estatura_rango": (1.58, 1.95),
        "deportistas_por_club": [2, 4],
    },
    "Natación": {
        "disciplinas": ["50m Libre", "100m Libre", "200m Combinado", "50m Espalda", "100m Mariposa"],
        "peso_rango": (45, 85),
        "estatura_rango": (1.50, 1.90),
        "deportistas_por_club": [2, 4],
    },
    "Atletismo": {
        "disciplinas": ["100m Planos", "200m Planos", "400m Planos", "Salto Largo", "Lanzamiento de Bala", "Relevos 4x100"],
        "peso_rango": (45, 90),
        "estatura_rango": (1.50, 1.95),
        "deportistas_por_club": [2, 5],
    },
    "Judo": {
        "disciplinas": ["-60kg", "-66kg", "-73kg", "-81kg", "-90kg", "+90kg"],
        "peso_rango": (55, 100),
        "estatura_rango": (1.55, 1.90),
        "deportistas_por_club": [2, 3],
    },
    "Taekwondo": {
        "disciplinas": ["-54kg", "-58kg", "-63kg", "-68kg", "-74kg", "+80kg", "Poomsae"],
        "peso_rango": (48, 85),
        "estatura_rango": (1.50, 1.85),
        "deportistas_por_club": [2, 3],
    },
    "Tenis de Mesa": {
        "disciplinas": ["Individual", "Dobles", "Mixtos"],
        "peso_rango": (45, 80),
        "estatura_rango": (1.50, 1.85),
        "deportistas_por_club": [1, 3],
    },
    "Ajedrez": {
        "disciplinas": ["Clásico", "Blitz", "Rápido"],
        "peso_rango": (45, 95),
        "estatura_rango": (1.50, 1.90),
        "deportistas_por_club": [1, 3],
    },
    "Ciclismo": {
        "disciplinas": ["Ruta", "Contrarreloj", "Pista Velocidad", "Pista Persecución"],
        "peso_rango": (50, 80),
        "estatura_rango": (1.55, 1.88),
        "deportistas_por_club": [1, 3],
    },
}

# Nombres y apellidos colombianos realistas
NOMBRES_MASCULINOS = [
    "Andrés", "Carlos", "David", "Diego", "Daniel", "Esteban", "Felipe",
    "Gabriel", "Hernán", "Iván", "Jhon", "Juan", "José", "Kevin", "Luis",
    "Manuel", "Mateo", "Nicolás", "Óscar", "Pablo", "Rafael", "Samuel",
    "Santiago", "Sebastián", "Tomás", "Valentín", "Alejandro", "Brayan",
    "Camilo", "Cristian", "Edwin", "Fabián", "Gustavo", "Hugo", "Jaime",
    "Leonardo", "Mauricio", "Néstor", "Orlando", "Ricardo", "Sergio",
    "Víctor", "William", "Yeison", "Miguel", "Fernando", "Álvaro",
    "Julián", "Adrián", "Freddy", "Javier",
]

NOMBRES_FEMENINOS = [
    "Ana", "Beatriz", "Camila", "Daniela", "Elena", "Fernanda", "Gloria",
    "Helena", "Isabela", "Juliana", "Karen", "Laura", "María", "Natalia",
    "Olga", "Patricia", "Rosa", "Sara", "Tatiana", "Valentina", "Ximena",
    "Yuliana", "Alejandra", "Carolina", "Diana", "Estefanía", "Gabriela",
    "Jennifer", "Lorena", "Marcela", "Paola", "Sofía", "Vanessa",
    "Andrea", "Catalina", "Luisa", "Mariana", "Paula", "Viviana",
    "Angélica", "Claudia", "Jessica", "Lina", "Melissa", "Mónica",
    "Sandra", "Stephany", "Yesenia", "Adriana", "Manuela",
]

APELLIDOS = [
    "García", "Rodríguez", "Martínez", "López", "González", "Hernández",
    "Pérez", "Sánchez", "Ramírez", "Torres", "Flores", "Rivera",
    "Gómez", "Díaz", "Reyes", "Morales", "Jiménez", "Ortiz",
    "Gutiérrez", "Vargas", "Castro", "Rojas", "Muñoz", "Romero",
    "Álvarez", "Ruiz", "Mendoza", "Aguilar", "Medina", "Herrera",
    "Cruz", "Duarte", "Ospina", "Arias", "Cárdenas", "Zapata",
    "Hoyos", "Bedoya", "Castaño", "Montoya", "Londoño", "Vélez",
    "Ochoa", "Mejía", "Correa", "Jaramillo", "Posada", "Arango",
    "Salazar", "Henao", "Restrepo", "Gallego", "Mesa", "Echavarría",
    "Zuluaga", "Valencia", "Giraldo", "Bermúdez", "Cardona", "Taborda",
]

# Nombres para staff (personas organizadoras del evento)
CARGOS_STAFF = [
    "Logística", "Seguridad", "Comunicaciones", "Médico", "Juez",
    "Protocolo", "Voluntario", "Fotografía", "Sonido", "Transporte",
    "Hidratación", "Premiación", "Registro", "Aseo", "Coordinación",
]


def nombre_aleatorio():
    """Genera un nombre completo aleatorio colombiano."""
    if random.random() < 0.5:
        nombre = random.choice(NOMBRES_MASCULINOS)
    else:
        nombre = random.choice(NOMBRES_FEMENINOS)

    # 30% de probabilidad de nombre compuesto
    if random.random() < 0.3:
        if nombre in NOMBRES_MASCULINOS:
            nombre += " " + random.choice(NOMBRES_MASCULINOS)
        else:
            nombre += " " + random.choice(NOMBRES_FEMENINOS)

    apellido1 = random.choice(APELLIDOS)
    apellido2 = random.choice(APELLIDOS)
    # Evitar que ambos apellidos sean iguales
    while apellido2 == apellido1:
        apellido2 = random.choice(APELLIDOS)

    return f"{nombre} {apellido1} {apellido2}"


def generar_deportistas():
    """Genera ~200 deportistas distribuidos en 10 deportes y varios clubes."""
    registros = []
    nombres_usados = set()

    for deporte, config in DEPORTES.items():
        # Cada deporte se practica en ~4-6 clubes
        clubes_deporte = random.sample(CLUBES, k=random.randint(4, min(6, len(CLUBES))))

        for club in clubes_deporte:
            # Cantidad de deportistas del club en este deporte
            cantidad = random.randint(*config["deportistas_por_club"])

            for _ in range(cantidad):
                nombre = nombre_aleatorio()
                while nombre in nombres_usados:
                    nombre = nombre_aleatorio()
                nombres_usados.add(nombre)

                disciplina = random.choice(config["disciplinas"])
                edad = random.randint(10, 45)
                peso = round(random.uniform(*config["peso_rango"]), 1)
                estatura = round(random.uniform(*config["estatura_rango"]), 2)

                registros.append({
                    "club": club,
                    "deporte_club": deporte,
                    "nombre_completo": nombre,
                    "rol": "Deportista",
                    "edad": edad,
                    "disciplina_especifica": disciplina,
                    "peso_kg": str(peso),
                    "estatura_m": str(estatura),
                    "consentimiento": "Sí",
                    "impreso": "No",
                })

    # Asegurar que tengamos al menos 200
    while len(registros) < 200:
        deporte = random.choice(list(DEPORTES.keys()))
        config = DEPORTES[deporte]
        club = random.choice(CLUBES)
        nombre = nombre_aleatorio()
        while nombre in nombres_usados:
            nombre = nombre_aleatorio()
        nombres_usados.add(nombre)

        registros.append({
            "club": club,
            "deporte_club": deporte,
            "nombre_completo": nombre,
            "rol": "Deportista",
            "edad": random.randint(10, 45),
            "disciplina_especifica": random.choice(config["disciplinas"]),
            "peso_kg": str(round(random.uniform(*config["peso_rango"]), 1)),
            "estatura_m": str(round(random.uniform(*config["estatura_rango"]), 2)),
            "consentimiento": "Sí",
            "impreso": "No",
        })

    return registros, nombres_usados


def generar_acompanantes(nombres_usados):
    """Genera ~100 acompañantes (padres/madres de deportistas menores, familiares)."""
    registros = []

    # Distribuir acompañantes entre los deportes
    deportes_lista = list(DEPORTES.keys())

    for _ in range(100):
        nombre = nombre_aleatorio()
        while nombre in nombres_usados:
            nombre = nombre_aleatorio()
        nombres_usados.add(nombre)

        deporte = random.choice(deportes_lista)
        club = random.choice(CLUBES)
        config = DEPORTES[deporte]

        registros.append({
            "club": club,
            "deporte_club": deporte,
            "nombre_completo": nombre,
            "rol": "Acompañante",
            "edad": random.randint(25, 65),
            "disciplina_especifica": random.choice(config["disciplinas"]),
            "peso_kg": str(round(random.uniform(50, 100), 1)),
            "estatura_m": str(round(random.uniform(1.50, 1.90), 2)),
            "consentimiento": "Sí",
            "impreso": "No",
        })

    return registros


def generar_entrenadores(nombres_usados):
    """Genera 1 entrenador por deporte (10 en total), asignados a diferentes clubes."""
    registros = []
    clubes_usados = random.sample(CLUBES, k=min(len(DEPORTES), len(CLUBES)))

    for i, (deporte, config) in enumerate(DEPORTES.items()):
        nombre = nombre_aleatorio()
        while nombre in nombres_usados:
            nombre = nombre_aleatorio()
        nombres_usados.add(nombre)

        club = clubes_usados[i % len(clubes_usados)]

        registros.append({
            "club": club,
            "deporte_club": deporte,
            "nombre_completo": nombre,
            "rol": "Entrenador",
            "edad": random.randint(30, 60),
            "disciplina_especifica": random.choice(config["disciplinas"]),
            "peso_kg": str(round(random.uniform(60, 95), 1)),
            "estatura_m": str(round(random.uniform(1.60, 1.90), 2)),
            "consentimiento": "Sí",
            "impreso": "No",
        })

    return registros


def generar_dirigentes(nombres_usados):
    """Genera 10 dirigentes de club (1 por club principal)."""
    registros = []
    clubes_principales = CLUBES[:10]

    for club in clubes_principales:
        nombre = nombre_aleatorio()
        while nombre in nombres_usados:
            nombre = nombre_aleatorio()
        nombres_usados.add(nombre)

        deporte = random.choice(list(DEPORTES.keys()))

        registros.append({
            "club": club,
            "deporte_club": deporte,
            "nombre_completo": nombre,
            "rol": "Dirigente de Club",
            "edad": random.randint(35, 65),
            "disciplina_especifica": "Dirección General",
            "peso_kg": str(round(random.uniform(60, 100), 1)),
            "estatura_m": str(round(random.uniform(1.55, 1.90), 2)),
            "consentimiento": "Sí",
            "impreso": "No",
        })

    return registros


def generar_staff(nombres_usados):
    """Genera 35 miembros de staff organizador del evento."""
    registros = []

    for i in range(35):
        nombre = nombre_aleatorio()
        while nombre in nombres_usados:
            nombre = nombre_aleatorio()
        nombres_usados.add(nombre)

        cargo = CARGOS_STAFF[i % len(CARGOS_STAFF)]

        registros.append({
            "club": "Organización Evento",
            "deporte_club": "Staff General",
            "nombre_completo": nombre,
            "rol": "Staff",
            "edad": random.randint(18, 55),
            "disciplina_especifica": cargo,
            "peso_kg": "",
            "estatura_m": "",
            "consentimiento": "Sí",
            "impreso": "No",
        })

    return registros


def generar_actividades():
    """Genera 5 actividades de ejemplo para el evento."""
    return [
        {
            "nombre": "Ceremonia de Inauguración",
            "fecha": "2026-06-15",
            "hora": "09:00",
            "lugar": "Coliseo Municipal de Sabaneta",
            "responsable": "Comité Organizador",
        },
        {
            "nombre": "Competencias Día 1 - Deportes Individuales",
            "fecha": "2026-06-15",
            "hora": "10:30",
            "lugar": "Polideportivo Central",
            "responsable": "Director Técnico General",
        },
        {
            "nombre": "Competencias Día 2 - Deportes de Equipo",
            "fecha": "2026-06-16",
            "hora": "08:00",
            "lugar": "Canchas Deportivas El Trapiche",
            "responsable": "Coordinador Deportivo",
        },
        {
            "nombre": "Finales y Semifinales",
            "fecha": "2026-06-16",
            "hora": "14:00",
            "lugar": "Coliseo Municipal de Sabaneta",
            "responsable": "Jueces Principales",
        },
        {
            "nombre": "Ceremonia de Clausura y Premiación",
            "fecha": "2026-06-16",
            "hora": "17:00",
            "lugar": "Coliseo Municipal de Sabaneta",
            "responsable": "Alcaldía de Sabaneta",
        },
    ]


def insertar_registros(conn, registros):
    """Inserta una lista de registros de inscripción en la BD."""
    for r in registros:
        conn.execute("""
            INSERT INTO inscripciones 
            (club, deporte_club, nombre_completo, rol, edad, 
             disciplina_especifica, peso_kg, estatura_m, consentimiento, impreso)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            r["club"], r["deporte_club"], r["nombre_completo"],
            r["rol"], r["edad"], r["disciplina_especifica"],
            r["peso_kg"], r["estatura_m"], r["consentimiento"], r["impreso"],
        ))


def insertar_actividades(conn, actividades):
    """Inserta actividades de ejemplo en la BD."""
    for a in actividades:
        conn.execute("""
            INSERT INTO actividades (nombre, fecha, hora, lugar, responsable)
            VALUES (?, ?, ?, ?, ?)
        """, (a["nombre"], a["fecha"], a["hora"], a["lugar"], a["responsable"]))


def main():
    print("=" * 60)
    print("[*] GENERADOR DE DATOS DE PRUEBA")
    print("    Interclubes Sabaneta")
    print("=" * 60)

    # Inicializar la BD
    init_db()
    conn = get_db()

    # Verificar si ya hay datos
    existing = conn.execute("SELECT COUNT(*) FROM inscripciones").fetchone()[0]
    if existing > 0:
        print(f"\n[!] La base de datos ya tiene {existing} inscripciones.")
        resp = input("¿Desea LIMPIAR todo y generar datos nuevos? (s/n): ").strip().lower()
        if resp == 's':
            conn.execute("DELETE FROM inscripciones")
            conn.execute("DELETE FROM actividades")
            conn.execute("DELETE FROM asistencia")
            conn.commit()
            print("  [OK] Tablas limpiadas.")
        else:
            print("  Operacion cancelada.")
            conn.close()
            return

    try:
        # ---- Generar datos ----
        print("\n[+] Generando deportistas...")
        deportistas, nombres_usados = generar_deportistas()
        print(f"  [OK] {len(deportistas)} deportistas generados")

        print("[+] Generando acompanantes...")
        acompanantes = generar_acompanantes(nombres_usados)
        print(f"  [OK] {len(acompanantes)} acompanantes generados")

        print("[+] Generando entrenadores (1 por deporte)...")
        entrenadores = generar_entrenadores(nombres_usados)
        print(f"  [OK] {len(entrenadores)} entrenadores generados")

        print("[+] Generando dirigentes de club...")
        dirigentes = generar_dirigentes(nombres_usados)
        print(f"  [OK] {len(dirigentes)} dirigentes generados")

        print("[+] Generando staff del evento...")
        staff = generar_staff(nombres_usados)
        print(f"  [OK] {len(staff)} miembros de staff generados")

        print("[+] Generando actividades...")
        actividades = generar_actividades()
        print(f"  [OK] {len(actividades)} actividades generadas")

        # ---- Insertar en la BD ----
        print("\n[>] Insertando en la base de datos...")

        todos_registros = deportistas + acompanantes + entrenadores + dirigentes + staff
        random.shuffle(todos_registros)  # Mezclar para simular registro real

        insertar_registros(conn, todos_registros)
        insertar_actividades(conn, actividades)

        conn.commit()

        # ---- Resumen ----
        total = len(todos_registros)
        print("\n" + "=" * 60)
        print("[OK] DATOS DE PRUEBA GENERADOS EXITOSAMENTE")
        print("=" * 60)
        print(f"\nRESUMEN:")
        print(f"   {'Deportistas:':<25} {len(deportistas):>5}")
        print(f"   {'Acompañantes:':<25} {len(acompanantes):>5}")
        print(f"   {'Entrenadores:':<25} {len(entrenadores):>5}")
        print(f"   {'Dirigentes de Club:':<25} {len(dirigentes):>5}")
        print(f"   {'Staff:':<25} {len(staff):>5}")
        print(f"   {'-' * 30}")
        print(f"   {'TOTAL INSCRITOS:':<25} {total:>5}")
        print(f"\n   {'Actividades programadas:':<25} {len(actividades):>5}")

        # Desglose por deporte
        print(f"\nDESGLOSE POR DEPORTE:")
        deporte_count = {}
        for r in todos_registros:
            dep = r["deporte_club"]
            deporte_count[dep] = deporte_count.get(dep, 0) + 1
        for dep, count in sorted(deporte_count.items(), key=lambda x: -x[1]):
            print(f"   {dep:<25} {count:>4} inscritos")

        # Desglose por club
        print(f"\nDESGLOSE POR CLUB:")
        club_count = {}
        for r in todos_registros:
            c = r["club"]
            club_count[c] = club_count.get(c, 0) + 1
        for c, count in sorted(club_count.items(), key=lambda x: -x[1]):
            print(f"   {c:<35} {count:>4}")

        print("\n" + "=" * 60)
        print("Inicie la app con: python app.py")
        print("Luego visite: http://localhost:5000/estadisticas")
        print("=" * 60)

    except Exception as e:
        conn.rollback()
        print(f"\n[ERROR] {e}")
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
