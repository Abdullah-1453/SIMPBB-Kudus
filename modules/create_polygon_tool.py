"""
CreatePolygonTool — Map tool for drawing new polygons on the canvas.

Uses QgsMapToolCapture to collect vertices. On completion (right-click),
prompts for DNOP and inserts into the base table via SpatialEditingManager.
"""

from qgis.gui import QgsMapToolCapture, QgsMapMouseEvent
from qgis.core import (
    QgsWkbTypes, QgsGeometry, QgsPointXY, Qgis, QgsProject
)
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import QInputDialog, QMessageBox


class CreatePolygonTool(QgsMapToolCapture):
    """Map tool that lets the user draw a polygon and create it in the DB."""

    def __init__(self, canvas, iface, spatial_editing_manager, cadDockWidget=None):
        super().__init__(
            canvas,
            cadDockWidget,
            QgsMapToolCapture.CapturePolygon
        )
        self.iface = iface
        self.spatial_mgr = spatial_editing_manager
        self._points = []

    def cadCanvasReleaseEvent(self, e):
        """Handle canvas click events."""
        if e.button() == Qt.LeftButton:
            point = self.toMapCoordinates(e.pos())
            self._points.append(QgsPointXY(point))
            self.addVertex(point)

        elif e.button() == Qt.RightButton:
            if len(self._points) < 3:
                self.iface.messageBar().pushMessage(
                    "Peringatan",
                    "Polygon membutuhkan minimal 3 titik.",
                    level=Qgis.Warning, duration=3
                )
                return

            self._finish_polygon()

    def _finish_polygon(self):
        """Complete drawing, validate, and insert the polygon."""
        # Close the polygon
        self._points.append(self._points[0])
        geom = QgsGeometry.fromPolygonXY([self._points])
        wkt = geom.asWkt()

        # Ask for DNOP
        dnop, ok = QInputDialog.getText(
            self.iface.mainWindow(),
            "DNOP Baru",
            "Masukkan DNOP untuk polygon baru:"
        )

        if not ok or not dnop.strip():
            self._reset()
            return

        dnop = dnop.strip()

        # Confirm creation
        reply = QMessageBox.question(
            self.iface.mainWindow(),
            "Konfirmasi Buat Polygon",
            f"Buat polygon baru dengan DNOP: {dnop}?",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            # Get active layer for refresh
            layer = self.iface.activeLayer()

            success = self.spatial_mgr.create_polygon(
                dnop=dnop,
                wkt_geom=wkt,
                username=self._get_username()
            )

            if success and layer:
                self.spatial_mgr.refresh_layer_and_cache(layer)

        self._reset()

    def _reset(self):
        """Clear collected points and rubber band."""
        self._points = []
        self.stopCapturing()

    def _get_username(self):
        """Get logged-in username from parent plugin."""
        # Walk up to find the main plugin instance
        parent = self.iface.mainWindow()
        # The username will be set by the main plugin when activating this tool
        return getattr(self, 'logged_in_username', None)

    def deactivate(self):
        """Clean up when tool is deactivated."""
        self._reset()
        super().deactivate()
