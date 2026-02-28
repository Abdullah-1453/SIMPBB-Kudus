
from qgis.PyQt.QtWidgets import QToolBar, QAction
from qgis.PyQt.QtGui import QIcon
import os

class EditingToolbar:
    def __init__(self, iface):
        self.iface = iface
        self.toolbar = QToolBar("Editing Toolbar")
        self.iface.addToolBar(self.toolbar)

        # Define actions
        self.start_editing_action = QAction(QIcon(os.path.join(os.path.dirname(__file__), '..', 'assets', 'start_editing.png')), "Start Editing", self.iface.mainWindow())
        self.editing_table_action = QAction(QIcon(os.path.join(os.path.dirname(__file__), '..', 'assets', 'editing_table.png')), "Editing Table", self.iface.mainWindow())
        self.split_polygon_action = QAction(QIcon(os.path.join(os.path.dirname(__file__), '..', 'assets', 'split_polygon.png')), "Split Polygon", self.iface.mainWindow())
        self.merge_polygon_action = QAction(QIcon(os.path.join(os.path.dirname(__file__), '..', 'assets', 'merge_polygon.png')), "Merge Polygon", self.iface.mainWindow())
        self.save_editing_action = QAction(QIcon(os.path.join(os.path.dirname(__file__), '..', 'assets', 'save_editing.png')), "Save Editing", self.iface.mainWindow())
        self.stop_editing_action = QAction(QIcon(os.path.join(os.path.dirname(__file__), '..', 'assets', 'stop_editing.png')), "Stop Editing", self.iface.mainWindow())

        # Add actions to the toolbar
        self.toolbar.addAction(self.start_editing_action)
        self.toolbar.addAction(self.editing_table_action)
        self.toolbar.addAction(self.split_polygon_action)
        self.toolbar.addAction(self.merge_polygon_action)
        self.toolbar.addAction(self.save_editing_action)
        self.toolbar.addAction(self.stop_editing_action)

        # Connect actions to functions
        self.start_editing_action.triggered.connect(self.start_editing)
        self.editing_table_action.triggered.connect(self.editing_table)
        self.split_polygon_action.triggered.connect(self.split_polygon)
        self.merge_polygon_action.triggered.connect(self.merge_polygon)
        self.save_editing_action.triggered.connect(self.save_editing)
        self.stop_editing_action.triggered.connect(self.stop_editing)

    def start_editing(self):
        print("Start editing triggered")

    def editing_table(self):
        print("Editing table triggered")

    def split_polygon(self):
        print("Split polygon triggered")

    def merge_polygon(self):
        print("Merge polygon triggered")

    def save_editing(self):
        print("Save editing triggered")

    def stop_editing(self):
        print("Stop editing triggered")

    def unload(self):
        self.iface.removeToolBar(self.toolbar)
