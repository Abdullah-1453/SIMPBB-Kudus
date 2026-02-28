"""
SwapAttributesTool — Map tool for swapping attributes between two features.

User clicks two features sequentially. After the second click, a confirmation
dialog appears. On confirm, all non-geometry, non-PK attributes are swapped
between the two features.
"""

from qgis.gui import QgsMapToolIdentifyFeature
from qgis.core import QgsVectorLayer, Qgis
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import QMessageBox


class SwapAttributesTool(QgsMapToolIdentifyFeature):
    """Map tool that selects two features and swaps their attributes."""

    def __init__(self, canvas, iface, spatial_editing_manager):
        super().__init__(canvas)
        self.iface = iface
        self.spatial_mgr = spatial_editing_manager
        self._first_feature = None
        self._first_dnop = None

    def canvasReleaseEvent(self, event):
        """Handle click events — first click selects A, second selects B."""
        if event.button() != Qt.LeftButton:
            return

        layer = self.iface.activeLayer()
        if not layer or not isinstance(layer, QgsVectorLayer):
            self.iface.messageBar().pushMessage(
                "Peringatan", "Pilih layer vektor aktif terlebih dahulu.",
                level=Qgis.Warning, duration=3
            )
            return

        pk_field = self.spatial_mgr.pk

        # Identify feature at click location
        results = self.identify(
            event.x(), event.y(), [layer],
            QgsMapToolIdentifyFeature.TopDownStopAtFirst
        )

        if not results:
            self.iface.messageBar().pushMessage(
                "Info", "Tidak ada fitur di lokasi ini.",
                level=Qgis.Info, duration=2
            )
            return

        feature = results[0].mFeature
        dnop = feature[pk_field]

        if self._first_feature is None:
            # First click — store feature A
            self._first_feature = feature
            self._first_dnop = dnop
            layer.removeSelection()
            layer.select(feature.id())
            self.iface.messageBar().pushMessage(
                "Swap Atribut",
                f"Fitur A dipilih: {pk_field}={dnop}. Klik fitur kedua untuk menukar atribut.",
                level=Qgis.Info, duration=5
            )
        else:
            # Second click — confirm and swap
            if dnop == self._first_dnop:
                self.iface.messageBar().pushMessage(
                    "Peringatan", "Pilih fitur yang berbeda.",
                    level=Qgis.Warning, duration=3
                )
                return

            # Highlight second feature
            layer.select(feature.id())

            reply = QMessageBox.question(
                self.iface.mainWindow(),
                "Konfirmasi Swap Atribut",
                f"Tukar semua atribut antara:\n"
                f"  Fitur A: {pk_field}={self._first_dnop}\n"
                f"  Fitur B: {pk_field}={dnop}\n\n"
                f"Geometri tidak akan berubah, hanya atribut yang ditukar.\n"
                f"Lanjutkan?",
                QMessageBox.Yes | QMessageBox.No
            )

            if reply == QMessageBox.Yes:
                success = self.spatial_mgr.swap_attributes(
                    dnop_a=self._first_dnop,
                    dnop_b=dnop,
                    username=getattr(self, 'logged_in_username', None)
                )
                if success:
                    self.spatial_mgr.refresh_layer_and_cache(layer)

            # Reset state
            self._first_feature = None
            self._first_dnop = None
            layer.removeSelection()

    def deactivate(self):
        """Clean up when tool is deactivated."""
        self._first_feature = None
        self._first_dnop = None
        super().deactivate()
