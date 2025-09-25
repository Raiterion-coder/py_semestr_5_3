import sys
from PySide6 import QtWidgets, QtGui, QtCore
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import QColorDialog
from PySide6.QtCore import QFile


class SmileyWidget(QtWidgets.QLabel):
    def __init__(self):
        super().__init__()
        self.color = QtGui.QColor(255, 215, 0)  # Gold color
        self.scale = 1.0
        self.setMinimumSize(300, 300)
        self.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)

    def set_color(self, c):
        self.color = c
        self.update()

    def set_scale(self, s):
        self.scale = s
        self.update()

    def paintEvent(self, event):
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)

        rect = self.rect()
        size = min(rect.width(), rect.height()) * 0.8 * self.scale
        cx = rect.center().x()
        cy = rect.center().y()
        r = size / 2

        # Face
        painter.setBrush(self.color)
        painter.setPen(QtGui.QPen(QtCore.Qt.GlobalColor.black, 2))
        painter.drawEllipse(QtCore.QPoint(cx, cy), r, r)

        # Eyes
        ex = r * 0.4
        ey = r * 0.3
        painter.setBrush(QtGui.QColor(0, 0, 0))
        painter.drawEllipse(QtCore.QPoint(int(cx - ex), int(cy - ey)), int(r * 0.1), int(r * 0.1))
        painter.drawEllipse(QtCore.QPoint(int(cx + ex), int(cy - ey)), int(r * 0.1), int(r * 0.1))

        # Smile
        path = QtGui.QPainterPath()
        smile_start = QtCore.QPointF(cx - r * 0.5, cy + r * 0.2)
        smile_control = QtCore.QPointF(cx, cy + r * 0.7)
        smile_end = QtCore.QPointF(cx + r * 0.5, cy + r * 0.2)

        path.moveTo(smile_start)
        path.quadTo(smile_control, smile_end)

        painter.setBrush(QtGui.QBrush())  # No brush for the smile
        painter.drawPath(path)


class SmileyForm(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.load_ui()
        self.setup_smiley_widget()

        self.colorBtn.clicked.connect(self.choose_color)
        self.scaleSlider.setRange(1, 300)
        self.scaleSlider.setValue(100)
        self.scaleSlider.valueChanged.connect(lambda v: self.smiley.set_scale(v / 100.0))

    def load_ui(self):
        loader = QUiLoader()
        file = QFile("smiley.ui")
        if not file.open(QFile.ReadOnly):
            print(f"Не удалось открыть UI файл: {file.errorString()}")
            return

        self.ui = loader.load(file, self)
        file.close()

        # Получаем доступ к элементам UI
        self.colorBtn = self.ui.findChild(QtWidgets.QPushButton, "colorBtn")
        self.scaleSlider = self.ui.findChild(QtWidgets.QSlider, "scaleSlider")
        self.paintArea = self.ui.findChild(QtWidgets.QWidget, "paintArea")  # Предполагаемое имя

        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(self.ui)

    def setup_smiley_widget(self):
        # Создаем контейнер для смайлика
        container = self.paintArea if hasattr(self, 'paintArea') else self.ui.findChild(QtWidgets.QWidget, "paintArea")

        if container:
            # Очищаем существующий layout контейнера
            if container.layout():
                # Удаляем все дочерние элементы
                while container.layout().count():
                    child = container.layout().takeAt(0)
                    if child.widget():
                        child.widget().deleteLater()
            else:
                container.setLayout(QtWidgets.QVBoxLayout())

            # Добавляем SmileyWidget в контейнер
            self.smiley = SmileyWidget()
            container.layout().addWidget(self.smiley)
        else:
            # Если контейнер не найден, создаем простой layout
            self.smiley = SmileyWidget()
            if hasattr(self, 'ui') and self.ui.layout():
                self.ui.layout().addWidget(self.smiley)

    def choose_color(self):
        c = QColorDialog.getColor(self.smiley.color, self, "Выберите цвет")
        if c.isValid():
            self.smiley.set_color(c)


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    w = SmileyForm()
    w.show()
    sys.exit(app.exec())