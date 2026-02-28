import os
from qgis.PyQt.QtCore import Qt, QCoreApplication
from qgis.PyQt.QtWidgets import QDialog, QMessageBox, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout, QFormLayout, QGroupBox, QSpacerItem, QSizePolicy, QCheckBox, QToolButton
from qgis.PyQt.QtGui import QPixmap, QFont, QIcon
from qgis.core import QgsSettings

from . import user_manager
from . import activity_logger

class SimpbbKudusDialog(QDialog):
    def __init__(self, parent=None):
        super(SimpbbKudusDialog, self).__init__(parent)
        
        self.user_role = None
        self.setWindowTitle(self.tr("SIMPBB-Kudus Login"))
        self.setFixedSize(450, 450)
        self.setWindowFlags(Qt.MSWindowsFixedSizeDialogHint)

        self._apply_style_sheet()

        # Main layout
        self.verticalLayout = QVBoxLayout(self)

        # --- Logo Layout ---
        dialogLogoLayout = QHBoxLayout()
        dialogLogoLayout.addItem(QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))
        
        self.dialog_logo_label = QLabel(self)
        self.dialog_logo_label.setMinimumSize(100, 124)
        self.dialog_logo_label.setMaximumSize(100, 124)
        logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets', 'logos', 'logo_kudus_2.png')
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path)
            self.dialog_logo_label.setPixmap(pixmap)
            self.dialog_logo_label.setScaledContents(True)
        dialogLogoLayout.addWidget(self.dialog_logo_label)
        dialogLogoLayout.addItem(QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))
        self.verticalLayout.addLayout(dialogLogoLayout)

        # --- Agency Label ---
        self.dialog_agency_label = QLabel(self.tr("Badan Pengelolaan Pendapatan, Keuangan dan Aset Daerah Kabupaten Kudus"))
        self.dialog_agency_label.setAlignment(Qt.AlignHCenter)
        self.dialog_agency_label.setWordWrap(True)
        self.verticalLayout.addWidget(self.dialog_agency_label)

        # --- Spacer ---
        self.verticalLayout.addItem(QSpacerItem(20, 10, QSizePolicy.Minimum, QSizePolicy.Fixed))

        # --- User Authentication GroupBox ---
        self.groupBox = QGroupBox(self.tr("User Authentication"))
        formLayout = QFormLayout(self.groupBox)

        label_username = QLabel(self.tr("Username:"))
        self.username_input = QLineEdit(self.groupBox)
        formLayout.addRow(label_username, self.username_input)

        label_password = QLabel(self.tr("Password:"))
        self.password_input = QLineEdit(self.groupBox)
        self.password_input.setEchoMode(QLineEdit.Password)

        # Show/Hide Password Button
        self.toggle_password_button = QToolButton(self.groupBox)
        self.toggle_password_button.setIcon(QIcon(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets', 'icons', 'eye_open.png')))
        self.toggle_password_button.setCheckable(True)
        self.toggle_password_button.clicked.connect(self._toggle_password_visibility)

        password_layout = QHBoxLayout()
        password_layout.addWidget(self.password_input)
        password_layout.addWidget(self.toggle_password_button)

        formLayout.addRow(label_password, password_layout)

        self.verticalLayout.addWidget(self.groupBox)

        # --- Remember Me Checkbox ---
        self.remember_me_checkbox = QCheckBox(self.tr("Ingat Saya"))
        self.verticalLayout.addWidget(self.remember_me_checkbox)

        # --- Login Button ---
        self.login_button = QPushButton(self.tr("Login"))
        self.verticalLayout.addWidget(self.login_button)

        # --- Connect Signals ---
        self.login_button.clicked.connect(self.handle_login)
        self.password_input.returnPressed.connect(self.handle_login)
        self.username_input.setFocus()

    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()

        if not username or not password:
            QMessageBox.warning(self, self.tr("Input Tidak Lengkap"), self.tr("Nama pengguna dan sandi harus diisi."))
            return

        role = user_manager.verify_user(username, password)

        if role:
            self.user_role = role
            activity_logger.log_login(username, role)
            
            if self.remember_me_checkbox.isChecked():
                token = user_manager.create_remember_token(username)
                QgsSettings().setValue("simpbb_kudus/remember_token", token)
            
            self.accept()
        else:
            QMessageBox.warning(self, self.tr("Login Gagal"), self.tr("Nama pengguna atau sandi salah."))

    def tr(self, message):
        return QCoreApplication.translate("SimpbbKudusDialog", message)

    def _toggle_password_visibility(self):
        if self.toggle_password_button.isChecked():
            self.password_input.setEchoMode(QLineEdit.Normal)
            self.toggle_password_button.setIcon(QIcon(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets', 'icons', 'eye_close.png')))
        else:
            self.password_input.setEchoMode(QLineEdit.Password)
            self.toggle_password_button.setIcon(QIcon(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets', 'icons', 'eye_open.png')))

    def tr(self, message):
        return QCoreApplication.translate("SimpbbKudusDialog", message)

    def _apply_style_sheet(self):
        style_sheet_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'style.qss')
        if os.path.exists(style_sheet_path):
            with open(style_sheet_path, "r") as f:
                self.setStyleSheet(f.read())
        else:
            QMessageBox.warning(self, self.tr("Peringatan"), self.tr("File style.qss tidak ditemukan."))
