from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QWidget, QGraphicsDropShadowEffect
from PySide6.QtCore import Qt, QTimer, QSize
from PySide6.QtGui import QColor, QFont, QIcon, QPixmap

class CustomAlert(QDialog):
    """
    A custom, modern, monochromatic alert dialog.
    """
    def __init__(self, title, subtitle, icon_name="info", action_text="ENTENDIDO", auto_close=False, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(400, 280)
        
        self.auto_close = auto_close
        
        self._setup_ui(title, subtitle, icon_name, action_text)

    def _setup_ui(self, title_text, subtitle_text, icon_name, action_text):
        # Main Container with rounded corners and shadow
        self.container = QWidget(self)
        self.container.setObjectName("AlertContainer")
        self.container.setGeometry(10, 10, 380, 260)
        self.container.setStyleSheet("""
            #AlertContainer {
                background-color: #111827; /* Dark background */
                border: 1px solid #374151;
                border-radius: 12px;
            }
        """)
        
        # Drop Shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 150))
        shadow.setOffset(0, 4)
        self.container.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(self.container)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(15)
        layout.setAlignment(Qt.AlignCenter)
        
        # Icon
        self.icon_label = QLabel()
        self.icon_label.setObjectName("IconLabel")
        self.icon_label.setAlignment(Qt.AlignCenter)
        self.icon_label.setStyleSheet("border: none; background-color: transparent;")
        
        # Simple unicode mapping
        icons = {
            "prohibited": "⛔", # Access Denied
            "search": "🔍", # Fingerprint Not Found
            "check": "✅", # Access Granted
            "key": "🔑", # Key Assigned
            "return": "📥", # Key Returned
            "success": "✨" # Operation Successful (Striking)
        }
        
        icon_char = icons.get(icon_name, "ℹ️")
        self.icon_label.setText(icon_char)
        self.icon_label.setFont(QFont("Segoe UI Emoji", 48)) 
        layout.addWidget(self.icon_label)
        
        # Title
        self.title_label = QLabel(title_text.upper())
        self.title_label.setObjectName("TitleLabel")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setStyleSheet("""
            color: #FFFFFF;
            font-family: 'Segoe UI', sans-serif;
            font-size: 18px;
            font-weight: bold;
            letter-spacing: 1px;
            border: none;
        """)
        layout.addWidget(self.title_label)
        
        # Subtitle
        self.subtitle_label = QLabel(subtitle_text)
        self.subtitle_label.setObjectName("SubtitleLabel")
        self.subtitle_label.setAlignment(Qt.AlignCenter)
        self.subtitle_label.setWordWrap(True)
        self.subtitle_label.setStyleSheet("""
            color: #9CA3AF;
            font-family: 'Segoe UI', sans-serif;
            font-size: 14px;
            border: none;
        """)
        layout.addWidget(self.subtitle_label)
        
        # Button
        self.action_btn = QPushButton(action_text)
        self.action_btn.setObjectName("ActionButton")
        self.action_btn.setCursor(Qt.PointingHandCursor)
        self.action_btn.clicked.connect(self.accept)
        self.action_btn.setFixedHeight(40)
        self.action_btn.setStyleSheet("""
            QPushButton {
                background-color: #FFFFFF;
                color: #000000;
                font-weight: bold;
                border-radius: 6px;
                font-family: 'Segoe UI', sans-serif;
                font-size: 12px;
                border: none;
            }
            QPushButton:hover {
                background-color: #E5E7EB;
            }
            QPushButton:pressed {
                background-color: #D1D5DB;
            }
        """)
        layout.addWidget(self.action_btn)
        
        if self.auto_close:
            self.timer = QTimer(self)
            self.timer.timeout.connect(self.accept)
            self.timer.start(3000) # 3 seconds
            
            # Optional: Update button text to show it's closing? 
            # For now, kept simple as requested.

    @staticmethod
    def show_access_denied(parent=None, description="Esta huella no tiene permisos"):
        dialog = CustomAlert(
            title="ACCESO DENEGADO",
            subtitle=description,
            icon_name="prohibited",
            action_text="ENTENDIDO",
            parent=parent
        )
        dialog.exec()

    @staticmethod
    def show_fingerprint_not_found(parent=None):
        dialog = CustomAlert(
            title="HUELLA NO RECONOCIDA",
            subtitle="Huella digital no encontrada en el sistema",
            icon_name="search",
            action_text="ENTENDIDO",
            parent=parent
        )
        dialog.exec()

    @staticmethod
    def show_access_granted(user_name, role, parent=None):
        dialog = CustomAlert(
            title="ACCESO CONCEDIDO",
            subtitle=f"Bienvenido, {user_name}\n({role})",
            icon_name="check",
            action_text="INICIANDO INTERFAZ...",
            auto_close=True,
            parent=parent
        )
        dialog.exec()

    @staticmethod
    def show_key_assigned(key_code, parent=None):
        dialog = CustomAlert(
            title="LLAVE ENTREGADA",
            subtitle=f"Se asignó la llave {key_code}",
            icon_name="key",
            action_text="CONTINUAR",
            auto_close=True,
            parent=parent
        )
        dialog.exec()
        
    @staticmethod
    def show_key_returned(key_code=None, parent=None):
        msg = f"Recepción correcta de la llave {key_code}" if key_code else "Recepción correcta de la llave"
        dialog = CustomAlert(
            title="LLAVE DEVUELTA",
            subtitle=msg,
            icon_name="return",
            action_text="CONTINUAR",
            auto_close=True,
            parent=parent
        )
        dialog.exec()

    @staticmethod
    def show_generic_error(title="ERROR", message="Ocrruió un error", parent=None):
        dialog = CustomAlert(
            title=title,
            subtitle=message,
            icon_name="prohibited",
            action_text="ENTENDIDO",
            parent=parent
        )
        dialog.exec()

    @staticmethod
    def show_success(title="EXITOSO", message="Operación realizada correctamente", parent=None):
        """
        Muestra una alerta de éxito con un diseño llamativo y profesional.
        """
        dialog = CustomAlert(
            title=title,
            subtitle=message,
            icon_name="success",
            action_text="CONTINUAR",
            auto_close=True,
            parent=parent
        )
        # Personalizar para que sea "muy llamativa" y "profesional"
        # Fondo con gradiente sutil o color sólido vibrante pero oscuro
        dialog.container.setStyleSheet("""
            #AlertContainer {
                background-color: #064E3B; /* Emerald 900 - Muy elegante */
                border: 2px solid #10B981; /* Emerald 500 - borde brillante */
                border-radius: 16px;
            }
        """)
        
        # Título más grande y brillante
        dialog.title_label.setStyleSheet("""
            color: #D1FAE5; /* Emerald 100 */
            font-family: 'Segoe UI', sans-serif;
            font-size: 22px;
            font-weight: 800; /* Extra bold */
            letter-spacing: 1.5px;
            border: none;
        """)
        
        # Subtítulo más claro
        dialog.subtitle_label.setStyleSheet("""
            color: #A7F3D0; /* Emerald 200 */
            font-family: 'Segoe UI', sans-serif;
            font-size: 16px;
            font-weight: 500;
            border: none;
        """)
        
        # Botón con estilo "glass" o sólido contrastante
        dialog.action_btn.setStyleSheet("""
            QPushButton {
                background-color: #10B981; /* Emerald 500 */
                color: #FFFFFF;
                font-weight: bold;
                border-radius: 8px;
                font-family: 'Segoe UI', sans-serif;
                font-size: 14px;
                border: none;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #34D399; /* Emerald 400 */
            }
            QPushButton:pressed {
                background-color: #059669; /* Emerald 600 */
            }
        """)
        
        dialog.exec()

    @staticmethod
    def show_role_not_recognized(role_name="DESCONOCIDO", parent=None):
        """
        Muestra una alerta profesional de advertencia cuando el rol no es reconocido.
        """
        dialog = CustomAlert(
            title="ROL NO RECONOCIDO",
            subtitle=f"El rol '{role_name}' no tiene una interfaz asociada.\n\nContacte al administrador.",
            icon_name="prohibited", # O un nuevo icono de warning si se agrega
            action_text="ENTENDIDO",
            auto_close=False,
            parent=parent
        )
        
        # Tema Ámbar/Naranja - Advertencia Profesional
        # Fondo oscuro naranja muy profundo
        dialog.container.setStyleSheet("""
            #AlertContainer {
                background-color: #451a03; /* Amber 950 */
                border: 2px solid #f59e0b; /* Amber 500 */
                border-radius: 16px;
            }
        """)
        
        # Icono gigante (reemplazar con ⚠️ si está disponible en la fuente emoji)
        dialog.icon_label.setText("⚠️") 
        dialog.icon_label.setStyleSheet("border: none; background-color: transparent;")
        
        # Título ámbar claro
        dialog.title_label.setStyleSheet("""
            color: #fef3c7; /* Amber 100 */
            font-family: 'Segoe UI', sans-serif;
            font-size: 22px;
            font-weight: 800;
            letter-spacing: 1.5px;
            border: none;
        """)
        
        # Subtítulo ámbar suave
        dialog.subtitle_label.setStyleSheet("""
            color: #fcd34d; /* Amber 300 */
            font-family: 'Segoe UI', sans-serif;
            font-size: 16px;
            font-weight: 500;
            border: none;
        """)
        
        # Botón ámbar vibrante
        dialog.action_btn.setStyleSheet("""
            QPushButton {
                background-color: #f59e0b; /* Amber 500 */
                color: #000000;
                font-weight: bold;
                border-radius: 8px;
                font-family: 'Segoe UI', sans-serif;
                font-size: 14px;
                border: none;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #fbbf24; /* Amber 400 */
            }
            QPushButton:pressed {
                background-color: #d97706; /* Amber 600 */
            }
        """)
        
        dialog.exec()
