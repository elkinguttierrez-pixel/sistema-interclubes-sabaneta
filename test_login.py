import requests

session = requests.Session()
BASE_URL = "http://127.0.0.1:5000"

print("PASO 1: Accediendo a la página de login...")
r_get = session.get(f"{BASE_URL}/login")
print(f"Estado HTTP: {r_get.status_code}")

print("\nPASO 2: Intentando iniciar sesión con 'heikigani' y 'heikiganijudo2026'...")
login_data = {
    "username": "heikigani",
    "password": "heikiganijudo2026"
}
r_post = session.post(f"{BASE_URL}/login", data=login_data, allow_redirects=True)
print(f"URL final tras login: {r_post.url}")

if "panel_club" in r_post.url:
    print("\nPASO 3: Login exitoso. Estamos en el panel del club.")
    print("Vamos a intentar la verificación doble con 'Heikigani'...")
    verif_data = {
        "club_verificacion": "Heikigani"
    }
    r_verif = session.post(f"{BASE_URL}/panel_club", data=verif_data, allow_redirects=True)
    
    if "Identidad verificada" in r_verif.text:
        print("¡ÉXITO! La identidad fue verificada correctamente y los botones se desbloquearon.")
    else:
        print("¡FALLÓ! La verificación no pasó.")
        # Extraer el mensaje de error si existe
        if "flash error" in r_verif.text:
            print("Se encontró un mensaje de error en la pantalla.")
            # Un pequeño hack para extraer el texto del error
            try:
                error_part = r_verif.text.split('class="flash error"')[1].split('</div>')[0]
                print(f"MENSAJE DE ERROR MOSTRADO: {error_part.strip(' >')}")
            except:
                pass
else:
    print("\n¡FALLÓ! No nos redirigió al panel del club. ¿Quizás la contraseña está mal?")
    if "Usuario o contraseña incorrectos" in r_post.text:
        print("El sistema dice: Usuario o contraseña incorrectos.")
