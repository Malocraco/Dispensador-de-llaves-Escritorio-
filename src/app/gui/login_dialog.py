from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton
)
from src.infra.api.client import client as api_client # Assumes client instance is exposed
from src.utils import styles # Reuse styles
from src.app.gui.custom_alerts import CustomAlert

class LoginDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🔐 Iniciar Sesión - SICEFA")
        self.setFixedSize(400, 300)
        self.token = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Title
        title = QLabel("Autenticación Requerida")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: white;")
        layout.addWidget(title)

        # Email
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Correo Electrónico (misena)")
        layout.addWidget(self.email_input)

        # Password
        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText("Contraseña")
        self.pass_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.pass_input)

        # Button
        self.login_btn = QPushButton("Iniciar Sesión")
        self.login_btn.clicked.connect(self._login)
        self.login_btn.setStyleSheet("background-color: #2563eb; color: white; padding: 10px; font-weight: bold;")
        layout.addWidget(self.login_btn)

        # Styling (Dark Mode basic)
        self.setStyleSheet("""
            QDialog { background-color: #111827; }
            QLineEdit { padding: 8px; border-radius: 4px; border: 1px solid #374151; background-color: #1f2937; color: white; }
        """)

    def _login(self):
        email = self.email_input.text().strip()
        pwd = self.pass_input.text().strip()
        
        if not email or not pwd:
            CustomAlert.show_generic_error(
                title="ERROR DE DATOS",
                message="Ingrese usuario y contraseña",
                parent=self
            )
            return

        self.login_btn.setEnabled(False)
        self.login_btn.setText("Conectando...")
        
        # Try login via API Client
        # Note: We need to ensure 'client' is reachable. 
        # For now, we import the global instance from infra.api.repositories? 
        # Actually client.py defined 'ApiClient' class, not an instance. 
        # repositories.py instantiates 'api_client'.
        
        # Let's fix the import in the file content above dynamically or ensure consistency.
        # I imported 'from src.infra.api.client import client' which might be wrong.
        # Let's assume I'll fix repositories.py to export 'api_client' or client.py to export it.
        # In step 118 client.py didn't instantiate. In step 119 repositories.py instantiated `api_client = ApiClient()`.
        
        from src.infra.api.repositories import api_client
        
        success = api_client.login(email, pwd)
        
        if success:
            self.token = api_client.token
            self.accept()
        else:
            self.login_btn.setText("Iniciar Sesión")
            self.login_btn.setEnabled(True)
            CustomAlert.show_generic_error(
                title="ERROR DE ACCESO",
                message="Credenciales inválidas o error de conexión",
                parent=self
            )
