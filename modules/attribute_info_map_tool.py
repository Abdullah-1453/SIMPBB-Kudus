from qgis.gui import QgsMapToolIdentifyFeature
from qgis.core import QgsVectorLayer, Qgis
from qgis.PyQt.QtCore import Qt
from .attribute_info_dockwidget import AttributeInfoDockWidget

class AttributeInfoMapTool(QgsMapToolIdentifyFeature):
    def __init__(self, canvas, iface, attribute_info_dockwidget):
        super().__init__(canvas)
        self.iface = iface
        self.canvas = canvas
        self.attribute_info_dockwidget = attribute_info_dockwidget

    def canvasReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            # Dapatkan layer aktif
            layer = self.iface.activeLayer()

            if not layer or not isinstance(layer, QgsVectorLayer):
                self.iface.messageBar().pushMessage("Peringatan", "Pilih layer vektor aktif terlebih dahulu.", level=Qgis.Warning, duration=3)
                return

            # Identifikasi fitur di lokasi klik
            # Menggunakan QgsMapToolIdentifyFeature.identify() untuk mendapatkan hasil identifikasi
            results = self.identify(event.x(), event.y(), [layer], QgsMapToolIdentifyFeature.TopDownStopAtFirst)

            if results:
                # Ambil fitur pertama yang teridentifikasi
                identified_feature = results[0].mFeature
                
                # Hapus seleksi yang ada di layer
                layer.removeSelection()
                
                # Pilih fitur yang baru teridentifikasi
                layer.select(identified_feature.id())

                # Tampilkan dialog informasi atribut
                self.attribute_info_dockwidget.update_attributes(identified_feature, layer)
                self.attribute_info_dockwidget.show()
            else:
                self.iface.messageBar().pushMessage("Info", "Tidak ada fitur yang teridentifikasi di lokasi ini.", level=Qgis.Info, duration=2)