import os
from qgis.PyQt.QtCore import Qt, QCoreApplication
from qgis.PyQt.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout, QPushButton, QSpacerItem, QSizePolicy
from qgis.PyQt.QtGui import QPixmap, QFont

class SimpbbKudusDockWidget(QWidget):
    def __init__(self, iface, parent=None):
        super(SimpbbKudusDockWidget, self).__init__(parent)
        self.iface = iface
        
        self.setWindowTitle(self.tr("SIMPBB-Kudus"))
        self.setFixedSize(350, 800)

        self._apply_style_sheet()

        # Main layout
        self.verticalLayout = QVBoxLayout(self)

        # --- Logo Layout ---
        logo_layout = QHBoxLayout()
        logo_layout.addItem(QSpacerItem(60, 40, QSizePolicy.Expanding, QSizePolicy.Minimum))
        
        self.logo_label = QLabel(self)
        self.logo_label.setMinimumSize(125, 155)
        self.logo_label.setMaximumSize(125, 155)
        logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets', 'logos', 'logo_kudus.png')
        from qgis.core import Qgis
        self.iface.messageBar().pushMessage("Debug", f"Logo path: {logo_path}", level=Qgis.Info, duration=5)
        if os.path.exists(logo_path):
            self.iface.messageBar().pushMessage("Debug", "Logo file exists.", level=Qgis.Info, duration=5)
            pixmap = QPixmap(logo_path)
            if pixmap.isNull():
                self.iface.messageBar().pushMessage("Debug", "Pixmap is null. Image might be corrupted or invalid.", level=Qgis.Warning, duration=5)
            else:
                self.logo_label.setPixmap(pixmap.scaledToWidth(150, Qt.SmoothTransformation))
                self.logo_label.setScaledContents(True)
        else:
            self.iface.messageBar().pushMessage("Debug", "Logo file does NOT exist.", level=Qgis.Warning, duration=5)
        logo_layout.addWidget(self.logo_label)
        logo_layout.addItem(QSpacerItem(60, 40, QSizePolicy.Expanding, QSizePolicy.Minimum))
        self.verticalLayout.addLayout(logo_layout)

        # --- Title Label ---
        self.title_label = QLabel(self.tr("SIMPBB-Kudus"))
        font = QFont()
        font.setPointSize(14)
        font.setBold(True)
        self.title_label.setFont(font)
        self.title_label.setAlignment(Qt.AlignHCenter)
        self.verticalLayout.addWidget(self.title_label)

        # --- Description Label ---
        self.description_label = QLabel(self.tr("PBB-P2 merupakan sebuah aplikasi Sistem Informasi Geografis (SIG) untuk Pajak Bumi dan Bangunan Perdesaan dan Perkotaan Kabupaten Kudus."))
        self.description_label.setAlignment(Qt.AlignHCenter)
        self.description_label.setWordWrap(True)
        self.verticalLayout.addWidget(self.description_label)

        # --- Spacer ---
        self.verticalLayout.addItem(QSpacerItem(40, 60, QSizePolicy.Minimum, QSizePolicy.Expanding))

        # --- Start Button Layout ---
        start_button_layout = QHBoxLayout()
        start_button_layout.addItem(QSpacerItem(60, 40, QSizePolicy.Expanding, QSizePolicy.Minimum))
        
        self.start_button = QPushButton(self.tr("Mulai"))
        font = QFont()
        font.setPointSize(12)
        self.start_button.setFont(font)
        start_button_layout.addWidget(self.start_button)
        start_button_layout.addItem(QSpacerItem(60, 40, QSizePolicy.Expanding, QSizePolicy.Minimum))
        self.verticalLayout.addLayout(start_button_layout)

        # --- Help Label ---
        self.help_label = QLabel(self.tr("<a href=\"https://bppkad.kuduskab.go.id/halaman-kontak/\">Bantuan</a>"))
        self.help_label.setAlignment(Qt.AlignHCenter)
        self.help_label.setOpenExternalLinks(True)
        self.verticalLayout.addWidget(self.help_label)

        # --- Spacer ---
        self.verticalLayout.addItem(QSpacerItem(40, 60, QSizePolicy.Minimum, QSizePolicy.Expanding))

        # --- Agency Label (Logo BPPKAD) ---
        self.agency_label = QLabel(self)
        bppkad_logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets', 'logos', 'Logo_BPPKAD.png')
        if os.path.exists(bppkad_logo_path):
            bppkad_pixmap = QPixmap(bppkad_logo_path)
            self.agency_label.setPixmap(bppkad_pixmap.scaledToHeight(50, Qt.SmoothTransformation))
            self.agency_label.setAlignment(Qt.AlignHCenter)
        self.verticalLayout.addWidget(self.agency_label)

        # Add agency text label
        self.agency_text_label = QLabel(self.tr("Badan Pengelolaan Pendapatan, Keuangan dan Aset Daerah Kabupaten Kudus"))
        font = QFont()
        font.setItalic(True)
        self.agency_text_label.setFont(font)
        self.agency_text_label.setAlignment(Qt.AlignHCenter)
        self.agency_text_label.setWordWrap(True)
        self.verticalLayout.addWidget(self.agency_text_label)

        # --- Version Label ---
        self.version_label = QLabel(self.tr("Versi: 0.1"))
        font = QFont()
        font.setItalic(True)
        self.version_label.setFont(font)
        self.version_label.setAlignment(Qt.AlignHCenter)
        self.verticalLayout.addWidget(self.version_label)

    def tr(self, message):
        return QCoreApplication.translate("SimpbbKudusDockWidget", message)

    def _apply_style_sheet(self):
        style_sheet_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'style.qss')
        if os.path.exists(style_sheet_path):
            with open(style_sheet_path, "r") as f:
                self.setStyleSheet(f.read())
        else:
            QMessageBox.warning(self, self.tr("Peringatan"), self.tr("File style.qss tidak ditemukan."))
