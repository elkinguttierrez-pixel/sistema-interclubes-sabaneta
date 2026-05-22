"""
Script de migración: CSV → SQLite
Migra los datos existentes de los 3 archivos CSV a la base de datos SQLite.
Los archivos CSV originales se conservan como backup.
"""
import csv
import os
from db import get_db, init_db

DATA_DIR = "data"
CSV_INSCRIPCIONES = os.path.join(DATA_DIR, "inscripciones.csv")
CSV_ACTIVIDADES = os.path.join(DATA_DIR, "actividades.csv")
CSV_ASISTENCIA = os.path.join(DATA_DIR, "asistencia.csv")


def migrar_inscripciones(conn):
    """Migra inscripciones.csv a la tabla inscripciones."""
    if not os.path.exists(CSV_INSCRIPCIONES):
        print("  ⚠ inscripciones.csv no encontrado, saltando...")
        return 0

    count = 0
    with open(CSV_INSCRIPCIONES, mode='r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            nombre = row.get('Nombre Completo', '').strip()
            if not nombre:
                continue  # Saltar filas vacías

            conn.execute("""
                INSERT INTO inscripciones 
                (club, deporte_club, nombre_completo, rol, edad, 
                 disciplina_especifica, peso_kg, estatura_m, consentimiento, impreso)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                row.get('Club', '').strip(),
                row.get('Deporte del Club', '').strip(),
                nombre,
                row.get('Rol', '').strip(),
                row.get('Edad', ''),
                row.get('Disciplina Específica', '').strip(),
                row.get('Peso (kg)', ''),
                row.get('Estatura (m)', ''),
                row.get('Consentimiento', 'Sí'),
                row.get('Impreso', 'No')
            ))
            count += 1

    return count


def migrar_actividades(conn):
    """Migra actividades.csv a la tabla actividades."""
    if not os.path.exists(CSV_ACTIVIDADES):
        print("  ⚠ actividades.csv no encontrado, saltando...")
        return 0

    count = 0
    with open(CSV_ACTIVIDADES, mode='r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            nombre = row.get('Nombre de la Actividad', '').strip()
            if not nombre:
                continue

            conn.execute("""
                INSERT INTO actividades (nombre, fecha, hora, lugar, responsable)
                VALUES (?, ?, ?, ?, ?)
            """, (
                nombre,
                row.get('Fecha', '').strip(),
                row.get('Hora', '').strip(),
                row.get('Lugar', '').strip(),
                row.get('Responsable', '').strip()
            ))
            count += 1

    return count


def migrar_asistencia(conn):
    """Migra asistencia.csv a la tabla asistencia."""
    if not os.path.exists(CSV_ASISTENCIA):
        print("  ⚠ asistencia.csv no encontrado, saltando...")
        return 0

    count = 0
    with open(CSV_ASISTENCIA, mode='r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            nombre = row.get('Nombre', '').strip()
            if not nombre:
                continue

            conn.execute("""
                INSERT INTO asistencia (actividad, fecha_hora, nombre, club, rol, prueba)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                row.get('Actividad', 'General').strip(),
                row.get('Fecha y Hora', '').strip(),
                nombre,
                row.get('Club', '').strip(),
                row.get('Rol', '').strip(),
                row.get('Prueba', '').strip()
            ))
            count += 1

    return count


def main():
    print("=" * 50)
    print("🔄 MIGRACIÓN CSV → SQLite")
    print("=" * 50)

    # Inicializar la BD (crea tablas si no existen)
    init_db()
    conn = get_db()

    # Verificar si ya hay datos en la BD
    existing = conn.execute("SELECT COUNT(*) FROM inscripciones").fetchone()[0]
    if existing > 0:
        print(f"\n⚠ La base de datos ya tiene {existing} inscripciones.")
        resp = input("¿Desea limpiar y volver a migrar? (s/n): ").strip().lower()
        if resp == 's':
            conn.execute("DELETE FROM inscripciones")
            conn.execute("DELETE FROM actividades")
            conn.execute("DELETE FROM asistencia")
            conn.commit()
            print("  ✓ Tablas limpiadas.")
        else:
            print("  Migración cancelada.")
            conn.close()
            return

    try:
        # Migrar cada archivo
        print("\n📋 Migrando inscripciones...")
        n1 = migrar_inscripciones(conn)
        print(f"  ✓ {n1} inscripciones migradas.")

        print("\n📅 Migrando actividades...")
        n2 = migrar_actividades(conn)
        print(f"  ✓ {n2} actividades migradas.")

        print("\n✅ Migrando asistencia...")
        n3 = migrar_asistencia(conn)
        print(f"  ✓ {n3} registros de asistencia migrados.")

        conn.commit()

        print("\n" + "=" * 50)
        print(f"✅ MIGRACIÓN COMPLETADA")
        print(f"   Base de datos: data/evento.db")
        print(f"   Total registros: {n1 + n2 + n3}")
        print(f"\n💡 Los archivos CSV originales se conservan como backup.")
        print("=" * 50)

    except Exception as e:
        conn.rollback()
        print(f"\n❌ ERROR durante la migración: {e}")
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
