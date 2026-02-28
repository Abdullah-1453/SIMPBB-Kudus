
import os
from qgis.PyQt.QtCore import QCoreApplication, Qt
from qgis.PyQt.QtWidgets import QDialog, QMessageBox, QLabel, QLineEdit, QPushButton, QVBoxLayout, QFormLayout, QGroupBox, QComboBox, QListWidget, QListWidgetItem

from . import user_manager
from . import activity_logger

class AdminDialog(QDialog):
    def __init__(self, parent=None):
        super(AdminDialog, self).__init__(parent)
        self.setWindowTitle(self.tr("Manajemen Pengguna"))
        self.setFixedSize(400, 450)

        self._apply_style_sheet()

        self.verticalLayout = QVBoxLayout(self)

        # --- Add New Operator GroupBox ---
        self.add_user_group_box = QGroupBox(self.tr("Tambah Operator Baru"))
        formLayout = QFormLayout(self.add_user_group_box)

        self.username_label = QLabel(self.tr("Username:"))
        self.username_input = QLineEdit(self.add_user_group_box)
        formLayout.addRow(self.username_label, self.username_input)

        self.password_label = QLabel(self.tr("Password:"))
        self.password_input = QLineEdit(self.add_user_group_box)
        self.password_input.setEchoMode(QLineEdit.Password)
        formLayout.addRow(self.password_label, self.password_input)

        self.role_label = QLabel(self.tr("Peran:"))
        self.role_combo_box = QComboBox(self.add_user_group_box)
        self.role_combo_box.addItem("operator")
        # Jika ingin admin juga bisa ditambahkan dari sini, uncomment baris di bawah:
        # self.role_combo_box.addItem("admin")
        formLayout.addRow(self.role_label, self.role_combo_box)

        self.add_user_button = QPushButton(self.tr("Tambah Pengguna"))
        formLayout.addRow("", self.add_user_button)

        self.verticalLayout.addWidget(self.add_user_group_box)

        # --- Manage Operators GroupBox ---
        self.manage_operators_group_box = QGroupBox(self.tr("Kelola Operator"))
        verticalLayout_2 = QVBoxLayout(self.manage_operators_group_box)

        self.operator_list_widget = QListWidget(self.manage_operators_group_box)
        verticalLayout_2.addWidget(self.operator_list_widget)

        self.delete_user_button = QPushButton(self.tr("Hapus Pengguna Terpilih"))
        verticalLayout_2.addWidget(self.delete_user_button)

        self.verticalLayout.addWidget(self.manage_operators_group_box)

        # --- Connect Signals ---
        self.add_user_button.clicked.connect(self.add_new_user)
        self.delete_user_button.clicked.connect(self.delete_selected_user)

        self.load_users()

    def load_users(self):
        self.operator_list_widget.clear()
        conn = user_manager.sqlite3.connect(user_manager.DB_FILE)
        cursor = conn.cursor()
        cursor.execute("SELECT username, role FROM users WHERE role != 'admin'")
        users = cursor.fetchall()
        conn.close()

        for username, role in users:
            item_text = f"{username} ({role})"
            item = QListWidgetItem(item_text)
            item.setData(Qt.UserRole, username)
            self.operator_list_widget.addItem(item)

    def add_new_user(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()
        role = self.role_combo_box.currentText()

        if not username or not password:
            QMessageBox.warning(self, self.tr("Input Tidak Lengkap"), self.tr("Username dan password harus diisi."))
            return

        if user_manager.add_user(username, password, role):
            QMessageBox.information(self, self.tr("Sukses"), self.tr(f"Pengguna {username} berhasil ditambahkan."))
            activity_logger.log_activity("USER_ADDED", "SYSTEM", f"User {username} ({role}) added.")
            self.username_input.clear()
            self.password_input.clear()
            self.load_users()
        else:
            QMessageBox.critical(self, self.tr("Error"), self.tr(f"Gagal menambahkan pengguna {username}. Mungkin username sudah ada."))

    def delete_selected_user(self):
        selected_item = self.operator_list_widget.currentItem()
        if not selected_item:
            QMessageBox.warning(self, self.tr("Peringatan"), self.tr("Pilih pengguna yang ingin dihapus."))
            return

        username_to_delete = selected_item.data(Qt.UserRole)

        reply = QMessageBox.question(self, self.tr("Konfirmasi Hapus"),
                                     self.tr(f"Anda yakin ingin menghapus pengguna {username_to_delete}? Ini tidak dapat dibatalkan."),
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QMessageBox.Yes:
            user_role = user_manager.get_user_role(username_to_delete)
            if user_role == "admin":
                QMessageBox.warning(self, self.tr("Peringatan"), self.tr("Pengguna dengan peran 'admin' tidak dapat dihapus."))
                return

            if user_manager.delete_user(username_to_delete):
                QMessageBox.information(self, self.tr("Sukses"), self.tr(f"Pengguna {username_to_delete} berhasil dihapus."))
                activity_logger.log_activity("USER_DELETED", "SYSTEM", f"User {username_to_delete} deleted.")
                self.load_users()
            else:
                QMessageBox.critical(self, self.tr("Error"), self.tr(f"Gagal menghapus pengguna {username_to_delete}."))

    def tr(self, message):
        return QCoreApplication.translate("AdminDialog", message)

    def _apply_style_sheet(self):
        style_sheet_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'style.qss')
        if os.path.exists(style_sheet_path):
            with open(style_sheet_path, "r") as f:
                self.setStyleSheet(f.read())
        else:
            QMessageBox.warning(self, self.tr("Peringatan"), self.tr("File style.qss tidak ditemukan."))