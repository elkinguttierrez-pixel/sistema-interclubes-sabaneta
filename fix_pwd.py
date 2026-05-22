import sqlite3
import os
from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, 'data', 'evento.db')

conn = sqlite3.connect(DB_FILE)
pwd = generate_password_hash("heikiganijudo2026")
conn.execute("UPDATE usuarios SET password = ? WHERE username = 'heikigani'", (pwd,))
conn.commit()
print("Contraseña de heikigani actualizada a 'heikiganijudo2026'")

conn.close()
