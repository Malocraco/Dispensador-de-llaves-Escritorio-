import requests
from typing import Optional, Dict, Any
from src.config.settings import settings

class ApiClient:
    """
    Cliente base para consumir la API de SIGAC/SICEFA.
    Maneja la URL base y la autenticación (Bearer Token).
    """

    def __init__(self):
        # Asegúrate de agregar API_BASE_URL a settings.py
        self.base_url = getattr(settings, "API_BASE_URL", "http://sicefa.test/api")
        self.token: Optional[str] = "8|DayYCHISEhxyV3FMNXwMIPYOueBikfffGHzC43fR" # Token hardcoded para pruebas
        self.session = requests.Session()
        
        # Inyectar header de autorización directamente
        self.session.headers.update({
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/json",
            "Content-Type": "application/json"
        })
        
        if self.token:
             print(f"[DEBUG] ApiClient inicializado con Token manual: {self.token[:10]}...")
        else:
             print("[DEBUG] ApiClient inicializado SIN Token")

    def set_token(self, token: str):
        """Establece el token para futuras peticiones."""
        self.token = token
        self.session.headers.update({"Authorization": f"Bearer {token}"})
        print(f"[DEBUG] ApiClient token establecido (Login): {token[:10]}...")

    def login(self, email: str, password: str) -> bool:
        """
        Intenta iniciar sesión y guardar el token.
        Retorna True si fue exitoso.
        """
        endpoint = f"{self.base_url}/auth/login"
        try:
            response = self.session.post(endpoint, json={"email": email, "password": password})
            if response.status_code == 200:
                data = response.json()
                # Ajustar según la estructura real de respuesta de tu API de login
                # Generalmente Laravel Sanctum devuelve 'access_token' o 'token'
                token = data.get("access_token") or data.get("token")
                if token:
                    self.set_token(token)
                    return True
            return False
        except Exception as e:
            print(f"Error login API: {e}")
            return False

    def get(self, endpoint: str, params: Dict[str, Any] = None) -> Any:
        try:
            url = f"{self.base_url}/{endpoint.lstrip('/')}"
            # Timeout (connect, read)
            response = self.session.get(url, params=params, timeout=(5, 30))
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"API Request Error (GET {endpoint}): {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Status: {e.response.status_code}")
                try:
                    print(f"Response: {e.response.text}")
                except:
                    pass
            return None

    def post(self, endpoint: str, data: Dict[str, Any] = None) -> Any:
        try:
            url = f"{self.base_url}/{endpoint.lstrip('/')}"
            # Timeout (connect, read) - Reducido para evitar congelamientos largos
            response = self.session.post(url, json=data, timeout=(2, 5))
            # Validar solo errores de servidor (5xx) o conexión
            # Para 4xx (errores de lógica/cliente), queremos el JSON de respuesta
            # Para 4xx (errores de lógica/cliente), queremos el JSON de respuesta
            if response.status_code >= 500:
                response.raise_for_status()
                
            return response.json()
        except requests.RequestException as e:
            # Captura errores de conexión o 5xx si raise_for_status fue llamado
            print(f"API Request Error (POST {endpoint}): {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Status: {e.response.status_code}")
                try:
                    # Imprimir el cuerpo de la respuesta para ver el error de Laravel
                    print(f"Response Body: {e.response.text}") 
                    # Intentar devolver el JSON incluso en error si es posible parsearlo
                    return e.response.json()
                except:
                    pass
            return None

    def get_daily_programming(self, day: str) -> Optional[Dict[str, Any]]:
        """
        Obtiene la programación de instructores para un día específico.
        Endpoint: /sigac/instructors?day=YYYY-MM-DD
        """
        endpoint = "/sigac/instructors"
        params = {"day": day}
        return self.get(endpoint, params=params)

# Instancia global del cliente para ser usada en toda la app
client = ApiClient()
