
from qgis.PyQt.QtCore import pyqtSignal, Qt
from qgis.PyQt.QtWidgets import QDialog, QLabel, QPushButton, QVBoxLayout
from qgis.PyQt.QtGui import QFont

class WelcomeDialog(QDialog):
    # Sinyal yang akan dipancarkan saat tombol "Mulai" diklik
    startClicked = pyqtSignal()

    def __init__(self, parent=None):
        super(WelcomeDialog, self).__init__(parent)

        self.setWindowTitle("Selamat Datang")
        self.setMinimumWidth(400)

        # Layout utama
        layout = QVBoxLayout(self)

        # Label Judul
        title_label = QLabel("SIMPBB Kabupaten Kudus")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)

        # Label Deskripsi
        description_label = QLabel(
            "Ini adalah aplikasi Sistem Informasi Geografis (SIG) untuk Pajak Bumi dan Bangunan "
            "Perdesaan dan Perkotaan (PBB-P2) Kabupaten Kudus. Silakan klik Mulai untuk login."
        )
        description_label.setWordWrap(True)
        description_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(description_label)

        # Tombol Mulai
        self.start_button = QPushButton("Mulai")
        self.start_button.clicked.connect(self.on_start_clicked)
        layout.addWidget(self.start_button)

    def on_start_clicked(self):
        """Memancarkan sinyal dan menutup dialog ini."""
        self.startClicked.emit()
        self.accept() # Tutup dialog sambutan
