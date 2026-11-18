import os
import csv
import io
import json
from functools import wraps
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, send_file, session, jsonify, Response
from werkzeug.security import check_password_hash, generate_password_hash
from db import get_db, init_db, close_db

app = Flask(__name__)
# Clave secreta configurable por entorno con valor por defecto seguro para desarrollo
app.secret_key = os.environ.get("SECRET_KEY", "super_secret_key_sabaneta")

# Cierre automático de conexiones al finalizar cada solicitud HTTP
app.teardown_appcontext(close_db)

# Inicializar la base de datos al arrancar
init_db()


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def generar_credenciales_club(conn, club, deporte_club):
    """Genera de forma optimizada un username único y contraseña estandarizada para un club."""
    base_username = club.replace(" ", "").lower()
    
    # 1 sola consulta para verificar colisiones en lugar de bucles repetitivos
    rows = conn.execute(
        "SELECT username FROM usuarios WHERE username = ? OR username LIKE ?",
        (base_username, f"{base_username}%")
    ).fetchall()
    existing = {r['username'] for r in rows}
    
    if base_username not in existing:
        club_username = base_username
    else:
        counter = 1
        while f"{base_username}{counter}" in existing:
            counter += 1
        club_username = f"{base_username}{counter}"
        
    club_password = f"{club.replace(' ', '')}{deporte_club.replace(' ', '')}{datetime.now().year}".lower()
    return club_username, club_password


# ============================================================
# SISTEMA DE AUTENTICACIÓN
# ============================================================

# Permisos por rol:
#   admin   → acceso total
#   club    → registro de participantes (/, /success)
#   entrada → escáner de entrada y asistencia (/escaner, /api/asistencia)

def login_required(f):
    """Decorador que exige autenticación."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash("Debe iniciar sesión para acceder.", "error")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated


def roles_allowed(*roles):
    """Decorador que restringe acceso a ciertos roles."""
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if 'user_id' not in session:
                flash("Debe iniciar sesión para acceder.", "error")
                return redirect(url_for('login'))
            if session.get('user_rol') not in roles:
                flash("No tiene permisos para acceder a esta sección.", "error")
                return redirect(url_for('sin_permiso'))
            return f(*args, **kwargs)
        return decorated
    return decorator


@app.context_processor
def inject_user():
    """Inyecta datos del usuario en todos los templates."""
    return {
        'current_user': session.get('user_nombre', ''),
        'current_rol': session.get('user_rol', ''),
        'is_logged_in': 'user_id' in session,
    }


@app.route("/login", methods=["GET", "POST"])
def login():
    """Pantalla de inicio de sesión."""
    if 'user_id' in session:
        rol = session.get('user_rol')
        if rol == 'admin':
            return redirect(url_for('estadisticas'))
        elif rol == 'entrada':
            return redirect(url_for('escaner'))
        elif rol == 'club':
            return redirect(url_for('panel_club'))
        return redirect(url_for('index'))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_db()
        user = conn.execute(
            "SELECT * FROM usuarios WHERE username = ?", (username,)
        ).fetchone()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['user_nombre'] = user['nombre']
            session['user_rol'] = user['rol']
            session['user_username'] = user['username']
            flash(f"Bienvenido, {user['nombre']}", "success")
            
            if user['rol'] == 'admin':
                return redirect(url_for('estadisticas'))
            elif user['rol'] == 'entrada':
                return redirect(url_for('escaner'))
            elif user['rol'] == 'club':
                return redirect(url_for('panel_club'))
            return redirect(url_for('index'))
        else:
            flash("Usuario o contraseña incorrectos.", "error")

    return render_template("login.html")


@app.route("/logout")
def logout():
    """Cierra la sesión del usuario."""
    session.clear()
    flash("Sesión cerrada correctamente.", "success")
    return redirect(url_for('login'))

@app.route("/registrar_club", methods=["GET", "POST"])
def registrar_club():
    """Pantalla pública para que un club nuevo se registre a sí mismo."""
    if request.method == "POST":
        club = request.form.get("nombre_club", "").strip()
        deporte_club = request.form.get("deporte_club", "").strip()
        
        if not club or not deporte_club:
            flash("Por favor completa ambos campos.", "error")
            return redirect(url_for('registrar_club'))
            
        conn = get_db()
        user_exists = conn.execute("SELECT 1 FROM usuarios WHERE rol = 'club' AND LOWER(nombre) = ?", (club.lower(),)).fetchone()
        
        if user_exists:
            flash("Ese club ya se encuentra registrado. Por favor, inicia sesión.", "error")
            return redirect(url_for('login'))
            
        club_username, club_password = generar_credenciales_club(conn, club, deporte_club)
        
        conn.execute("""
            INSERT INTO usuarios (username, password, rol, nombre) 
            VALUES (?, ?, 'club', ?)
        """, (club_username, generate_password_hash(club_password), club))
        conn.commit()
        
        # Mensaje con HTML permitido usando el filtro safe en la plantilla
        flash(f"✅ ¡Club registrado con éxito!<br><br>Anota tus credenciales para iniciar sesión:<br>Usuario: <strong>{club_username}</strong><br>Contraseña: <strong>{club_password}</strong>", "success")
        return redirect(url_for('registrar_club'))
        
    return render_template("nuevo_club.html")


@app.route("/sin-permiso")
@login_required
def sin_permiso():
    """Página de acceso denegado."""
    return render_template("sin_permiso.html")

@app.route("/panel_club", methods=["GET", "POST"])
@roles_allowed('club')
def panel_club():
    """Página de inicio exclusiva para clubes."""
    verificado = session.get('club_verificado', False)
    
    if request.method == "POST":
        club_ingresado = request.form.get("club_verificacion", "").strip().lower()
        club_real = session.get('user_nombre', '').strip().lower()
        if club_ingresado == club_real:
            session['club_verificado'] = True
            verificado = True
        else:
            flash(f"Error: Ingresaste '{club_ingresado}', pero estás conectado con la cuenta del club '{club_real}'. Si eres otro club, debes cerrar sesión y entrar con tu propio usuario.", "error")
            
    return render_template("panel_club.html", verificado=verificado)


@app.route("/", methods=["GET", "POST"])
@roles_allowed('admin', 'club')
def index():
    if request.method == "POST":
        # Recibir y procesar los datos del formulario frontend
        if session.get('user_rol') == 'club':
            club = session.get('user_nombre')
        else:
            club = request.form.get("club", "").strip()
        deporte_club = request.form.get("deporte_club", "").strip()
        nombre = request.form.get("nombre", "").strip()
        rol = request.form.get("rol")
        edad = request.form.get("edad")
        deporte_especifico = request.form.get("deporte_especifico", "").strip()
        
        # Datos físicos (Solo si es deportista)
        peso = request.form.get("peso", "")
        estatura = request.form.get("estatura", "")
        
        consentimiento = request.form.get("consentimiento")

        # Validación 1: Consentimiento informado
        if not consentimiento:
            flash("Debe aceptar el consentimiento informado de salud y responsabilidad.", "error")
            return redirect(url_for("index"))
            
        # Validación 2: Campos obligatorios básicos
        if not club or not nombre or not rol or not edad:
            flash("Faltan campos obligatorios por llenar.", "error")
            return redirect(url_for("index"))

        # Insertar en la base de datos
        try:
            conn = get_db()
            registrado_por = session.get('user_username', 'desconocido')
            conn.execute("""
                INSERT INTO inscripciones 
                (club, deporte_club, nombre_completo, rol, edad, 
                 disciplina_especifica, peso_kg, estatura_m, consentimiento, registrado_por)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (club, deporte_club, nombre, rol, edad, 
                  deporte_especifico, peso, estatura, "Sí", registrado_por))
            # Verificar si ya existe un usuario para este club (case-insensitive)
            user_exists = conn.execute("SELECT 1 FROM usuarios WHERE rol = 'club' AND LOWER(nombre) = ?", (club.lower(),)).fetchone()
            if not user_exists:
                club_username, club_password = generar_credenciales_club(conn, club, deporte_club)
                conn.execute("""
                    INSERT INTO usuarios (username, password, rol, nombre) 
                    VALUES (?, ?, 'club', ?)
                """, (club_username, generate_password_hash(club_password), club))
                flash(f"🔑 ¡Nuevo acceso de club generado! Usuario: <strong>{club_username}</strong> | Contraseña: <strong>{club_password}</strong>", "success")
                
            conn.commit()
            
            # Guardar en sesión para autocompletar el próximo registro
            session['last_club'] = club
            session['last_deporte_club'] = deporte_club
            session['last_deporte_especifico'] = deporte_especifico
            
            flash("¡Inscripción realizada con éxito!", "success")
            return redirect(url_for("success"))
        except Exception as e:
            flash(f"Hubo un error al guardar los datos: {str(e)}", "error")
            return redirect(url_for("index"))

    # Obtener valores predeterminados de la sesión para autocompletar
    last_club = session.get('last_club', '')
    last_deporte_club = session.get('last_deporte_club', '')
    last_deporte_especifico = session.get('last_deporte_especifico', '')
    
    # Obtener clubes y deportes ya registrados para la lista desplegable
    conn = get_db()
    clubes_rows = conn.execute("SELECT DISTINCT club FROM inscripciones WHERE club != '' ORDER BY club").fetchall()
    deportes_rows = conn.execute("SELECT DISTINCT deporte_club FROM inscripciones WHERE deporte_club != '' ORDER BY deporte_club").fetchall()
    
    clubes_existentes = [row['club'] for row in clubes_rows]
    deportes_existentes = [row['deporte_club'] for row in deportes_rows]

    return render_template("index.html", 
                           last_club=last_club, 
                           last_deporte_club=last_deporte_club, 
                           last_deporte_especifico=last_deporte_especifico,
                           clubes_existentes=clubes_existentes,
                           deportes_existentes=deportes_existentes)

@app.route("/success")
@roles_allowed('admin', 'club')
def success():
    return render_template("success.html")

@app.route("/estadisticas")
@roles_allowed('admin')
def estadisticas():
    """Página dedicada a las estadísticas del evento agrupadas eficientemente por SQL."""
    conn = get_db()
    total_inscritos = conn.execute("SELECT COUNT(*) FROM inscripciones").fetchone()[0]
    
    # Agrupaciones directamente en SQLite para máxima velocidad y bajo consumo de memoria
    deportes_rows = conn.execute("""
        SELECT UPPER(TRIM(COALESCE(NULLIF(deporte_club, ''), 'No Especificado'))) as dep, COUNT(*) as cant
        FROM inscripciones
        GROUP BY dep
        ORDER BY cant DESC, dep ASC
    """).fetchall()
    deportes_count = {row['dep']: row['cant'] for row in deportes_rows}
    
    clubes_rows = conn.execute("""
        SELECT UPPER(TRIM(COALESCE(NULLIF(club, ''), 'No Especificado'))) as cl, COUNT(*) as cant
        FROM inscripciones
        GROUP BY cl
        ORDER BY cant DESC, cl ASC
    """).fetchall()
    clubes_count = {row['cl']: row['cant'] for row in clubes_rows}
    
    roles_rows = conn.execute("""
        SELECT TRIM(COALESCE(NULLIF(rol, ''), 'No Especificado')) as r, COUNT(*) as cant
        FROM inscripciones
        GROUP BY r
        ORDER BY cant DESC, r ASC
    """).fetchall()
    roles_count = {row['r']: row['cant'] for row in roles_rows}
    
    return render_template("estadisticas.html", 
                           total_inscritos=total_inscritos,
                           deportes_count=deportes_count,
                           clubes_count=clubes_count,
                           roles_count=roles_count)

@app.route("/listado")
@roles_allowed('admin', 'club')
def listado():
    """Genera la lista de acreditación desde la base de datos"""
    if session.get('user_rol') == 'club':
        filtro_club = session.get('user_nombre')
    else:
        filtro_club = request.args.get('club')
    
    conn = get_db()
    
    if filtro_club:
        rows = conn.execute("""
            SELECT id, club, deporte_club, nombre_completo, rol, edad, 
                   disciplina_especifica, peso_kg, estatura_m, consentimiento, impreso
            FROM inscripciones 
            WHERE club = ?
            ORDER BY LOWER(deporte_club), LOWER(disciplina_especifica), 
                     CAST(CASE WHEN peso_kg = '' THEN '0' ELSE peso_kg END AS REAL)
        """, (filtro_club,)).fetchall()
    else:
        rows = conn.execute("""
            SELECT id, club, deporte_club, nombre_completo, rol, edad, 
                   disciplina_especifica, peso_kg, estatura_m, consentimiento, impreso
            FROM inscripciones 
            ORDER BY LOWER(deporte_club), LOWER(disciplina_especifica), 
                     CAST(CASE WHEN peso_kg = '' THEN '0' ELSE peso_kg END AS REAL)
        """).fetchall()
    
    # Convertir Row objects a dicts con las claves que esperan los templates
    inscripciones = []
    for row in rows:
        registro = {
            'id': row['id'],
            'Club': row['club'],
            'Deporte del Club': row['deporte_club'],
            'Nombre Completo': row['nombre_completo'],
            'Rol': row['rol'],
            'Edad': row['edad'],
            'Disciplina Específica': row['disciplina_especifica'],
            'Peso (kg)': row['peso_kg'],
            'Estatura (m)': row['estatura_m'],
            'Consentimiento': row['consentimiento'],
            'Impreso': row['impreso'] or 'No'
        }
        inscripciones.append(registro)
    
    total_inscritos = len(inscripciones)

    return render_template("listado.html", inscripciones=inscripciones, total_inscritos=total_inscritos)

@app.route("/descargar")
@roles_allowed('admin')
def descargar():
    """Genera y descarga un archivo CSV desde la base de datos"""
    conn = get_db()
    rows = conn.execute("""
        SELECT club, deporte_club, nombre_completo, rol, edad, 
               disciplina_especifica, peso_kg, estatura_m, consentimiento, impreso 
        FROM inscripciones 
        ORDER BY club, deporte_club
    """).fetchall()
    
    if not rows:
        flash("Todavía no hay datos para descargar.", "error")
        return redirect(url_for("listado"))
    
    # Generar CSV en memoria
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Club", "Deporte del Club", "Nombre Completo", 
        "Rol", "Edad", "Disciplina Específica", 
        "Peso (kg)", "Estatura (m)", "Consentimiento", "Impreso"
    ])
    for row in rows:
        writer.writerow([
            row['club'], row['deporte_club'], row['nombre_completo'],
            row['rol'], row['edad'], row['disciplina_especifica'],
            row['peso_kg'], row['estatura_m'], row['consentimiento'],
            row['impreso']
        ])
    
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=inscripciones_evento.csv"}
    )

@app.route("/clubes")
@roles_allowed('admin')
def clubes():
    """Página que muestra los clubes y al seleccionar uno muestra sus inscritos."""
    conn = get_db()
    rows = conn.execute("""
        SELECT club, deporte_club, nombre_completo, rol, edad, 
               disciplina_especifica, peso_kg, estatura_m 
        FROM inscripciones 
        ORDER BY club, deporte_club, nombre_completo
    """).fetchall()

    # Agrupar datos por club
    clubes_dict = {}  # { club_name: { info + lista inscritos } }
    inscritos_por_club = {}  # Para el JSON del frontend

    for row in rows:
        club_name = row['club'] or 'Sin Club'
        if club_name not in clubes_dict:
            clubes_dict[club_name] = {
                'nombre': club_name,
                'total': 0,
                'deportistas': 0,
                'acompanantes': 0,
                'entrenadores': 0,
                'staff': 0,
                'dirigentes': 0,
            }
            inscritos_por_club[club_name] = []

        clubes_dict[club_name]['total'] += 1
        rol = (row['rol'] or '').strip()
        if rol == 'Deportista':
            clubes_dict[club_name]['deportistas'] += 1
        elif rol == 'Acompañante':
            clubes_dict[club_name]['acompanantes'] += 1
        elif rol == 'Entrenador':
            clubes_dict[club_name]['entrenadores'] += 1
        elif rol == 'Staff':
            clubes_dict[club_name]['staff'] += 1
        elif rol == 'Dirigente de Club':
            clubes_dict[club_name]['dirigentes'] += 1

        inscritos_por_club[club_name].append({
            'nombre': row['nombre_completo'],
            'rol': rol,
            'edad': row['edad'],
            'deporte': row['deporte_club'] or '',
            'disciplina': row['disciplina_especifica'] or '',
            'peso': row['peso_kg'] or '',
            'estatura': row['estatura_m'] or '',
        })

    # Ordenar clubes por total de inscritos (mayor primero)
    clubes_lista = sorted(clubes_dict.values(), key=lambda x: -x['total'])

    return render_template("clubes.html",
                           clubes=clubes_lista,
                           inscritos_json=json.dumps(inscritos_por_club, ensure_ascii=False))

@app.route("/deportes")
@roles_allowed('admin')
def deportes():
    """Página que muestra deportes, disciplinas y número de deportistas inscritos."""
    conn = get_db()
    rows = conn.execute("""
        SELECT deporte_club, disciplina_especifica, nombre_completo, edad, club, peso_kg, estatura_m 
        FROM inscripciones 
        WHERE rol = 'Deportista' AND deporte_club != 'Staff General'
        ORDER BY deporte_club, disciplina_especifica, nombre_completo
    """).fetchall()

    # Estructura: { deporte: { total, disciplinas: { disc: { total, inscritos: [...] } } } }
    deportes_dict = {}
    inscritos_por_disciplina = {}  # Para JSON frontend

    for row in rows:
        deporte = (row['deporte_club'] or 'No Especificado').strip()
        disciplina = (row['disciplina_especifica'] or 'General').strip()

        if deporte not in deportes_dict:
            deportes_dict[deporte] = {
                'nombre': deporte,
                'total': 0,
                'disciplinas': {},
            }

        deportes_dict[deporte]['total'] += 1

        if disciplina not in deportes_dict[deporte]['disciplinas']:
            deportes_dict[deporte]['disciplinas'][disciplina] = {
                'nombre': disciplina,
                'total': 0,
            }

        deportes_dict[deporte]['disciplinas'][disciplina]['total'] += 1

        # Clave compuesta para el JSON
        clave = f"{deporte}||{disciplina}"
        if clave not in inscritos_por_disciplina:
            inscritos_por_disciplina[clave] = []

        inscritos_por_disciplina[clave].append({
            'nombre': row['nombre_completo'],
            'edad': row['edad'],
            'club': row['club'] or '',
            'peso': row['peso_kg'] or '',
            'estatura': row['estatura_m'] or '',
        })

    # Convertir disciplinas dict a lista ordenada
    deportes_lista = []
    for dep in sorted(deportes_dict.values(), key=lambda x: -x['total']):
        disc_lista = sorted(dep['disciplinas'].values(), key=lambda x: -x['total'])
        deportes_lista.append({
            'nombre': dep['nombre'],
            'total': dep['total'],
            'disciplinas': disc_lista,
        })

    total_deportes = len(deportes_lista)
    total_disciplinas = sum(len(d['disciplinas']) for d in deportes_lista)
    total_deportistas = sum(d['total'] for d in deportes_lista)

    return render_template("deportes.html",
                           deportes=deportes_lista,
                           total_deportes=total_deportes,
                           total_disciplinas=total_disciplinas,
                           total_deportistas=total_deportistas,
                           inscritos_json=json.dumps(inscritos_por_disciplina, ensure_ascii=False))

@app.route("/escarapela")
@roles_allowed('admin')
def escarapela():
    """Vista para imprimir la escarapela individual"""
    nombre = request.args.get("nombre", "Participante")
    club = request.args.get("club", "Club")
    rol = request.args.get("rol", "Rol")
    prueba = request.args.get("prueba", "Disciplina")
    return render_template("escarapela.html", nombre=nombre, club=club, rol=rol, prueba=prueba)

@app.route("/planeador")
@roles_allowed('admin')
def planeador():
    """Herramienta de planificación de eventos inclusivos."""
    return render_template("planeador.html")

@app.route("/escaner")
@roles_allowed('admin', 'entrada')
def escaner():
    """Pantalla para que el facilitador lea el QR con la cámara"""
    conn = get_db()
    rows = conn.execute("SELECT nombre, fecha, hora, lugar, responsable FROM actividades").fetchall()
    
    actividades_existentes = []
    for row in rows:
        actividades_existentes.append({
            'Nombre de la Actividad': row['nombre'],
            'Fecha': row['fecha'],
            'Hora': row['hora'],
            'Lugar': row['lugar'],
            'Responsable': row['responsable']
        })
    return render_template("escaner.html", actividades=actividades_existentes)

@app.route("/actividades", methods=["GET", "POST"])
@roles_allowed('admin')
def actividades():
    """Vista para crear y listar actividades del evento"""
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        fecha = request.form.get("fecha", "").strip()
        hora = request.form.get("hora", "").strip()
        lugar = request.form.get("lugar", "").strip()
        responsable = request.form.get("responsable", "").strip()

        if not nombre or not fecha or not hora or not lugar or not responsable:
            flash("Todos los campos son obligatorios.", "error")
            return redirect(url_for("actividades"))

        try:
            conn = get_db()
            conn.execute("""
                INSERT INTO actividades (nombre, fecha, hora, lugar, responsable)
                VALUES (?, ?, ?, ?, ?)
            """, (nombre, fecha, hora, lugar, responsable))
            conn.commit()
            flash("¡Actividad creada exitosamente!", "success")
        except Exception as e:
            flash(f"Error al guardar actividad: {str(e)}", "error")
        return redirect(url_for("actividades"))

    # Leer actividades existentes
    conn = get_db()
    rows = conn.execute("SELECT nombre, fecha, hora, lugar, responsable FROM actividades").fetchall()
    
    lista_actividades = []
    for row in rows:
        lista_actividades.append({
            'Nombre de la Actividad': row['nombre'],
            'Fecha': row['fecha'],
            'Hora': row['hora'],
            'Lugar': row['lugar'],
            'Responsable': row['responsable']
        })

    return render_template("actividades.html", actividades=lista_actividades)

@app.route("/api/asistencia", methods=["POST"])
@roles_allowed('admin', 'entrada')
def api_asistencia():
    """Recibe los datos del QR y los guarda en la base de datos"""
    data = request.get_json(silent=True) or {}
    actividad = data.get("actividad", "General").strip() or "General"
    qr_text = data.get("qr_text", "")
    
    # Intentar extraer datos del texto del QR
    nombre, club, rol, prueba = "Desconocido", "Desconocido", "Desconocido", "Desconocido"
    try:
        lines = qr_text.splitlines()
        for line in lines:
            if line.startswith("Nombre:"): nombre = line.split(":", 1)[1].strip()
            elif line.startswith("Club:"): club = line.split(":", 1)[1].strip()
            elif line.startswith("Rol:"): rol = line.split(":", 1)[1].strip()
            elif line.startswith("Prueba:"): prueba = line.split(":", 1)[1].strip()
    except Exception:
        pass
        
    now = datetime.now()
    fecha_hora = now.strftime("%Y-%m-%d %H:%M:%S")
    start_of_day = now.strftime("%Y-%m-%d 00:00:00")
    end_of_day = now.strftime("%Y-%m-%d 23:59:59")
    
    # Guardar en la base de datos
    try:
        conn = get_db()
        
        # Verificar doble ingreso hoy usando rango indexado (idx_asistencia_check)
        already_exists = conn.execute("""
            SELECT 1 FROM asistencia 
            WHERE actividad = ? AND nombre = ? AND fecha_hora >= ? AND fecha_hora <= ?
        """, (actividad, nombre, start_of_day, end_of_day)).fetchone()
        
        if already_exists:
            return jsonify({
                "status": "already_scanned", 
                "message": "Este participante ya fue registrado hoy para esta actividad.", 
                "nombre": nombre
            })
            
        conn.execute("""
            INSERT INTO asistencia (actividad, fecha_hora, nombre, club, rol, prueba)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (actividad, fecha_hora, nombre, club, rol, prueba))
        conn.commit()
        return jsonify({"status": "success", "nombre": nombre, "club": club, "hora": fecha_hora})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/descargar_asistencia")
@roles_allowed('admin', 'entrada')
def descargar_asistencia():
    """Genera y descarga el reporte de asistencia como CSV"""
    conn = get_db()
    rows = conn.execute("""
        SELECT actividad, fecha_hora, nombre, club, rol, prueba 
        FROM asistencia 
        ORDER BY fecha_hora
    """).fetchall()
    
    if not rows:
        flash("Todavía no hay asistencias registradas.", "error")
        return redirect(url_for("escaner"))
    
    # Generar CSV en memoria
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Actividad", "Fecha y Hora", "Nombre", "Club", "Rol", "Prueba"])
    for row in rows:
        writer.writerow([
            row['actividad'], row['fecha_hora'], row['nombre'],
            row['club'], row['rol'], row['prueba']
        ])
    
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=reporte_asistencia.csv"}
    )

@app.route("/api/marcar_impresa", methods=["POST"])
@roles_allowed('admin')
def marcar_impresa():
    """Marca a un participante indicando que su escarapela ya fue impresa."""
    data = request.get_json(silent=True) or {}
    p_id = data.get("id")
    nombre = data.get("nombre")
    club = data.get("club")
    
    if not p_id and (not nombre or not club):
        return jsonify({"status": "error", "message": "Datos incompletos"}), 400
    
    try:
        conn = get_db()
        if p_id:
            conn.execute("UPDATE inscripciones SET impreso = 'Sí' WHERE id = ?", (p_id,))
        else:
            conn.execute("""
                UPDATE inscripciones 
                SET impreso = 'Sí' 
                WHERE nombre_completo = ? AND club = ?
            """, (nombre, club))
        conn.commit()
        return jsonify({"status": "success"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug_mode = os.environ.get("FLASK_DEBUG", "True").lower() in ("true", "1", "yes")
    app.run(debug=debug_mode, host="0.0.0.0", port=port)
