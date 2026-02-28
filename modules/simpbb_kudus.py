import os
from functools import partial

from qgis.PyQt.QtCore import QCoreApplication, QEvent, Qt, QObject
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QAction, QDialog, QDockWidget, QMenuBar, QToolBar
from qgis.core import QgsProject, QgsVectorLayer, Qgis, QgsSettings

from .admin_dialog import AdminDialog
from . import activity_logger
from . import user_manager

from .config_manager import ConfigManager
from .editing_manager import EditingManager
from .editing_dialog import EditingDialog
from .simpbb_kudus_dialog import SimpbbKudusDialog
from .simpbb_kudus_dockwidget import SimpbbKudusDockWidget
from .layer_selection_dockwidget import LayerSelectionDockWidget
from .attribute_info_map_tool import AttributeInfoMapTool
from .attribute_info_dockwidget import AttributeInfoDockWidget
from .spatial_editing_manager import SpatialEditingManager
from .create_polygon_tool import CreatePolygonTool
from .split_polygon_tool import SplitPolygonTool
from .swap_attributes_tool import SwapAttributesTool


class SimpbbKudus(QObject):
    """QGIS Plugin Implementation."""

    _TOOLBARS_TO_SHOW = ["SimpbbKudusBar", "SimpbbEditingBar"]
    _EDITING_TOOLBARS = ["mAdvancedDigitizeToolBar", "mSelectionToolBar", "mMapNavToolBar", "mDigitizeToolBar"]
    _DOCK_WIDGETS_TO_SHOW_LOGGED_IN = ["Layers"]
    _DOCK_WIDGETS_TO_SHOW_LOGGED_OUT = ["Browser", "Layers"]

    def __init__(self, iface):
        super().__init__()
        self.iface = iface
        self.plugin_dir = os.path.dirname(os.path.dirname(__file__))
        
        self.actions = []
        self.menu = self.tr("&SIMPBB-Kudus")
        self.toolbar = self.iface.addToolBar("SimpbbKudusBar")
        self.toolbar.setObjectName("SimpbbKudusBar")

        self.editing_toolbar = self.iface.addToolBar("SimpbbEditingBar")
        self.editing_toolbar.setObjectName("SimpbbEditingBar")

        
        self.user_role = None
        self.logged_in_username = None
        self.connected_layers = {}
        self._is_logged_in = False
        self.dockwidget = None
        self.attribute_info_tool = None # Inisialisasi attribute_info_tool
        self.previous_map_tool = None # Inisialisasi previous_map_tool

        # Inisialisasi AttributeInfoDockWidget
        self.attribute_info_dockwidget = AttributeInfoDockWidget(self.iface)
        self.iface.addDockWidget(Qt.RightDockWidgetArea, self.attribute_info_dockwidget)
        self.attribute_info_dockwidget.hide()

        self.config_manager = ConfigManager(self.plugin_dir)
        self.editing_manager = EditingManager(self.iface, self.config_manager)
        self.spatial_editing_manager = SpatialEditingManager(self.iface, self.config_manager)

        # Map tool references
        self.create_polygon_tool = None
        self.split_polygon_tool = None
        self.swap_attributes_tool = None

    def tr(self, message):
        return QCoreApplication.translate("SimpbbKudus", message)

    def add_action(
        self,
        icon_path,
        text,
        callback,
        enabled_flag=True,
        add_to_menu=True,
        add_to_toolbar=True,
        status_tip=None,
        whats_this=None,
        parent=None,
    ):
        icon = QIcon(icon_path)
        action = QAction(icon, text, parent)
        action.triggered.connect(callback)
        action.setEnabled(enabled_flag)

        if status_tip:
            action.setStatusTip(status_tip)
        if whats_this:
            action.setWhatsThis(whats_this)
        if add_to_toolbar:
            self.toolbar.addAction(action)
        if add_to_menu:
            self.iface.addPluginToMenu(self.menu, action)

        self.actions.append(action)
        return action

    def initGui(self):
        icon_path = os.path.join(self.plugin_dir, 'assets', 'icons', 'icon.png')
        self.main_action = self.add_action(
            icon_path,
            text=self.tr("Buka SIMPBB-Kudus"),
            callback=self.run,
            parent=self.iface.mainWindow(),
        )

        self.user_management_action = self.add_action(
            os.path.join(self.plugin_dir, 'assets', 'icons', 'manage_user.png'),
            text=self.tr("Manajemen Pengguna"),
            callback=self.show_user_management_dialog,
            parent=self.iface.mainWindow(),
            add_to_toolbar=True,
            enabled_flag=False
        )
        
        self.logout_action = self.add_action(
            os.path.join(self.plugin_dir, 'assets', 'icons', 'icons_logout.png'), # Placeholder icon
            text=self.tr("Logout"),
            callback=self.logout,
            parent=self.iface.mainWindow(),
            add_to_toolbar=True,
            enabled_flag=False
        )

        # Add action for Layer Manager
        self.layer_manager_action = self.add_action(
            os.path.join(self.plugin_dir, 'assets', 'icons', 'layer_manager_icon.png'), # You'll need to create this icon
            text=self.tr("Manajer Layer PBB-P2"),
            callback=self.show_layer_selection_dockwidget,
            parent=self.iface.mainWindow(),
            add_to_toolbar=True,
            enabled_flag=False # Initially disabled
        )

        # Initialize LayerSelectionDockWidget here but keep it hidden
        self.layer_selection_dockwidget = LayerSelectionDockWidget(self.iface, self.plugin_dir, self.iface.mainWindow())
        self.iface.addDockWidget(Qt.RightDockWidgetArea, self.layer_selection_dockwidget)
        self.layer_selection_dockwidget.hide()

        self.check_remember_me()

        # Add editing actions
        self.start_editing_action = self.add_action(
            os.path.join(self.plugin_dir, 'assets', 'icons', 'edit.png'),
            text=self.tr("Mulai Edit"),
            callback=self.start_editing,
            parent=self.iface.mainWindow(),
            add_to_toolbar=False,
            enabled_flag=False
        )
        self.editing_toolbar.addAction(self.start_editing_action)

        self.stop_editing_action = self.add_action(
            os.path.join(self.plugin_dir, 'assets', 'icons', 'icons_logout.png'), # Placeholder icon
            text=self.tr("Hentikan Edit"),
            callback=self.stop_editing,
            parent=self.iface.mainWindow(),
            add_to_toolbar=False,
            enabled_flag=False
        )
        self.editing_toolbar.addAction(self.stop_editing_action)
        self.stop_editing_action.setVisible(False)

        # Add action for editing feature attributes
        self.edit_feature_action = self.add_action(
            os.path.join(self.plugin_dir, 'assets', 'icons', 'edit_table.png'),
            text=self.tr("Edit Atribut Fitur"),
            callback=self.show_editing_dialog,
            parent=self.iface.mainWindow(),
            add_to_toolbar=False, # Will be added to the new toolbar
            enabled_flag=False # Initially disabled
        )
        self.editing_toolbar.addAction(self.edit_feature_action)

        # Add action for editing table
        self.editing_table_action = self.add_action(
            os.path.join(self.plugin_dir, 'assets', 'icons', 'editing_table.png'),
            text=self.tr("Editing Tabel"),
            callback=self.editing_table,
            parent=self.iface.mainWindow(),
            add_to_toolbar=False,
            enabled_flag=False
        )
        self.editing_toolbar.addAction(self.editing_table_action)

        # Add action for split polygon
        self.split_polygon_action = self.add_action(
            os.path.join(self.plugin_dir, 'assets', 'icons', 'split_polygon.png'),
            text=self.tr("Split Polygon"),
            callback=self.split_polygon,
            parent=self.iface.mainWindow(),
            add_to_toolbar=False,
            enabled_flag=False
        )
        self.editing_toolbar.addAction(self.split_polygon_action)

        # Add action for merge polygon
        self.merge_polygon_action = self.add_action(
            os.path.join(self.plugin_dir, 'assets', 'icons', 'merge_polygon.png'),
            text=self.tr("Merge Polygon"),
            callback=self.merge_polygon,
            parent=self.iface.mainWindow(),
            add_to_toolbar=False,
            enabled_flag=False
        )
        self.editing_toolbar.addAction(self.merge_polygon_action)

        # Add action for save editing
        self.save_editing_action = self.add_action(
            os.path.join(self.plugin_dir, 'assets', 'icons', 'save_editing.png'),
            text=self.tr("Simpan Perubahan"),
            callback=self.save_editing,
            parent=self.iface.mainWindow(),
            add_to_toolbar=False,
            enabled_flag=False
        )
        self.editing_toolbar.addAction(self.save_editing_action)

        # Add action for creating new polygon
        self.create_polygon_action = self.add_action(
            os.path.join(self.plugin_dir, 'assets', 'icons', 'edit.png'),
            text=self.tr("Buat Polygon Baru"),
            callback=self.activate_create_polygon_tool,
            parent=self.iface.mainWindow(),
            add_to_toolbar=False,
            enabled_flag=False
        )
        self.editing_toolbar.addAction(self.create_polygon_action)

        # Add action for swap attributes
        self.swap_attributes_action = self.add_action(
            os.path.join(self.plugin_dir, 'assets', 'icons', 'edit_table.png'),
            text=self.tr("Swap Atribut"),
            callback=self.activate_swap_attributes_tool,
            parent=self.iface.mainWindow(),
            add_to_toolbar=False,
            enabled_flag=False
        )
        self.editing_toolbar.addAction(self.swap_attributes_action)

        # Add action for delete polygon
        self.delete_polygon_action = self.add_action(
            os.path.join(self.plugin_dir, 'assets', 'icons', 'icons_logout.png'),
            text=self.tr("Hapus Polygon"),
            callback=self.delete_polygon,
            parent=self.iface.mainWindow(),
            add_to_toolbar=False,
            enabled_flag=False
        )
        self.editing_toolbar.addAction(self.delete_polygon_action)

        # Add action for Attribute Info Tool
        self.attribute_info_action = self.add_action(
            os.path.join(self.plugin_dir, 'assets', 'icons', 'info.png'),
            text=self.tr("Informasi Atribut"),
            callback=self.activate_attribute_info_tool,
            parent=self.iface.mainWindow(),
            add_to_toolbar=True,
            enabled_flag=False
        )

    def start_editing(self):
        layer = self.iface.activeLayer()
        if self.editing_manager.start_editing(layer):
            for toolbar_name in self._EDITING_TOOLBARS:
                toolbar = self.iface.mainWindow().findChild(QToolBar, toolbar_name)
                if toolbar:
                    toolbar.setVisible(True)
            
            self.start_editing_action.setVisible(False)
            self.stop_editing_action.setVisible(True)

    def stop_editing(self):
        layer = self.iface.activeLayer()
        if layer and self.editing_manager.stop_editing(layer.name()):
            for toolbar_name in self._EDITING_TOOLBARS:
                toolbar = self.iface.mainWindow().findChild(QToolBar, toolbar_name)
                if toolbar:
                    toolbar.setVisible(False)

            self.start_editing_action.setVisible(True)
            self.stop_editing_action.setVisible(False)

    def run(self):
        if self._is_logged_in:
            self.iface.messageBar().pushMessage("Info", "Anda sudah login.", level=Qgis.Info, duration=3)
            return

        if not self.dockwidget:
            self.dockwidget = QDockWidget(self.tr("SIMPBB-Kudus"), self.iface.mainWindow())
            self.dockwidget.setWidget(SimpbbKudusDockWidget(self.iface))
            self.dockwidget.widget().start_button.clicked.connect(self.show_login_dialog)
            self.dockwidget.setAllowedAreas(Qt.RightDockWidgetArea)
            self.iface.addDockWidget(Qt.RightDockWidgetArea, self.dockwidget)
        
        self.dockwidget.show()

    def show_login_dialog(self):
        if self.dockwidget:
            self.dockwidget.hide()
        
        login_dialog = SimpbbKudusDialog()
        if login_dialog.exec_() == QDialog.Accepted:
            self.user_role = login_dialog.user_role
            self.logged_in_username = login_dialog.username_input.text()
            self.login_succeeded()
        elif self.dockwidget:
            self.dockwidget.show()

    def login_succeeded(self):
        self._is_logged_in = True
        self.iface.messageBar().pushMessage("Sukses", f"Selamat datang, {self.logged_in_username}!", level=Qgis.Success, duration=3)
        
        # Remove all layers from the project
        QgsProject.instance().removeAllMapLayers()

        self._setup_restricted_ui()
        self._connect_project_signals()
        self.logout_action.setEnabled(True)
        self.main_action.setEnabled(False)
        self.layer_manager_action.setEnabled(True)
        self.start_editing_action.setEnabled(True)
        self.edit_feature_action.setEnabled(True)
        self.editing_table_action.setEnabled(True)
        self.split_polygon_action.setEnabled(True)
        self.merge_polygon_action.setEnabled(True)
        self.save_editing_action.setEnabled(True)
        self.create_polygon_action.setEnabled(True)
        self.swap_attributes_action.setEnabled(True)
        self.delete_polygon_action.setEnabled(True)
        self.attribute_info_action.setEnabled(True)
        self.layer_selection_dockwidget.show()
        if self.dockwidget:
            self.dockwidget.hide()

    def logout(self):
        if not self._is_logged_in:
            return
        
        QgsProject.instance().removeAllMapLayers() # Menghapus semua layer aktif
        user_manager.clear_remember_token(self.logged_in_username)
        QgsSettings().remove("simpbb_kudus/remember_token")
        
        self._restore_qgis_ui()
        self._is_logged_in = False
        self.logged_in_username = None
        self.user_role = None
        self.logout_action.setEnabled(False)
        self.user_management_action.setEnabled(False)
        self.main_action.setEnabled(True)
        self.layer_manager_action.setEnabled(False)
        self.start_editing_action.setEnabled(False)
        self.stop_editing_action.setVisible(False)
        self.edit_feature_action.setEnabled(False)
        self.editing_table_action.setEnabled(False)
        self.split_polygon_action.setEnabled(False)
        self.merge_polygon_action.setEnabled(False)
        self.save_editing_action.setEnabled(False)
        self.create_polygon_action.setEnabled(False)
        self.swap_attributes_action.setEnabled(False)
        self.delete_polygon_action.setEnabled(False)
        self.attribute_info_action.setEnabled(False)
        self.layer_selection_dockwidget.hide()
        if self.dockwidget:
            self.dockwidget.show()

    def check_remember_me(self):
        s = QgsSettings()
        token = s.value("simpbb_kudus/remember_token", None)
        if token:
            user_data = user_manager.verify_remember_token(token)
            if user_data:
                self.logged_in_username, self.user_role = user_data
                self.login_succeeded()

    def show_user_management_dialog(self):
        admin_dialog = AdminDialog(self.iface.mainWindow())
        admin_dialog.exec_()

    def show_editing_dialog(self):
        layer = self.iface.activeLayer()
        if not layer or not isinstance(layer, QgsVectorLayer):
            self.iface.messageBar().pushMessage("Peringatan", "Pilih layer vektor aktif untuk mengedit atribut.", level=Qgis.Warning, duration=3)
            return

        selected_features = layer.selectedFeatures()
        if not selected_features:
            self.iface.messageBar().pushMessage("Peringatan", "Pilih setidaknya satu fitur untuk diedit.", level=Qgis.Warning, duration=3)
            return

        if len(selected_features) > 1:
            self.iface.messageBar().pushMessage("Peringatan", "Hanya satu fitur yang dapat diedit pada satu waktu.", level=Qgis.Warning, duration=3)
            return

        feature = selected_features[0]
        feature_id = feature.id()

        # Pastikan pengguna sudah login
        if not self._is_logged_in or not self.logged_in_username:
            self.iface.messageBar().pushMessage("Error", "Anda harus login untuk mengedit data.", level=Qgis.Critical, duration=3)
            return

        editing_dialog = EditingDialog(feature, layer, self.iface.mainWindow())
        if editing_dialog.exec_() == QDialog.Accepted:
            updated_attributes = editing_dialog.get_updated_attributes()
            if self.editing_manager.apply_and_commit_changes(layer, feature, updated_attributes, self.logged_in_username):
                self.iface.mapCanvas().refreshAllLayers()
            else:
                self.iface.messageBar().pushMessage("Error", "Gagal menyimpan perubahan atribut.", level=Qgis.Critical, duration=5)

    def show_layer_selection_dockwidget(self):
        if self.layer_selection_dockwidget.isVisible():
            self.layer_selection_dockwidget.hide()
        else:
            self.layer_selection_dockwidget.show()

    def activate_attribute_info_tool(self):
        if self.iface.mapCanvas().mapTool() == self.attribute_info_tool:
            self.iface.mapCanvas().setMapTool(self.previous_map_tool)
            self.attribute_info_tool = None
            self.previous_map_tool = None
            self.attribute_info_dockwidget.hide() # Sembunyikan dockwidget informasi atribut
        else:
            self.previous_map_tool = self.iface.mapCanvas().mapTool()
            self.attribute_info_tool = AttributeInfoMapTool(self.iface.mapCanvas(), self.iface, self.attribute_info_dockwidget)
            self.iface.mapCanvas().setMapTool(self.attribute_info_tool)

    def editing_table(self):
        """Open the attribute table for the active layer."""
        layer = self.iface.activeLayer()
        if layer and isinstance(layer, QgsVectorLayer):
            self.iface.showAttributeTable(layer)
        else:
            self.iface.messageBar().pushMessage(
                "Peringatan", "Pilih layer vektor aktif.",
                level=Qgis.Warning, duration=3
            )

    def split_polygon(self):
        """Activate the split polygon map tool."""
        layer = self.iface.activeLayer()
        if not layer or not isinstance(layer, QgsVectorLayer):
            self.iface.messageBar().pushMessage(
                "Peringatan", "Pilih layer vektor aktif terlebih dahulu.",
                level=Qgis.Warning, duration=3
            )
            return

        if not layer.selectedFeatures():
            self.iface.messageBar().pushMessage(
                "Peringatan", "Pilih polygon yang akan di-split terlebih dahulu.",
                level=Qgis.Warning, duration=3
            )
            return

        self.split_polygon_tool = SplitPolygonTool(
            self.iface.mapCanvas(), self.iface, self.spatial_editing_manager
        )
        self.split_polygon_tool.logged_in_username = self.logged_in_username
        self.iface.mapCanvas().setMapTool(self.split_polygon_tool)
        self.iface.messageBar().pushMessage(
            "Split Polygon",
            "Gambar garis pemotong melalui polygon. Klik kanan untuk selesai.",
            level=Qgis.Info, duration=5
        )

    def merge_polygon(self):
        """Merge selected polygons into one."""
        layer = self.iface.activeLayer()
        if not layer or not isinstance(layer, QgsVectorLayer):
            self.iface.messageBar().pushMessage(
                "Peringatan", "Pilih layer vektor aktif.",
                level=Qgis.Warning, duration=3
            )
            return

        selected = layer.selectedFeatures()
        if len(selected) < 2:
            self.iface.messageBar().pushMessage(
                "Peringatan", "Pilih minimal 2 polygon untuk merge.",
                level=Qgis.Warning, duration=3
            )
            return

        from qgis.PyQt.QtWidgets import QInputDialog

        pk_field = self.spatial_editing_manager.pk
        dnop_list = [str(f[pk_field]) for f in selected]

        # Ask which DNOP to keep
        keep_dnop, ok = QInputDialog.getItem(
            self.iface.mainWindow(),
            "Merge Polygon",
            f"Pilih DNOP yang akan dipertahankan (atribut dari DNOP ini yang dipakai):",
            dnop_list,
            0, False
        )

        if not ok:
            return

        from qgis.PyQt.QtWidgets import QMessageBox
        reply = QMessageBox.question(
            self.iface.mainWindow(),
            "Konfirmasi Merge",
            f"Merge {len(dnop_list)} polygon:\n{', '.join(dnop_list)}\n\n"
            f"DNOP yang dipertahankan: {keep_dnop}\n"
            f"DNOP yang akan dihapus: {', '.join(d for d in dnop_list if d != keep_dnop)}\n\n"
            f"Lanjutkan?",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply != QMessageBox.Yes:
            return

        success = self.spatial_editing_manager.merge_polygons(
            dnop_list=dnop_list,
            keep_dnop=keep_dnop,
            username=self.logged_in_username
        )

        if success:
            self.spatial_editing_manager.refresh_layer_and_cache(layer)

    def save_editing(self):
        """Save vertex edits from QGIS buffer to the database."""
        layer = self.iface.activeLayer()
        if not layer or not isinstance(layer, QgsVectorLayer):
            self.iface.messageBar().pushMessage(
                "Peringatan", "Pilih layer vektor aktif.",
                level=Qgis.Warning, duration=3
            )
            return

        if not layer.isEditable():
            self.iface.messageBar().pushMessage(
                "Info", "Layer tidak dalam mode edit.",
                level=Qgis.Info, duration=3
            )
            return

        success = self.spatial_editing_manager.save_vertex_edits(
            layer, username=self.logged_in_username
        )

        if success:
            self.spatial_editing_manager.refresh_layer_and_cache(layer)
            # Toggle toolbar state
            for toolbar_name in self._EDITING_TOOLBARS:
                toolbar = self.iface.mainWindow().findChild(QToolBar, toolbar_name)
                if toolbar:
                    toolbar.setVisible(False)
            self.start_editing_action.setVisible(True)
            self.stop_editing_action.setVisible(False)

    def activate_create_polygon_tool(self):
        """Activate the create polygon map tool."""
        self.create_polygon_tool = CreatePolygonTool(
            self.iface.mapCanvas(), self.iface, self.spatial_editing_manager
        )
        self.create_polygon_tool.logged_in_username = self.logged_in_username
        self.iface.mapCanvas().setMapTool(self.create_polygon_tool)
        self.iface.messageBar().pushMessage(
            "Buat Polygon",
            "Klik titik-titik polygon baru. Klik kanan untuk selesai.",
            level=Qgis.Info, duration=5
        )

    def activate_swap_attributes_tool(self):
        """Activate the swap attributes map tool."""
        self.swap_attributes_tool = SwapAttributesTool(
            self.iface.mapCanvas(), self.iface, self.spatial_editing_manager
        )
        self.swap_attributes_tool.logged_in_username = self.logged_in_username
        self.iface.mapCanvas().setMapTool(self.swap_attributes_tool)
        self.iface.messageBar().pushMessage(
            "Swap Atribut",
            "Klik fitur pertama, lalu klik fitur kedua untuk menukar atribut.",
            level=Qgis.Info, duration=5
        )

    def delete_polygon(self):
        """Delete the selected polygon from the database."""
        layer = self.iface.activeLayer()
        if not layer or not isinstance(layer, QgsVectorLayer):
            self.iface.messageBar().pushMessage(
                "Peringatan", "Pilih layer vektor aktif.",
                level=Qgis.Warning, duration=3
            )
            return

        selected = layer.selectedFeatures()
        if not selected:
            self.iface.messageBar().pushMessage(
                "Peringatan", "Pilih polygon yang akan dihapus.",
                level=Qgis.Warning, duration=3
            )
            return

        pk_field = self.spatial_editing_manager.pk
        dnop_list = [str(f[pk_field]) for f in selected]

        from qgis.PyQt.QtWidgets import QMessageBox
        reply = QMessageBox.question(
            self.iface.mainWindow(),
            "Konfirmasi Hapus",
            f"Hapus {len(dnop_list)} polygon?\nDNOP: {', '.join(dnop_list)}\n\n"
            f"Aksi ini tidak dapat dibatalkan!",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply != QMessageBox.Yes:
            return

        all_success = True
        for dnop in dnop_list:
            success = self.spatial_editing_manager.delete_polygon(
                dnop=dnop,
                username=self.logged_in_username
            )
            if not success:
                all_success = False

        if all_success:
            self.spatial_editing_manager.refresh_layer_and_cache(layer)

    def _setup_restricted_ui(self):
        self.user_management_action.setEnabled(self.user_role == "admin")

        self.iface.mainWindow().menuBar().setVisible(False)
        
        # Hide all toolbars and dock widgets first
        for toolbar in self.iface.mainWindow().findChildren(QToolBar):
            toolbar.setVisible(False)
        for dock in self.iface.mainWindow().findChildren(QDockWidget):
            dock.setVisible(False)

        # Show specific toolbars
        for toolbar in self.iface.mainWindow().findChildren(QToolBar):
            if toolbar.objectName() in self._TOOLBARS_TO_SHOW:
                toolbar.setVisible(True)

        # Show specific dock widgets
        for dock in self.iface.mainWindow().findChildren(QDockWidget):
            if dock.objectName() in self._DOCK_WIDGETS_TO_SHOW_LOGGED_IN:
                dock.setVisible(True)
        # Explicitly handle our dockwidget
        if self.dockwidget:
            self.dockwidget.setVisible(False)
        
        self.iface.mainWindow().menuBar().installEventFilter(self)
        for widget in self.iface.mainWindow().findChildren(QToolBar) + self.iface.mainWindow().findChildren(QDockWidget):
            widget.setContextMenuPolicy(Qt.NoContextMenu)

    def _restore_qgis_ui(self):
        self.iface.mainWindow().menuBar().removeEventFilter(self)
        self.iface.mainWindow().menuBar().setVisible(True)

        # Restore default context menu for all toolbars and dock widgets
        for widget in self.iface.mainWindow().findChildren(QToolBar) + self.iface.mainWindow().findChildren(QDockWidget):
            widget.setContextMenuPolicy(Qt.DefaultContextMenu)
        
        # Hide all toolbars and dock widgets first
        for toolbar in self.iface.mainWindow().findChildren(QToolBar):
            toolbar.setVisible(False)
        for dock in self.iface.mainWindow().findChildren(QDockWidget):
            dock.setVisible(False)

        # Show specific toolbars (same as logged in)
        for toolbar in self.iface.mainWindow().findChildren(QToolBar):
            if toolbar.objectName() in self._TOOLBARS_TO_SHOW:
                toolbar.setVisible(True)

        # Show specific dock widgets
        for dock in self.iface.mainWindow().findChildren(QDockWidget):
            if dock.objectName() in self._DOCK_WIDGETS_TO_SHOW_LOGGED_OUT:
                dock.setVisible(True)
        # Explicitly handle our dockwidget
        if self.dockwidget:
            self.dockwidget.setVisible(True)
        
        self._is_logged_in = False

    def eventFilter(self, obj, event):
        if isinstance(obj, QMenuBar) and event.type() == QEvent.ContextMenu:
            return True
        return False

    def _connect_project_signals(self):
        for layer in QgsProject.instance().mapLayers().values():
            if isinstance(layer, QgsVectorLayer):
                self._connect_layer_signals(layer)
        QgsProject.instance().layersAdded.connect(self._on_layers_added)
        QgsProject.instance().layersRemoved.connect(self._on_layers_removed)

    def _on_layers_added(self, layers):
        for layer in layers:
            if isinstance(layer, QgsVectorLayer):
                self._connect_layer_signals(layer)

    def _on_layers_removed(self, layer_ids):
        for layer_id in layer_ids:
            if layer_id in self.connected_layers:
                del self.connected_layers[layer_id]

    def _connect_layer_signals(self, layer):
        if not layer or layer.id() in self.connected_layers:
            return

        connections = {
            'editingStarted': partial(self._log_editing_started, layer),
            'editingStopped': partial(self._log_editing_stopped, layer),
            'featureAdded': partial(self._log_feature_added, layer),
            'featureDeleted': partial(self._log_feature_deleted, layer),
            'geometryChanged': partial(self._log_geometry_changed, layer),
            'attributeValueChanged': partial(self._log_attribute_value_changed, layer)
        }
        
        layer.editingStarted.connect(connections['editingStarted'])
        layer.editingStopped.connect(connections['editingStopped'])
        layer.featureAdded.connect(connections['featureAdded'])
        layer.featureDeleted.connect(connections['featureDeleted'])
        layer.geometryChanged.connect(connections['geometryChanged'])
        layer.attributeValueChanged.connect(connections['attributeValueChanged'])
        
        self.connected_layers[layer.id()] = connections

    def _disconnect_layer_signals(self, layer):
        if not layer or layer.id() not in self.connected_layers:
            return

        connections = self.connected_layers.pop(layer.id())
        try:
            layer.editingStarted.disconnect(connections['editingStarted'])
            layer.editingStopped.disconnect(connections['editingStopped'])
            layer.featureAdded.disconnect(connections['featureAdded'])
            layer.featureDeleted.disconnect(connections['featureDeleted'])
            layer.geometryChanged.disconnect(connections['geometryChanged'])
            layer.attributeValueChanged.disconnect(connections['attributeValueChanged'])
        except (TypeError, RuntimeError):
            # This can happen if the connection does not exist, which is fine.
            pass

    def _log_editing_started(self, layer):
        activity_logger.log_activity("EDIT_START", self.logged_in_username, f"Editing started on layer: {layer.name()}")

    def _log_editing_stopped(self, layer):
        activity_logger.log_activity("EDIT_STOP", self.logged_in_username, f"Editing stopped on layer: {layer.name()}")

    def _log_feature_added(self, layer, fid):
        activity_logger.log_activity("FEATURE_ADDED", self.logged_in_username, f"Feature added to layer: {layer.name()} (FID: {fid})")

    def _log_feature_deleted(self, layer, fid):
        activity_logger.log_activity("FEATURE_DELETED", self.logged_in_username, f"Feature deleted from layer: {layer.name()} (FID: {fid})")

    def _log_geometry_changed(self, layer, fid, geometry):
        activity_logger.log_activity("GEOMETRY_CHANGED", self.logged_in_username, f"Geometry changed on layer: {layer.name()} (FID: {fid})")

    def unload(self):
        """Removes the plugin menu item and icon from QGIS GUI."""
        for action in self.actions:
            self.iface.removePluginMenu(self.tr("&SIMPBB-Kudus"), action)
            self.iface.removeToolBarIcon(action)
        # Remove toolbars
        if self.toolbar:
            self.iface.mainWindow().removeToolBar(self.toolbar)
            del self.toolbar
        if self.editing_toolbar:
            self.iface.mainWindow().removeToolBar(self.editing_toolbar)
            del self.editing_toolbar

        # Remove dialogs/dockwidgets
        if self.dockwidget:
            self.iface.removeDockWidget(self.dockwidget)
            del self.dockwidget
        if self.layer_selection_dockwidget:
            self.iface.removeDockWidget(self.layer_selection_dockwidget)
            del self.layer_selection_dockwidget
        if self.attribute_info_dockwidget:
            self.iface.removeDockWidget(self.attribute_info_dockwidget)
            del self.attribute_info_dockwidget

    def _log_attribute_value_changed(self, layer, fid, index, value):
        activity_logger.log_activity("ATTRIBUTE_CHANGED", self.logged_in_username, f"Attribute changed on layer: {layer.name()} (FID: {fid}, Attr Index: {index})")
