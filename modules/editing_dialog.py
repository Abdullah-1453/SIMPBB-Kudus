import os
from qgis.PyQt.QtCore import QCoreApplication, QDate, QTime, QDateTime, Qt, QVariant
from qgis.PyQt.QtWidgets import QDialog, QMessageBox, QLabel, QLineEdit, QSpinBox, QDoubleSpinBox, QDateEdit, QTimeEdit, QDateTimeEdit, QVBoxLayout, QFormLayout, QDialogButtonBox, QScrollArea, QWidget
from qgis.core import QgsField

class EditingDialog(QDialog):
    def __init__(self, feature, layer, parent=None):
        super(EditingDialog, self).__init__(parent)
        
        self.feature = feature
        self.layer = layer
        self.widgets = {} # Dictionary untuk menyimpan referensi ke widget input

        self.setWindowTitle(self.tr(f"Edit Atribut: {self.layer.name()}"))
        self.setFixedSize(500, 700)

        self.verticalLayout = QVBoxLayout(self)

        self.scrollArea = QScrollArea(self)
        self.scrollArea.setWidgetResizable(True)
        self.scrollAreaWidgetContents = QWidget()
        self.formLayout = QFormLayout(self.scrollAreaWidgetContents)

        self._create_input_widgets()

        self.scrollArea.setWidget(self.scrollAreaWidgetContents)
        self.verticalLayout.addWidget(self.scrollArea)

        # --- Button Box ---
        self.buttonBox = QDialogButtonBox(Qt.Horizontal)
        self.buttonBox.setStandardButtons(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        self.verticalLayout.addWidget(self.buttonBox)

        # --- Connect Signals ---
        self.buttonBox.accepted.connect(self.accept)
        self.buttonBox.rejected.connect(self.reject)

    def _create_input_widgets(self):
        fields = self.layer.fields()
        for field in fields:
            label = QLabel(self.tr(field.displayName()))
            widget = None

            if field.type() == QVariant.String:
                widget = QLineEdit()
            elif field.type() == QVariant.Int:
                widget = QSpinBox()
                widget.setRange(-2147483647, 2147483647) # Rentang int standar
            elif field.type() == QVariant.Double:
                widget = QDoubleSpinBox()
                widget.setRange(-1.7976931348623157e+308, 1.7976931348623157e+308) # Rentang double standar
                widget.setDecimals(6) # Contoh: 6 desimal
            elif field.type() == QVariant.Date:
                widget = QDateEdit()
                widget.setCalendarPopup(True)
            elif field.type() == QVariant.DateTime:
                widget = QDateTimeEdit()
                widget.setCalendarPopup(True)
            elif field.type() == QVariant.Time:
                widget = QTimeEdit()
                widget.setCalendarPopup(False)
            # Tambahkan tipe data lain sesuai kebutuhan (misal: Boolean, Blob, dll.)
            else:
                widget = QLineEdit() # Default ke QLineEdit untuk tipe yang tidak dikenal

            if widget:
                self.formLayout.addRow(label, widget)
                self.widgets[field.name()] = widget
                self._set_widget_value(widget, self.feature[field.name()])

    def _set_widget_value(self, widget, value):
        if isinstance(widget, QLineEdit):
            widget.setText(str(value) if value is not None else "")
        elif isinstance(widget, QSpinBox):
            widget.setValue(value if value is not None else 0)
        elif isinstance(widget, QDoubleSpinBox):
            widget.setValue(value if value is not None else 0.0)
        elif isinstance(widget, QDateEdit):
            if value is not None:
                if isinstance(value, QDate):
                    widget.setDate(value)
                else:
                    widget.setDate(QDate.fromString(str(value), Qt.ISODate)) # Asumsi format ISO
            else:
                widget.clear()
        elif isinstance(widget, QDateTimeEdit):
            if value is not None:
                if isinstance(value, QDateTime):
                    widget.setDateTime(value)
                else:
                    widget.setDateTime(QDateTime.fromString(str(value), Qt.ISODate)) # Asumsi format ISO
            else:
                widget.clear()
        elif isinstance(widget, QTimeEdit):
            if value is not None:
                if isinstance(value, QTime):
                    widget.setTime(value)
                else:
                    widget.setTime(QTime.fromString(str(value), Qt.ISODate)) # Asumsi format ISO
            else:
                widget.clear()

    def get_updated_attributes(self):
        updated_attributes = {}
        for field_name, widget in self.widgets.items():
            value = None
            if isinstance(widget, QLineEdit):
                value = widget.text()
            elif isinstance(widget, QSpinBox):
                value = widget.value()
            elif isinstance(widget, QDoubleSpinBox):
                value = widget.value()
            elif isinstance(widget, QDateEdit):
                value = widget.date().toPyDate() if not widget.date().isNull() else None
            elif isinstance(widget, QDateTimeEdit):
                value = widget.dateTime().toPyDateTime() if not widget.dateTime().isNull() else None
            elif isinstance(widget, QTimeEdit):
                value = widget.time().toPyTime() if not widget.time().isNull() else None
            
            updated_attributes[field_name] = value
        return updated_attributes

    def tr(self, message):
        return QCoreApplication.translate("EditingDialog", message)
