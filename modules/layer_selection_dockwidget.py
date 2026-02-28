import os
from qgis.PyQt.QtWidgets import QDockWidget, QVBoxLayout, QListView, QPushButton, QLineEdit, QWidget, QSizePolicy
from qgis.PyQt.QtCore import QStringListModel, Qt, QFileInfo
from qgis.core import QgsVectorLayer, QgsProject, QgsDataSourceUri, QgsRasterLayer, QgsMapLayer
from .layer_data import HIERARCHY
from .config_manager import ConfigManager

class LayerSelectionDockWidget(QDockWidget):
    def __init__(self, iface, plugin_dir, parent=None):
        super(LayerSelectionDockWidget, self).__init__("Manajemen Layer PBB-P2", parent)
        self.iface = iface
        self.plugin_dir = plugin_dir
        self.config_manager = ConfigManager(self.plugin_dir)

        self.setAllowedAreas(Qt.RightDockWidgetArea | Qt.LeftDockWidgetArea)

        self.main_widget = QWidget()
        self.setWidget(self.main_widget)

        # Layout utama
        layout = QVBoxLayout(self.main_widget)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)

        # List view untuk Kecamatan
        self.kecamatan_list_view = QListView()
        self.kecamatan_model = QStringListModel()
        self.kecamatan_list_view.setModel(self.kecamatan_model)
        self.kecamatan_list_view.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        layout.addWidget(self.kecamatan_list_view)
        
        # Input pencarian desa
        self.search_desa_input = QLineEdit()
        self.search_desa_input.setPlaceholderText("Cari Desa...")
        layout.addWidget(self.search_desa_input)

        # List view untuk Desa
        self.desa_list_view = QListView()
        self.desa_model = QStringListModel()
        self.desa_list_view.setModel(self.desa_model)
        self.desa_list_view.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        layout.addWidget(self.desa_list_view)
        layout.setStretchFactor(self.desa_list_view, 2)

        # Tombol Tampilkan Layer
        self.tampilkan_button = QPushButton("Tampilkan Layer Desa")
        layout.addWidget(self.tampilkan_button)

        # Tombol Tampilkan Citra
        self.basemap_button = QPushButton("Tampilkan Citra Satelit")
        layout.addWidget(self.basemap_button)

        # Isi data kecamatan
        self.populate_kecamatan()

        # Koneksi sinyal
        self.kecamatan_list_view.selectionModel().selectionChanged.connect(self.update_desa_list)
        self.search_desa_input.textChanged.connect(self.filter_desa_list)
        self.tampilkan_button.clicked.connect(self.load_selected_layer)
        self.basemap_button.clicked.connect(self.load_basemap_raster)

        # Apply QSS
        self.setStyleSheet("""
            QDockWidget {
                background-color: #f0f0f0;
                border: 1px solid #d0d0d0;
                titlebar-background-color: #e0e0e0;
            }
            QListView {
                border: 1px solid #c0c0c0;
                border-radius: 4px;
                background-color: #ffffff;
                selection-background-color: #a0c0ff;
                selection-color: #333333;
                padding: 2px;
            }
            QLineEdit {
                border: 1px solid #c0c0c0;
                border-radius: 4px;
                padding: 5px;
                background-color: #ffffff;
            }
            QPushButton {
                background-color: #4CAF50; /* Green */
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
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #367c39;
            }
        """)

    def populate_kecamatan(self):
        """Mengisi list view kecamatan dengan data dari HIERARCHY."""
        kecamatan_list = sorted(HIERARCHY.keys())
        self.kecamatan_model.setStringList(kecamatan_list)

    def update_desa_list(self):
        """Memperbarui list view desa berdasarkan kecamatan yang dipilih."""
        selected_indexes = self.kecamatan_list_view.selectedIndexes()
        if not selected_indexes:
            self.desa_model.setStringList([])
            return

        selected_kecamatan = selected_indexes[0].data()
        self.current_desa_list = sorted(HIERARCHY.get(selected_kecamatan, {}).keys())
        self.filter_desa_list(self.search_desa_input.text()) # Terapkan filter pencarian saat update

    def filter_desa_list(self, text):
        """Memfilter daftar desa berdasarkan teks pencarian."""
        if not hasattr(self, 'current_desa_list'):
            return
        
        filtered_list = [desa for desa in self.current_desa_list if text.lower() in desa.lower()]
        self.desa_model.setStringList(filtered_list)

    def load_selected_layer(self):
        """Memuat layer desa yang dipilih ke QGIS."""
        selected_kec_indexes = self.kecamatan_list_view.selectedIndexes()
        selected_desa_indexes = self.desa_list_view.selectedIndexes()

        if not selected_kec_indexes or not selected_desa_indexes:
            self.iface.messageBar().pushMessage("Peringatan", "Pilih kecamatan dan desa terlebih dahulu.", level=1, duration=3)
            return

        kecamatan = selected_kec_indexes[0].data()
        desa = selected_desa_indexes[0].data()
        layer_mv = HIERARCHY.get(kecamatan, {}).get(desa)

        if not layer_mv:
            self.iface.messageBar().pushMessage("Error", f"Layer untuk {desa} di {kecamatan} tidak ditemukan.", level=2, duration=3)
            return

        # Dapatkan detail koneksi PostGIS dari config
        postgis_config = self.config_manager.get_postgis_config()
        host = postgis_config.get('host')
        port = postgis_config.get('port')
        database = postgis_config.get('database')
        user = postgis_config.get('user')
        password = postgis_config.get('password')

        # Buat URI untuk layer PostGIS
        uri = QgsDataSourceUri()
        uri.setConnection(host, port, database, user, password)
        uri.setDataSource("public", layer_mv, "geom", "", "dnop") # Asumsi schema adalah 'public', kolom geometri 'geom', dan primary key 'dnop'

        # Buat layer dan tambahkan ke proyek
        layer_name = f"{desa} - {kecamatan}"
        layer = QgsVectorLayer(uri.uri(False), layer_name, "postgres")

        if not layer.isValid():
            self.iface.messageBar().pushMessage("Error", f"Gagal memuat layer: {layer.error().summary()}", level=2, duration=5)
            return

        QgsProject.instance().addMapLayer(layer)
        self.iface.messageBar().pushMessage("Sukses", f"Layer {layer_name} berhasil ditambahkan.", level=0, duration=3)

    def load_basemap_raster(self):
        """Memuat layer raster basemap dari path yang dikonfigurasi."""
        paths_config = self.config_manager.get_paths_config()
        raster_path = paths_config.get('raster_basemap')

        if not raster_path or not os.path.exists(raster_path):
            self.iface.messageBar().pushMessage("Error", "Path basemap raster tidak ditemukan atau tidak valid di config.json.", level=2, duration=5)
            return

        # Periksa apakah layer sudah ada di proyek
        for layer in QgsProject.instance().mapLayers().values():
            if layer.source() == raster_path and layer.type() == QgsMapLayer.RasterLayer:
                self.iface.messageBar().pushMessage("Info", "Basemap raster sudah dimuat.", level=0, duration=3)
                return

        file_info = QFileInfo(raster_path)
        file_name = file_info.fileName()

        raster_layer = QgsRasterLayer(raster_path, file_name)

        if not raster_layer.isValid():
            self.iface.messageBar().pushMessage("Error", f"Gagal memuat basemap raster: {raster_layer.error().summary()}", level=2, duration=5)
            return

        QgsProject.instance().addMapLayer(raster_layer)
        self.iface.messageBar().pushMessage("Sukses", "Basemap raster berhasil dimuat.", level=0, duration=3)