import os
import shutil
from datetime import datetime

# Rutas de directorios
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
BACKUP_DIR = os.path.join(BASE_DIR, 'backups')
DB_FILE = os.path.join(DATA_DIR, 'evento.db')

def crear_backup():
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR)
        
    if not os.path.exists(DB_FILE):
        print("La base de datos no existe aún.")
        return

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = os.path.join(BACKUP_DIR, f"evento_backup_{timestamp}.db")
    
    try:
        shutil.copy2(DB_FILE, backup_file)
        print(f"✅ Backup creado exitosamente: {backup_file}")
    except Exception as e:
        print(f"❌ Error al crear backup: {e}")

if __name__ == "__main__":
    crear_backup()
