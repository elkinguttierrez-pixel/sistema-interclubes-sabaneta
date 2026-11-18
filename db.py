import sqlite3
import os
from werkzeug.security import generate_password_hash

DB_DIR = "data"
DB_FILE = os.path.join(DB_DIR, "evento.db")


import sqlite3
import os
from werkzeug.security import generate_password_hash
from flask import g, has_app_context

DB_DIR = "data"
DB_FILE = os.path.join(DB_DIR, "evento.db")


def get_db():
    """Obtiene una conexión a la base de datos SQLite optimizada con WAL mode.
    
    Dentro de una petición Flask, reutiliza la conexión en el contexto de 'g'
    y se cierra automáticamente al finalizar el request con close_db().
    Fuera de Flask (scripts de migración, backups, etc.), retorna una conexión independiente.
    """
    if has_app_context():
        if 'db' not in g:
            if not os.path.exists(DB_DIR):
                os.makedirs(DB_DIR, exist_ok=True)
            conn = sqlite3.connect(DB_FILE, timeout=10.0)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA foreign_keys=ON")
            conn.execute("PRAGMA synchronous=NORMAL")
            conn.execute("PRAGMA cache_size=-4000")
            g.db = conn
        return g.db

    if not os.path.exists(DB_DIR):
        os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_FILE, timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA cache_size=-4000")
    return conn


def close_db(e=None):
    """Cierra la conexión de base de datos del request actual si existe."""
    if has_app_context():
        db = g.pop('db', None)
        if db is not None:
            db.close()


def init_db():
    """Crea las tablas e índices si no existen."""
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

    # Índices optimizados para búsquedas, filtros y conteos frecuentes
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_inscripciones_club ON inscripciones(club)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_inscripciones_deporte ON inscripciones(deporte_club)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_inscripciones_rol ON inscripciones(rol)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_inscripciones_impreso ON inscripciones(impreso)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_inscripciones_reporte ON inscripciones(club, deporte_club, nombre_completo)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_asistencia_actividad ON asistencia(actividad)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_asistencia_check ON asistencia(actividad, nombre, fecha_hora)")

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
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_usuarios_rol ON usuarios(rol)")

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

    # Verificar si la columna registrado_por existe (para bases de datos existentes)
    columnas = [col['name'] for col in cursor.execute("PRAGMA table_info(inscripciones)").fetchall()]
    if 'registrado_por' not in columnas:
        cursor.execute("ALTER TABLE inscripciones ADD COLUMN registrado_por TEXT DEFAULT 'admin'")

    conn.commit()
    if not has_app_context():
        conn.close()


if __name__ == "__main__":
    init_db()
    print("Base de datos inicializada correctamente con índices optimizados.")
