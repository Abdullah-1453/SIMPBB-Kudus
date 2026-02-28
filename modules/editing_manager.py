from qgis.core import QgsVectorLayer, QgsProject, Qgis
from qgis.PyQt.QtWidgets import QMessageBox

from .db_utils import get_postgis_connection, clear_geoserver_cache # Import ini akan digunakan di simpbb_kudus.py
from . import activity_logger

class EditingManager:
    def __init__(self, iface, config_manager):
        self.iface = iface
        self.config_manager = config_manager

    def start_editing(self, layer):
        if not isinstance(layer, QgsVectorLayer):
            self.iface.messageBar().pushMessage("Peringatan", "Layer yang dipilih bukan layer vektor.", level=Qgis.Warning, duration=3)
            return False

        if not layer.isEditable():
            layer.startEditing()
            self.iface.messageBar().pushMessage("Info", f"Memulai sesi edit pada layer: {layer.name()}.", level=Qgis.Info, duration=3)
        else:
            self.iface.messageBar().pushMessage("Info", f"Layer: {layer.name()} sudah dalam mode edit.", level=Qgis.Info, duration=3)
        return True

    def apply_and_commit_changes(self, layer, feature, updated_attributes, username):
        if not layer.isEditable():
            self.iface.messageBar().pushMessage("Error", "Layer tidak dalam mode edit.", level=Qgis.Critical, duration=3)
            return False

        try:
            # Perbarui atribut fitur
            for field_name, value in updated_attributes.items():
                feature[field_name] = value
            
            # Perbarui fitur di layer
            layer.updateFeature(feature)

            # Commit perubahan
            if layer.commitChanges():
                self.iface.messageBar().pushMessage("Sukses", f"Perubahan pada layer {layer.name()} berhasil disimpan.", level=Qgis.Success, duration=3)
                activity_logger.log_activity("FEATURE_EDITED", username, f"Edited feature ID: {feature.id()} on layer: {layer.name()}")
                return True
            else:
                self.iface.messageBar().pushMessage("Error", f"Gagal menyimpan perubahan pada layer {layer.name()}: {layer.commitErrors()[0].message()}", level=Qgis.Critical, duration=5)
                layer.rollBack()
                return False
        except Exception as e:
            self.iface.messageBar().pushMessage("Error", f"Terjadi kesalahan saat menerapkan perubahan: {e}", level=Qgis.Critical, duration=5)
            layer.rollBack()
            return False

    def rollback_changes(self, layer):
        if layer.isEditable():
            layer.rollBack()
            self.iface.messageBar().pushMessage("Info", f"Perubahan pada layer {layer.name()} dibatalkan.", level=Qgis.Info, duration=3)
        return True