from qgis.PyQt.QtWidgets import QDockWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView, QLabel, QWidget, QPushButton
from qgis.PyQt.QtCore import Qt
from qgis.core import QgsProject, QgsVectorLayer

class AttributeInfoDockWidget(QDockWidget):
    def __init__(self, iface, parent=None):
        self.iface = iface
        super(AttributeInfoDockWidget, self).__init__("Informasi Atribut Fitur", parent)
        self.setAllowedAreas(Qt.RightDockWidgetArea | Qt.LeftDockWidgetArea)
        self.setFixedWidth(350) # Ukuran lebar tetap

        self.main_widget = QWidget()
        self.setWidget(self.main_widget)

        self.layout = QVBoxLayout(self.main_widget)
        self.layout.setContentsMargins(5, 5, 5, 5)
        self.layout.setSpacing(5)

        self.table_widget = QTableWidget()
        self.table_widget.setColumnCount(2)
        self.table_widget.setHorizontalHeaderLabels(["Atribut", "Nilai"])
        self.table_widget.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_widget.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_widget.setWordWrap(True) # Aktifkan word wrap untuk seluruh tabel
        self.layout.addWidget(self.table_widget)

        self.zoom_button = QPushButton("Zoom ke Fitur")
        self.layout.addWidget(self.zoom_button)
        self.zoom_button.clicked.connect(self.zoom_to_feature)

        self.open_attribute_table_button = QPushButton("Buka Tabel Atribut")
        self.layout.addWidget(self.open_attribute_table_button)
        self.open_attribute_table_button.clicked.connect(self.open_attribute_table)

        self.current_feature = None # Untuk menyimpan fitur yang sedang ditampilkan
        self.current_layer = None # Untuk menyimpan layer dari fitur yang sedang ditampilkan

        self.setStyleSheet("""
            QDockWidget {
                background-color: #f0f0f0;
                border: 1px solid #d0d0d0;
                titlebar-background-color: #e0e0e0;
            }
            QTableWidget {
                border: 1px solid #c0c0c0;
                border-radius: 4px;
                background-color: #ffffff;
                selection-background-color: #a0c0ff;
                selection-color: #333333;
                gridline-color: #e0e0e0;
            }
            QTableWidget::item {
                padding: 5px;
            }
            QHeaderView::section {
                background-color: #e0e0e0;
                padding: 5px;
                border: 1px solid #d0d0d0;
                font-weight: bold;
            }
            QPushButton {
                background-color: #007bff; /* Blue */
                border: none;
                color: white;
                padding: 8px 16px;
                text-align: center;
                text-decoration: none;
                font-size: 14px;
                margin: 4px 2px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
            QPushButton:pressed {
                background-color: #004085;
            }
        """)

    def update_attributes(self, feature, layer):
        self.current_feature = feature
        self.current_layer = layer

        # Bersihkan tabel sebelum mengisi ulang
        self.table_widget.setRowCount(0)

        if not feature or not feature.isValid():
            self.layout.addWidget(QLabel("Tidak ada atribut yang ditemukan untuk fitur ini."))
            self.zoom_button.setEnabled(False)
            self.open_attribute_table_button.setEnabled(False)
            return

        self.zoom_button.setEnabled(True)
        self.open_attribute_table_button.setEnabled(True if isinstance(layer, QgsVectorLayer) else False)

        attributes = feature.attributes()
        fields = feature.fields()

        self.table_widget.setRowCount(len(attributes))
        for i, field in enumerate(fields):
            item_key = QTableWidgetItem(str(field.name()))
            item_value = QTableWidgetItem(str(attributes[i]))
            item_value.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter) # Pastikan teks rata kiri dan tengah vertikal
            self.table_widget.setItem(i, 0, item_key)
            self.table_widget.setItem(i, 1, item_value)
        
        self.table_widget.resizeRowsToContents() # Sesuaikan tinggi baris dengan konten

    def zoom_to_feature(self):
        if self.current_feature and self.current_feature.isValid() and self.current_layer:
            # Hapus seleksi yang ada di layer
            self.current_layer.removeSelection()
            
            # Pilih fitur yang sedang ditampilkan
            self.current_layer.select(self.current_feature.id())

            # Zoom ke extent fitur
            self.iface.mapCanvas().setExtent(self.current_feature.geometry().boundingBox())
            self.iface.mapCanvas().refresh()

    def open_attribute_table(self):
        if self.current_layer and isinstance(self.current_layer, QgsVectorLayer):
            self.iface.showAttributeTable(self.current_layer)
        else:
            self.iface.messageBar().pushMessage("Peringatan", "Tidak ada layer vektor aktif untuk membuka tabel atribut.", level=1, duration=3)