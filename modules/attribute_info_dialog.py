from qgis.PyQt.QtWidgets import QDialog, QVBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView, QLabel
from qgis.PyQt.QtCore import Qt

class AttributeInfoDialog(QDialog):
    def __init__(self, attributes, parent=None):
        super(AttributeInfoDialog, self).__init__(parent)
        self.setWindowTitle("Informasi Atribut Fitur")
        self.resize(400, 300)

        layout = QVBoxLayout(self)

        if not attributes:
            layout.addWidget(QLabel("Tidak ada atribut yang ditemukan untuk fitur ini."))
            return

        self.table_widget = QTableWidget()
        self.table_widget.setColumnCount(2)
        self.table_widget.setHorizontalHeaderLabels(["Atribut", "Nilai"])
        self.table_widget.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_widget.setEditTriggers(QTableWidget.NoEditTriggers)

        self.table_widget.setRowCount(len(attributes))
        row = 0
        for key, value in attributes.items():
            self.table_widget.setItem(row, 0, QTableWidgetItem(str(key)))
            self.table_widget.setItem(row, 1, QTableWidgetItem(str(value)))
            row += 1
        
        layout.addWidget(self.table_widget)

        self.setStyleSheet("""
            QDialog {
                background-color: #f0f0f0;
                border: 1px solid #d0d0d0;
            }
            QTableWidget {
                border: 1px solid #c0c0c0;
                border-radius: 4px;
                background-color: #ffffff;
                selection-background-color: #a0c0ff;
                selection-color: #333333;
                gridline-color: #e0e0e0;
            }
            QTableWidget::item {
                padding: 5px;
            }
            QHeaderView::section {
                background-color: #e0e0e0;
                padding: 5px;
                border: 1px solid #d0d0d0;
                font-weight: bold;
            }
        """)
