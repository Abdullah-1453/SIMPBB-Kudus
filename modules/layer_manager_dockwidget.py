import os
from qgis.PyQt.QtWidgets import QDockWidget, QLabel, QVBoxLayout, QWidget, QPushButton, QListWidget, QMessageBox, QLineEdit, QSpacerItem, QSizePolicy, QListWidgetItem, QListWidgetItem
from qgis.PyQt.QtCore import Qt, QCoreApplication, QSortFilterProxyModel
from qgis.core import QgsRasterLayer, QgsVectorLayer, QgsProject, Qgis


class LayerManagerDockWidget(QDockWidget):
    _LAYER_DATA = [
        {"no": 1, "kecamatan": "KALIWUNGU", "desa": "BLIMBING KIDUL", "layer_mv": "mv_pbb_3319010001"},
        {"no": 2, "kecamatan": "KALIWUNGU", "desa": "BANGET", "layer_mv": "mv_pbb_3319010002"},
        {"no": 3, "kecamatan": "KALIWUNGU", "desa": "SETROKALANGAN", "layer_mv": "mv_pbb_3319010003"},
        {"no": 4, "kecamatan": "KALIWUNGU", "desa": "GARUNG KIDUL", "layer_mv": "mv_pbb_3319010004"},
        {"no": 5, "kecamatan": "KALIWUNGU", "desa": "KEDUNGDOWO", "layer_mv": "mv_pbb_3319010005"},
        {"no": 6, "kecamatan": "KALIWUNGU", "desa": "GAMONG", "layer_mv": "mv_pbb_3319010006"},
        {"no": 7, "kecamatan": "KALIWUNGU", "desa": "SIDOREKSO", "layer_mv": "mv_pbb_3319010007"},
        {"no": 8, "kecamatan": "KALIWUNGU", "desa": "PAPRINGAN", "layer_mv": "mv_pbb_3319010008"},
        {"no": 9, "kecamatan": "KALIWUNGU", "desa": "KALIWUNGU", "layer_mv": "mv_pbb_3319010009"},
        {"no": 10, "kecamatan": "KALIWUNGU", "desa": "MIJEN", "layer_mv": "mv_pbb_3319010010"},
        {"no": 11, "kecamatan": "KALIWUNGU", "desa": "KARANGAMPEL", "layer_mv": "mv_pbb_3319010011"},
        {"no": 12, "kecamatan": "KALIWUNGU", "desa": "GARUNG LOR", "layer_mv": "mv_pbb_3319010012"},
        {"no": 13, "kecamatan": "KALIWUNGU", "desa": "PRAMBATAN LOR", "layer_mv": "mv_pbb_3319010013"},
        {"no": 14, "kecamatan": "KALIWUNGU", "desa": "PRAMBATAN KIDUL", "layer_mv": "mv_pbb_3319010014"},
        {"no": 15, "kecamatan": "KALIWUNGU", "desa": "BAKALAN KRAPYAK", "layer_mv": "mv_pbb_3319010015"},
        {"no": 16, "kecamatan": "KOTA KUDUS", "desa": "PURWOSARI", "layer_mv": "mv_pbb_3319020001"},
        {"no": 17, "kecamatan": "KOTA KUDUS", "desa": "JANGGALAN", "layer_mv": "mv_pbb_3319020002"},
        {"no": 18, "kecamatan": "KOTA KUDUS", "desa": "DEMANGAN", "layer_mv": "mv_pbb_3319020003"},
        {"no": 19, "kecamatan": "KOTA KUDUS", "desa": "SUNGGINGAN", "layer_mv": "mv_pbb_3319020004"},
        {"no": 20, "kecamatan": "KOTA KUDUS", "desa": "PANJUNAN", "layer_mv": "mv_pbb_3319020005"},
        {"no": 21, "kecamatan": "KOTA KUDUS", "desa": "WERGU KULON", "layer_mv": "mv_pbb_3319020006"},
        {"no": 22, "kecamatan": "KOTA KUDUS", "desa": "WERGU WETAN", "layer_mv": "mv_pbb_3319020007"},
        {"no": 23, "kecamatan": "KOTA KUDUS", "desa": "MLATI KIDUL", "layer_mv": "mv_pbb_3319020008"},
        {"no": 24, "kecamatan": "KOTA KUDUS", "desa": "MLATINOROWITO", "layer_mv": "mv_pbb_3319020009"},
        {"no": 25, "kecamatan": "KOTA KUDUS", "desa": "MLATI LOR", "layer_mv": "mv_pbb_3319020010"},
        {"no": 26, "kecamatan": "KOTA KUDUS", "desa": "NGANGUK", "layer_mv": "mv_pbb_3319020011"},
        {"no": 27, "kecamatan": "KOTA KUDUS", "desa": "KRAMAT", "layer_mv": "mv_pbb_3319020012"},
        {"no": 28, "kecamatan": "KOTA KUDUS", "desa": "DEMAAN", "layer_mv": "mv_pbb_3319020013"},
        {"no": 29, "kecamatan": "KOTA KUDUS", "desa": "LANGGARDALEM", "layer_mv": "mv_pbb_3319020014"},
        {"no": 30, "kecamatan": "KOTA KUDUS", "desa": "KAUMAN", "layer_mv": "mv_pbb_3319020015"},
        {"no": 31, "kecamatan": "KOTA KUDUS", "desa": "DAMARAN", "layer_mv": "mv_pbb_3319020016"},
        {"no": 32, "kecamatan": "KOTA KUDUS", "desa": "KERJASAN", "layer_mv": "mv_pbb_3319020017"},
        {"no": 33, "kecamatan": "KOTA KUDUS", "desa": "KAJEKSAN", "layer_mv": "mv_pbb_3319020018"},
        {"no": 34, "kecamatan": "KOTA KUDUS", "desa": "KRANDON", "layer_mv": "mv_pbb_3319020019"},
        {"no": 35, "kecamatan": "KOTA KUDUS", "desa": "SINGOCANDI", "layer_mv": "mv_pbb_3319020020"},
        {"no": 36, "kecamatan": "KOTA KUDUS", "desa": "GLANTENGAN", "layer_mv": "mv_pbb_3319020021"},
        {"no": 37, "kecamatan": "KOTA KUDUS", "desa": "BARONGAN", "layer_mv": "mv_pbb_3319020022"},
        {"no": 38, "kecamatan": "KOTA KUDUS", "desa": "KALIPUTU", "layer_mv": "mv_pbb_3319020023"},
        {"no": 39, "kecamatan": "KOTA KUDUS", "desa": "BURIKAN", "layer_mv": "mv_pbb_3319020024"},
        {"no": 40, "kecamatan": "KOTA KUDUS", "desa": "RENDENG", "layer_mv": "mv_pbb_3319020025"},
        {"no": 41, "kecamatan": "JATI", "desa": "TANJUNG KARANG", "layer_mv": "mv_pbb_3319030001"},
        {"no": 42, "kecamatan": "JATI", "desa": "JETIS KAPUAN", "layer_mv": "mv_pbb_3319030002"},
        {"no": 43, "kecamatan": "JATI", "desa": "LORAM KULON", "layer_mv": "mv_pbb_3319030003"},
        {"no": 44, "kecamatan": "JATI", "desa": "JATI WETAN", "layer_mv": "mv_pbb_3319030004"},
        {"no": 45, "kecamatan": "JATI", "desa": "JATI KULON", "layer_mv": "mv_pbb_3319030005"},
        {"no": 46, "kecamatan": "JATI", "desa": "PASURUHAN LOR", "layer_mv": "mv_pbb_3319030006"},
        {"no": 47, "kecamatan": "JATI", "desa": "PASURUHAN KIDUL", "layer_mv": "mv_pbb_3319030007"},
        {"no": 48, "kecamatan": "JATI", "desa": "PLOSO", "layer_mv": "mv_pbb_3319030008"},
        {"no": 49, "kecamatan": "JATI", "desa": "GETAS PEJATEN", "layer_mv": "mv_pbb_3319030009"},
        {"no": 50, "kecamatan": "JATI", "desa": "LORAM WETAN", "layer_mv": "mv_pbb_3319030010"},
        {"no": 51, "kecamatan": "JATI", "desa": "JEPANG PAKIS", "layer_mv": "mv_pbb_3319030011"},
        {"no": 52, "kecamatan": "JATI", "desa": "MEGAWON", "layer_mv": "mv_pbb_3319030012"},
        {"no": 53, "kecamatan": "JATI", "desa": "TUMPANG KRASAK", "layer_mv": "mv_pbb_3319030013"},
        {"no": 54, "kecamatan": "JATI", "desa": "NGEMBAL KULON", "layer_mv": "mv_pbb_3319030014"},
        {"no": 55, "kecamatan": "UNDAAN", "desa": "WONOSOCO", "layer_mv": "mv_pbb_3319040001"},
        {"no": 56, "kecamatan": "UNDAAN", "desa": "LAMBANGAN", "layer_mv": "mv_pbb_3319040002"},
        {"no": 57, "kecamatan": "UNDAAN", "desa": "KALIREJO", "layer_mv": "mv_pbb_3319040003"},
        {"no": 58, "kecamatan": "UNDAAN", "desa": "MEDINI", "layer_mv": "mv_pbb_3319040004"},
        {"no": 59, "kecamatan": "UNDAAN", "desa": "SAMBUNG", "layer_mv": "mv_pbb_3319040005"},
        {"no": 60, "kecamatan": "UNDAAN", "desa": "GLAGAH WARU", "layer_mv": "mv_pbb_3319040006"},
        {"no": 61, "kecamatan": "UNDAAN", "desa": "KUTUK", "layer_mv": "mv_pbb_3319040007"},
        {"no": 62, "kecamatan": "UNDAAN", "desa": "UNDAAN KIDUL", "layer_mv": "mv_pbb_3319040008"},
        {"no": 63, "kecamatan": "UNDAAN", "desa": "UNDAAN TENGAH", "layer_mv": "mv_pbb_3319040009"},
        {"no": 64, "kecamatan": "UNDAAN", "desa": "KARANGROWO", "layer_mv": "mv_pbb_3319040010"},
        {"no": 65, "kecamatan": "UNDAAN", "desa": "LARIKREJO", "layer_mv": "mv_pbb_3319040011"},
        {"no": 66, "kecamatan": "UNDAAN", "desa": "UNDAAN LOR", "layer_mv": "mv_pbb_3319040012"},
        {"no": 67, "kecamatan": "UNDAAN", "desa": "WATES", "layer_mv": "mv_pbb_3319040013"},
        {"no": 68, "kecamatan": "UNDAAN", "desa": "NGEMPLAK", "layer_mv": "mv_pbb_3319040014"},
        {"no": 69, "kecamatan": "UNDAAN", "desa": "TERANGMAS", "layer_mv": "mv_pbb_3319040015"},
        {"no": 70, "kecamatan": "UNDAAN", "desa": "BERUGENJANG", "layer_mv": "mv_pbb_3319040016"},
        {"no": 71, "kecamatan": "MEJOBO", "desa": "GULANG", "layer_mv": "mv_pbb_3319050001"},
        {"no": 72, "kecamatan": "MEJOBO", "desa": "JEPANG", "layer_mv": "mv_pbb_3319050002"},
        {"no": 73, "kecamatan": "MEJOBO", "desa": "PAYAMAN", "layer_mv": "mv_pbb_3319050003"},
        {"no": 74, "kecamatan": "MEJOBO", "desa": "KIRIG", "layer_mv": "mv_pbb_3319050004"},
        {"no": 75, "kecamatan": "MEJOBO", "desa": "TEMULUS", "layer_mv": "mv_pbb_3319050005"},
        {"no": 76, "kecamatan": "MEJOBO", "desa": "KESAMBI", "layer_mv": "mv_pbb_3319050006"},
        {"no": 77, "kecamatan": "MEJOBO", "desa": "JOJO", "layer_mv": "mv_pbb_3319050007"},
        {"no": 78, "kecamatan": "MEJOBO", "desa": "HADIWARNO", "layer_mv": "mv_pbb_3319050008"},
        {"no": 79, "kecamatan": "MEJOBO", "desa": "MEJOBO", "layer_mv": "mv_pbb_3319050009"},
        {"no": 80, "kecamatan": "MEJOBO", "desa": "GOLANTEPUS", "layer_mv": "mv_pbb_3319050010"},
        {"no": 81, "kecamatan": "MEJOBO", "desa": "TENGGELES", "layer_mv": "mv_pbb_3319050011"},
        {"no": 82, "kecamatan": "JEKULO", "desa": "SADANG", "layer_mv": "mv_pbb_3319060001"},
        {"no": 83, "kecamatan": "JEKULO", "desa": "BULUNG CANGKRING", "layer_mv": "mv_pbb_3319060002"},
        {"no": 84, "kecamatan": "JEKULO", "desa": "BULUNG KULON", "layer_mv": "mv_pbb_3319060003"},
        {"no": 85, "kecamatan": "JEKULO", "desa": "SIDOMULYO", "layer_mv": "mv_pbb_3319060004"},
        {"no": 86, "kecamatan": "JEKULO", "desa": "GONDOHARUM", "layer_mv": "mv_pbb_3319060005"},
        {"no": 87, "kecamatan": "JEKULO", "desa": "TERBAN", "layer_mv": "mv_pbb_3319060006"},
        {"no": 88, "kecamatan": "JEKULO", "desa": "PLADEN", "layer_mv": "mv_pbb_3319060007"},
        {"no": 89, "kecamatan": "JEKULO", "desa": "KLALING", "layer_mv": "mv_pbb_3319060008"},
        {"no": 90, "kecamatan": "JEKULO", "desa": "JEKULO", "layer_mv": "mv_pbb_3319060009"},
        {"no": 91, "kecamatan": "JEKULO", "desa": "HADIPOLO", "layer_mv": "mv_pbb_3319060010"},
        {"no": 92, "kecamatan": "JEKULO", "desa": "HONGGOSOCO", "layer_mv": "mv_pbb_3319060011"},
        {"no": 93, "kecamatan": "JEKULO", "desa": "TANJUNGREJO", "layer_mv": "mv_pbb_3319060012"},
        {"no": 94, "kecamatan": "BAE", "desa": "PEGANJARAN", "layer_mv": "mv_pbb_3319070001"},
        {"no": 95, "kecamatan": "BAE", "desa": "PANJANG", "layer_mv": "mv_pbb_3319070002"},
        {"no": 96, "kecamatan": "BAE", "desa": "PURWOREJO", "layer_mv": "mv_pbb_3319070003"},
        {"no": 97, "kecamatan": "BAE", "desa": "BACIN", "layer_mv": "mv_pbb_3319070004"},
        {"no": 98, "kecamatan": "BAE", "desa": "PEDAWANG", "layer_mv": "mv_pbb_3319070005"},
        {"no": 99, "kecamatan": "BAE", "desa": "DERSALAM", "layer_mv": "mv_pbb_3319070006"},
        {"no": 100, "kecamatan": "BAE", "desa": "NGEMBALREJO", "layer_mv": "mv_pbb_3319070007"},
        {"no": 101, "kecamatan": "BAE", "desa": "KARANGBENER", "layer_mv": "mv_pbb_3319070008"},
        {"no": 102, "kecamatan": "BAE", "desa": "GONDANG MANIS", "layer_mv": "mv_pbb_3319070009"},
        {"no": 103, "kecamatan": "BAE", "desa": "BAE", "layer_mv": "mv_pbb_3319070010"},
        {"no": 104, "kecamatan": "GEBOG", "desa": "GETASRABI", "layer_mv": "mv_pbb_3319080001"},
        {"no": 105, "kecamatan": "GEBOG", "desa": "KLUMPIT", "layer_mv": "mv_pbb_3319080002"},
        {"no": 106, "kecamatan": "GEBOG", "desa": "GRIBIG", "layer_mv": "mv_pbb_3319080003"},
        {"no": 107, "kecamatan": "GEBOG", "desa": "KARANGMALANG", "layer_mv": "mv_pbb_3319080004"},
        {"no": 108, "kecamatan": "GEBOG", "desa": "PADURENAN", "layer_mv": "mv_pbb_3319080005"},
        {"no": 109, "kecamatan": "GEBOG", "desa": "BESITO", "layer_mv": "mv_pbb_3319080006"},
        {"no": 110, "kecamatan": "GEBOG", "desa": "JURANG", "layer_mv": "mv_pbb_3319080007"},
        {"no": 111, "kecamatan": "GEBOG", "desa": "GONDOSARI", "layer_mv": "mv_pbb_3319080008"},
        {"no": 112, "kecamatan": "GEBOG", "desa": "KEDUNGSARI", "layer_mv": "mv_pbb_3319080009"},
        {"no": 113, "kecamatan": "GEBOG", "desa": "MENAWAN", "layer_mv": "mv_pbb_3319080010"},
        {"no": 114, "kecamatan": "GEBOG", "desa": "RAHTAWU", "layer_mv": "mv_pbb_3319080011"},
        {"no": 115, "kecamatan": "DAWE", "desa": "SAMIREJO", "layer_mv": "mv_pbb_3319090001"},
        {"no": 116, "kecamatan": "DAWE", "desa": "CENDONO", "layer_mv": "mv_pbb_3319090002"},
        {"no": 117, "kecamatan": "DAWE", "desa": "MARGOREJO", "layer_mv": "mv_pbb_3319090003"},
        {"no": 118, "kecamatan": "DAWE", "desa": "REJOSARI", "layer_mv": "mv_pbb_3319090004"},
        {"no": 119, "kecamatan": "DAWE", "desa": "KANDANGMAS", "layer_mv": "mv_pbb_3319090005"},
        {"no": 120, "kecamatan": "DAWE", "desa": "LAU", "layer_mv": "mv_pbb_3319090006"},
        {"no": 121, "kecamatan": "DAWE", "desa": "PIJI", "layer_mv": "mv_pbb_3319090007"},
        {"no": 122, "kecamatan": "DAWE", "desa": "PUYOH", "layer_mv": "mv_pbb_3319090008"},
        {"no": 123, "kecamatan": "DAWE", "desa": "SOCO", "layer_mv": "mv_pbb_3319090009"},
        {"no": 124, "kecamatan": "DAWE", "desa": "TERNADI", "layer_mv": "mv_pbb_3319090010"},
        {"no": 125, "kecamatan": "DAWE", "desa": "KAJAR", "layer_mv": "mv_pbb_3319090011"},
        {"no": 126, "kecamatan": "DAWE", "desa": "CRANGGANG", "layer_mv": "mv_pbb_3319090012"},
        {"no": 127, "kecamatan": "DAWE", "desa": "TERGO", "layer_mv": "mv_pbb_3319090013"},
        {"no": 128, "kecamatan": "DAWE", "desa": "GLAGAH KULON", "layer_mv": "mv_pbb_3319090014"},
        {"no": 129, "kecamatan": "DAWE", "desa": "DUKUH WARINGIN", "layer_mv": "mv_pbb_3319090015"},
        {"no": 130, "kecamatan": "DAWE", "desa": "KUWUKAN", "layer_mv": "mv_pbb_3319090016"},
        {"no": 131, "kecamatan": "DAWE", "desa": "COLO", "layer_mv": "mv_pbb_3319090017"},
        {"no": 132, "kecamatan": "DAWE", "desa": "JAPAN", "layer_mv": "mv_pbb_3319090018"}
    ]
    def __init__(self, iface, config_manager, parent=None):
        super(LayerManagerDockWidget, self).__init__("Manajer Layer PBB-P2", parent)
        self.iface = iface
        self.config_manager = config_manager
        self.setObjectName("LayerManagerDockWidget")

        # Create main widget and layout
        self.dockWidgetContents = QWidget(self)
        self.setWidget(self.dockWidgetContents)
        self.verticalLayout = QVBoxLayout(self.dockWidgetContents)
        self.verticalLayout.setContentsMargins(10, 10, 10, 10) # Add some margins
        self.verticalLayout.setSpacing(8) # Adjust spacing

        # label_default_wms
        self.label_default_wms = QLabel(self.dockWidgetContents)
        self.label_default_wms.setText(self.tr("Daftar Layer Peta Bidang PBB-P2 Kabupaten Kudus"))
        self.label_default_wms.setAlignment(Qt.AlignCenter)
        self.verticalLayout.addWidget(self.label_default_wms)

        # Search input
        self.search_input = QLineEdit(self.dockWidgetContents)
        self.search_input.setPlaceholderText(self.tr("Cari Layer..."))
        self.verticalLayout.addWidget(self.search_input)

        # Kecamatan List Widget
        self.kecamatan_list_widget = QListWidget(self.dockWidgetContents)
        self.verticalLayout.addWidget(self.kecamatan_list_widget)

        # Desa Label
        self.label_desa_list = QLabel(self.dockWidgetContents)
        self.label_desa_list.setText(self.tr("Daftar Desa/Kelurahan:"))
        self.verticalLayout.addWidget(self.label_desa_list)

        # Desa List Widget
        self.desa_list_widget = QListWidget(self.dockWidgetContents)
        self.verticalLayout.addWidget(self.desa_list_widget)

        # Desa Label
        self.label_desa_list = QLabel(self.dockWidgetContents)
        self.label_desa_list.setText(self.tr("Daftar Desa/Kelurahan:"))
        self.verticalLayout.addWidget(self.label_desa_list)

        # Desa List Widget
        self.desa_list_widget = QListWidget(self.dockWidgetContents)
        self.verticalLayout.addWidget(self.desa_list_widget)

        # tampilkan_button
        self.tampilkan_button = QPushButton(self.dockWidgetContents)
        self.tampilkan_button.setText(self.tr("Tampilkan Layer Desa"))
        self.verticalLayout.addWidget(self.tampilkan_button)

        # load_basemap_button
        self.load_basemap_button = QPushButton(self.dockWidgetContents)
        self.load_basemap_button.setText(self.tr("Muat Citra Satelit (Basemap)"))
        self.verticalLayout.addWidget(self.load_basemap_button)

        # verticalSpacer
        verticalSpacer = QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding)
        self.verticalLayout.addItem(verticalSpacer)

        # Connect signals and slots
        self.tampilkan_button.clicked.connect(self._load_selected_layer)
        self.load_basemap_button.clicked.connect(self.load_basemap_raster)
        self.search_input.textChanged.connect(self._filter_kecamatan_list)

        self._populate_kecamatan_list()

    def tr(self, message):
        return QCoreApplication.translate("LayerManagerDockWidget", message)

    def _populate_kecamatan_list(self):
        """Mengisi QListWidget dengan daftar kecamatan unik."""
        self.kecamatan_list_widget.clear()
        unique_kecamatan = sorted(list(set(item['kecamatan'] for item in self._LAYER_DATA)))
        for kecamatan in unique_kecamatan:
            self.kecamatan_list_widget.addItem(kecamatan)

    def _on_kecamatan_selected(self, item):
        """Mengisi QListWidget desa berdasarkan kecamatan yang dipilih."""
        selected_kecamatan = item.text()
        self.desa_list_widget.clear()
        
        desa_for_kecamatan = sorted([item_data for item_data in self._LAYER_DATA if item_data['kecamatan'] == selected_kecamatan], key=lambda x: x['desa'])
        
        for desa_data in desa_for_kecamatan:
            display_text = f"{desa_data['desa']}"
            list_item = QListWidgetItem(display_text)
            list_item.setData(Qt.UserRole, desa_data['layer_mv']) # Store layer_mv in UserRole
            self.desa_list_widget.addItem(list_item)

        self.label_desa_list.show()
        self.desa_list_widget.show()

    def _filter_kecamatan_list(self, text):
        """Memfilter daftar kecamatan berdasarkan teks pencarian."""
        for i in range(self.kecamatan_list_widget.count()):
            item = self.kecamatan_list_widget.item(i)
            if text.lower() in item.text().lower():
                item.setHidden(False)
            else:
                item.setHidden(True)
        # Sembunyikan daftar desa jika filter kecamatan berubah
        self.label_desa_list.hide()
        self.desa_list_widget.hide()
        self.desa_list_widget.clear()

    def _load_selected_layer(self):
        """Memuat layer yang dipilih dari list widget desa ke QGIS."""
        selected_item = self.desa_list_widget.currentItem()
        if not selected_item:
            QMessageBox.warning(self, "Peringatan", "Pilih desa yang ingin dimuat layernya.")
            return

        selected_layer_mv = selected_item.data(Qt.UserRole)
        display_name = selected_item.text() # Nama desa untuk ditampilkan di QGIS

        # Asumsi semua layer yang dimuat dari sini adalah PostGIS vector layers
        db_config = self.config_manager.config['postgis']
        # Gunakan selected_layer_mv sebagai nama tabel
        uri = (
            f"postgres://{db_config['user']}:{db_config['password']}@"
            f"{db_config['host']}:{db_config['port']}"
            f"?sslmode=prefer&dbname={db_config['database']}"
            f"&schema={self.config_manager.config['layers']['pbb_mv']['schema']}&table={selected_layer_mv}"
            f"&geometry_column={self.config_manager.config['layers']['pbb_mv']['geometry_column']}&key={self.config_manager.config['layers']['pbb_mv']['primary_key']}"
        )

        layer = QgsVectorLayer(uri, display_name, "postgres")

        if not layer.isValid():
            QMessageBox.critical(self, "Layer Error", f"Gagal memuat layer: {display_name}. Periksa konfigurasi dan koneksi database.")
            return

        QgsProject.instance().addMapLayer(layer)
        self.iface.messageBar().pushMessage("Info", f"Layer '{display_name}' berhasil dimuat.", level=Qgis.Info, duration=3)

    def load_basemap_raster(self):
        """Memuat citra satelit (basemap) dari path yang dikonfigurasi."""
        raster_path = self.config_manager.config["paths"]["raster_basemap"]
        if not os.path.exists(raster_path):
            QMessageBox.critical(self, "Error Basemap", f"File citra satelit tidak ditemukan: {raster_path}")
            return

        # Periksa apakah layer sudah ada di proyek
        for layer in QgsProject.instance().mapLayers().values():
            if layer.source() == raster_path:
                QMessageBox.information(self, "Info", "Citra satelit sudah dimuat.")
                return

        layer = QgsRasterLayer(raster_path, "Citra Satelit Basemap")
        if not layer.isValid():
            QMessageBox.critical(self, "Error Basemap", f"Gagal memuat citra satelit dari: {raster_path}")
            return

        QgsProject.instance().addMapLayer(layer)
        self.iface.messageBar().pushMessage("Info", "Citra satelit berhasil dimuat.", level=Qgis.Info, duration=3)