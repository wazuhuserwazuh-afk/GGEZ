import requests
from bs4 import BeautifulSoup
import random
import string
import time

# Configuración de URLs
BASE_URL = "http://172.17.0.2"
SIGNUP_URL = f"{BASE_URL}/signup.php"
VOTE_URL = f"{BASE_URL}/vote.php"

def generar_string(n=8):
    """Genera una cadena aleatoria para usuario y contraseña"""
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=n))

def generar_datos_sesion(iteracion):
    # 1. Crear sesión nueva para obtener un PHPSESSID único
    s = requests.Session()
    s.headers.update({
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64; rv:140.0)',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
    })

    user = "audit_" + generar_string(6)
    password = "pass_" + generar_string(6)

    try:
        print(f"\n" + "="*65)
        print(f" [ AUDITORÍA DE SESIÓN #{iteracion} ]")
        print(f"="*65)

        # PASO 1: Registro del usuario
        # Enviamos los datos al signup.php
        reg_payload = {'username': user, 'password': password}
        s.post(SIGNUP_URL, data=reg_payload, allow_redirects=True)
        
        # Extraer la Cookie PHPSESSID asignada
        phpsessid = s.cookies.get('PHPSESSID')
        
        # PASO 2: Obtener el token CSRF de la página de votación
        # Accedemos como si fuéramos a votar para que el servidor genere el token
        res_voto = s.get(VOTE_URL, headers={'Referer': SIGNUP_URL})
        soup = BeautifulSoup(res_voto.text, 'html.parser')
        
        csrf_input = soup.find('input', {'name': '_csrf'})
        token_csrf = csrf_input['value'] if csrf_input else "NO GENERADO / ERROR"

        # MOSTRAR RESULTADOS
        print(f" [+] USUARIO:    {user}")
        print(f" [+] PASSWORD:   {password}")
        print(f" [+] COOKIE:     PHPSESSID={phpsessid}")
        print(f" [+] CSRF TOKEN: {token_csrf}")
        print("="*65)

        return True

    except Exception as e:
        print(f" [!] Error al procesar sesión: {e}")
        return False

if __name__ == "__main__":
    print("🚀 INICIANDO GENERADOR DE CREDENCIALES Y TOKENS")
    print("Este script NO emite votos, solo extrae la información de sesión.\n")
    
    try:
        ciclo = 1
        while True:
            ejecutar = generar_datos_sesion(ciclo)
            
            if ejecutar:
                print(f"\n[OK] Datos obtenidos para el ciclo {ciclo}.")
            
            # Pausa para no saturar el servidor y poder leer los datos
            print("\nEsperando 5 segundos para el siguiente usuario (Ctrl+C para salir)...")
            time.sleep(5)
            ciclo += 1
            
    except KeyboardInterrupt:
        print("\n\n[!] Generador detenido por el usuario.")
