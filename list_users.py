import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, 'data', 'evento.db')

conn = sqlite3.connect(DB_FILE)
conn.row_factory = sqlite3.Row

print("Clubes y su primer deporte registrado:")
clubs = conn.execute("SELECT club, deporte_club FROM inscripciones GROUP BY club").fetchall()
for c in clubs:
    club = c['club']
    deporte = c['deporte_club']
    base_user = club.replace(" ", "").lower()
    dep_str = deporte.replace(" ", "").lower()
    pwd = f"{base_user}{dep_str}2026"
    print(f"Club: {club} | Usuario: {base_user} | Deporte: {deporte} | Contraseña: {pwd}")

conn.close()
