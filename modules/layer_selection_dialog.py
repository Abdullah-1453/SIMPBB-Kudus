
from qgis.PyQt.QtWidgets import QDialog, QVBoxLayout, QListView, QPushButton, QHBoxLayout, QSplitter
from qgis.PyQt.QtCore import QStringListModel
from qgis.core import QgsVectorLayer, QgsProject, QgsDataSourceUri
from .layer_data import HIERARCHY
from .config_manager import ConfigManager

class LayerSelectionDialog(QDialog):
    def __init__(self, iface, plugin_dir, parent=None):
        super(LayerSelectionDialog, self).__init__(parent)
        self.iface = iface
        self.setWindowTitle("Pilih Layer Desa")
        self.resize(500, 400)

        # Inisialisasi ConfigManager untuk mendapatkan detail koneksi PostGIS
        self.config_manager = ConfigManager(plugin_dir)

        # Layout utama
        layout = QVBoxLayout(self)

        # Splitter untuk membagi list view
        splitter = QSplitter(self)
        layout.addWidget(splitter)

        # List view untuk Kecamatan
        self.kecamatan_list_view = QListView()
        self.kecamatan_model = QStringListModel()
        self.kecamatan_list_view.setModel(self.kecamatan_model)
        
        # List view untuk Desa
        self.desa_list_view = QListView()
        self.desa_model = QStringListModel()
        self.desa_list_view.setModel(self.desa_model)

        splitter.addWidget(self.kecamatan_list_view)
        splitter.addWidget(self.desa_list_view)
        splitter.setSizes([200, 300]) # Atur ukuran awal

        # Tombol Tampilkan Layer
        self.tampilkan_button = QPushButton("Tampilkan Layer Desa")
        
        # Layout untuk tombol
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(self.tampilkan_button)
        button_layout.addStretch()

        layout.addLayout(button_layout)

        self.setLayout(layout)

        # Isi data kecamatan
        self.populate_kecamatan()

        # Koneksi sinyal
        self.kecamatan_list_view.selectionModel().selectionChanged.connect(self.update_desa_list)
        self.tampilkan_button.clicked.connect(self.load_selected_layer)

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
        desa_list = sorted(HIERARCHY.get(selected_kecamatan, {}).keys())
        self.desa_model.setStringList(desa_list)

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
        self.accept() # Tutup dialog setelah layer ditambahkan
