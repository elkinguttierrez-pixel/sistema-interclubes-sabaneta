import sqlite3
import os
from werkzeug.security import generate_password_hash

DB_DIR = "data"
DB_FILE = os.path.join(DB_DIR, "evento.db")


def get_db():
    """Obtiene una conexión a la base de datos SQLite con WAL mode."""
    if not os.path.exists(DB_DIR):
        os.makedirs(DB_DIR)
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row  # Permite acceder a columnas por nombre
    conn.execute("PRAGMA journal_mode=WAL")  # Mejor concurrencia
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    """Crea las tablas si no existen."""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS inscripciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            club TEXT NOT NULL,
            deporte_club TEXT DEFAULT '',
            nombre_completo TEXT NOT NULL,
            rol TEXT NOT NULL,
            edad INTEGER,
            disciplina_especifica TEXT DEFAULT '',
            peso_kg TEXT DEFAULT '',
            estatura_m TEXT DEFAULT '',
            consentimiento TEXT DEFAULT 'Sí',
            impreso TEXT DEFAULT 'No',
            fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            registrado_por TEXT DEFAULT 'admin'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS actividades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            fecha TEXT NOT NULL,
            hora TEXT NOT NULL,
            lugar TEXT NOT NULL,
            responsable TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS asistencia (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            actividad TEXT DEFAULT 'General',
            fecha_hora TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            nombre TEXT DEFAULT 'Desconocido',
            club TEXT DEFAULT 'Desconocido',
            rol TEXT DEFAULT 'Desconocido',
            prueba TEXT DEFAULT 'Desconocido'
        )
    """)

    # Índices para búsquedas frecuentes
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_inscripciones_club ON inscripciones(club)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_inscripciones_deporte ON inscripciones(deporte_club)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_asistencia_actividad ON asistencia(actividad)")

    # Tabla de usuarios
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            rol TEXT NOT NULL,
            nombre TEXT DEFAULT ''
        )
    """)

    # Crear usuarios por defecto si no existen
    existentes = cursor.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]
    if existentes == 0:
        usuarios_default = [
            ('admin', generate_password_hash('admin2026'), 'admin', 'Administrador'),
            ('clubes', generate_password_hash('clubes2026'), 'club', 'Usuario de Clubes'),
            ('entrada', generate_password_hash('entrada2026'), 'entrada', 'Control de Entrada'),
        ]
        cursor.executemany(
            "INSERT INTO usuarios (username, password, rol, nombre) VALUES (?, ?, ?, ?)",
            usuarios_default
        )

    try:
        cursor.execute("ALTER TABLE inscripciones ADD COLUMN registrado_por TEXT DEFAULT 'admin'")
    except sqlite3.OperationalError:
        pass # La columna ya existe

    conn.commit()
    conn.close()


# Inicializar la BD al importar el módulo
init_db()
