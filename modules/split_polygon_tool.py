"""
SplitPolygonTool — Map tool for drawing a split line through a selected polygon.

User must first select a polygon, then activate this tool. The user draws
a line that crosses the polygon. On right-click, the polygon is split into
two or more parts via PostGIS ST_Split.
"""

from qgis.gui import QgsMapToolCapture
from qgis.core import (
    QgsWkbTypes, QgsGeometry, QgsPointXY, Qgis, QgsVectorLayer
)
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import QInputDialog, QMessageBox, QDialog, QVBoxLayout, QLabel, QLineEdit, QDialogButtonBox, QFormLayout


class SplitDnopDialog(QDialog):
    """Dialog to ask the user for new DNOPs for each split part."""

    def __init__(self, num_parts, original_dnop, parent=None):
        super().__init__(parent)
        self.setWindowTitle("DNOP untuk Bagian Split")
        self.setMinimumWidth(350)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(
            f"Polygon {original_dnop} akan dipecah menjadi {num_parts} bagian.\n"
            "Masukkan DNOP baru untuk setiap bagian:"
        ))

        form = QFormLayout()
        self.dnop_inputs = []
        for i in range(num_parts):
            line_edit = QLineEdit()
            line_edit.setPlaceholderText(f"DNOP bagian {i + 1}")
            form.addRow(f"Bagian {i + 1}:", line_edit)
            self.dnop_inputs.append(line_edit)
        layout.addLayout(form)

        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

    def get_dnops(self):
        return [inp.text().strip() for inp in self.dnop_inputs]


class SplitPolygonTool(QgsMapToolCapture):
    """Map tool that draws a split line and splits the selected polygon."""

    def __init__(self, canvas, iface, spatial_editing_manager, cadDockWidget=None):
        super().__init__(
            canvas,
            cadDockWidget,
            QgsMapToolCapture.CaptureLine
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
            if len(self._points) < 2:
                self.iface.messageBar().pushMessage(
                    "Peringatan",
                    "Garis pemotong membutuhkan minimal 2 titik.",
                    level=Qgis.Warning, duration=3
                )
                return
            self._finish_split()

    def _finish_split(self):
        """Complete the split line and execute split operation."""
        layer = self.iface.activeLayer()
        if not layer or not isinstance(layer, QgsVectorLayer):
            self.iface.messageBar().pushMessage(
                "Peringatan", "Pilih layer vektor aktif.",
                level=Qgis.Warning, duration=3
            )
            self._reset()
            return

        selected = layer.selectedFeatures()
        if not selected:
            self.iface.messageBar().pushMessage(
                "Peringatan", "Pilih polygon yang akan di-split terlebih dahulu.",
                level=Qgis.Warning, duration=3
            )
            self._reset()
            return

        if len(selected) > 1:
            self.iface.messageBar().pushMessage(
                "Peringatan", "Pilih hanya satu polygon untuk di-split.",
                level=Qgis.Warning, duration=3
            )
            self._reset()
            return

        feature = selected[0]
        pk_field = self.spatial_mgr.pk
        dnop = feature[pk_field]

        # Build the split line WKT
        line_geom = QgsGeometry.fromPolylineXY(self._points)
        split_line_wkt = line_geom.asWkt()

        # We need to determine how many parts the split will produce.
        # Let the spatial manager do the split; first we need to ask for
        # a preview of how many parts result.
        # Since we can't know in advance without asking the DB, we'll do
        # a preliminary query via the spatial manager.
        conn = self.spatial_mgr._get_conn()
        if not conn:
            self._reset()
            return

        try:
            cur = conn.cursor()
            fq_table = self.spatial_mgr.fq_table
            geom_col = self.spatial_mgr.geom_col
            srid = self.spatial_mgr.srid

            cur.execute(
                f"SELECT ST_AsText((ST_Dump(ST_Split("
                f"  {geom_col}, ST_GeomFromText(%s, %s)"
                f"))).geom) "
                f"FROM {fq_table} WHERE {pk_field} = %s",
                (split_line_wkt, srid, dnop)
            )
            parts = cur.fetchall()
            num_parts = len(parts)
        except Exception as e:
            self.iface.messageBar().pushMessage(
                "Error", f"Gagal preview split: {e}",
                level=Qgis.Critical, duration=5
            )
            self._reset()
            return
        finally:
            conn.close()

        if num_parts < 2:
            self.iface.messageBar().pushMessage(
                "Peringatan",
                "Garis pemotong tidak membelah polygon. Pastikan garis melewati polygon dari sisi ke sisi.",
                level=Qgis.Warning, duration=5
            )
            self._reset()
            return

        # Ask user for new DNOPs
        dlg = SplitDnopDialog(num_parts, dnop, self.iface.mainWindow())
        if dlg.exec_() != QDialog.Accepted:
            self._reset()
            return

        new_dnops = dlg.get_dnops()

        # Validate all DNOPs are filled
        if any(not d for d in new_dnops):
            self.iface.messageBar().pushMessage(
                "Peringatan", "Semua DNOP harus diisi.",
                level=Qgis.Warning, duration=3
            )
            self._reset()
            return

        # Execute the split
        success = self.spatial_mgr.split_polygon(
            dnop=dnop,
            split_line_wkt=split_line_wkt,
            new_dnops=new_dnops,
            username=getattr(self, 'logged_in_username', None)
        )

        if success:
            self.spatial_mgr.refresh_layer_and_cache(layer)

        self._reset()

    def _reset(self):
        """Clear collected points and rubber band."""
        self._points = []
        self.stopCapturing()

    def deactivate(self):
        """Clean up when tool is deactivated."""
        self._reset()
        super().deactivate()
