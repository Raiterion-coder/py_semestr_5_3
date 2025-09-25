import sys, math
from PySide6 import QtWidgets, QtGui, QtCore
from PySide6.QtWidgets import QFileDialog, QMessageBox
from PySide6.QtUiTools import QUiLoader


def expand(axiom, rules, n):
    s = axiom
    for _ in range(n):
        t = []
        for ch in s:
            t.append(rules.get(ch, ch))
        s = "".join(t)
    return s


class DrawLabel(QtWidgets.QLabel):
    def __init__(self):
        super().__init__()
        self.path = None
        self.setMinimumSize(400, 400)

    def set_path(self, path):
        self.path = path
        self.update()

    def paintEvent(self, e):
        super().paintEvent(e)
        if not self.path:
            return

        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.Antialiasing)
        painter.translate(self.width() / 2, self.height() / 2)
        painter.setPen(QtGui.QPen(QtCore.Qt.black, 1))
        painter.drawPath(self.path)


class LForm(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        # Загрузка UI файла
        loader = QUiLoader()
        ui_file = QtCore.QFile("lform.ui")
        if not ui_file.open(QtCore.QFile.ReadOnly):
            print(f"Cannot open lform.ui: {ui_file.errorString()}")
            sys.exit(-1)
        self.ui = loader.load(ui_file, self)
        ui_file.close()

        # Создаем основной layout и добавляем загруженный UI
        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(self.ui)

        # Находим виджеты из UI
        self.iterSlider = self.findChild(QtWidgets.QSlider, "iterSlider")
        self.drawArea = DrawLabel()

        # Заменяем область рисования
        old_draw_area = self.findChild(QtWidgets.QLabel, "drawArea")  # или другой подходящий виджет
        if old_draw_area:
            layout = old_draw_area.parent().layout()
            if layout:
                index = layout.indexOf(old_draw_area)
                if index >= 0:
                    layout.replaceWidget(old_draw_area, self.drawArea)
                    old_draw_area.deleteLater()

        # Открываем файл при запуске
        path, _ = QFileDialog.getOpenFileName(self, "Открыть L-систему", "", "Text Files (*.txt);;All Files (*)")
        if not path:
            QMessageBox.information(self, "Инфо", "Файл не выбран")
            return

        try:
            with open(path, "r", encoding="utf-8") as f:
                lines = [ln.rstrip("\n") for ln in f if ln.strip() != '']

            name = lines[0]
            angle_div = int(lines[1])
            axiom = lines[2]
            rules = {}

            for r in lines[3:]:
                left_right = r.split()
                if len(left_right) >= 2:
                    rules[left_right[0]] = "".join(left_right[1:])

            self.angle = 360 / angle_div
            self.axiom = axiom
            self.rules = rules

            if self.iterSlider:
                self.iterSlider.setRange(0, 8)
                self.iterSlider.setValue(1)
                self.iterSlider.valueChanged.connect(self.update_path)

            self.update_path()

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    def findChild(self, type, name):
        return self.ui.findChild(type, name) if hasattr(self, 'ui') else super().findChild(type, name)

    def update_path(self):
        if not hasattr(self, 'axiom') or not hasattr(self, 'rules'):
            return

        n = self.iterSlider.value() if self.iterSlider else 1
        s = expand(self.axiom, self.rules, n)

        x, y = 0.0, 0.0
        angle = 0.0
        step = 5.0
        path = QtGui.QPainterPath()
        path.moveTo(x, y)

        for ch in s:
            if ch == 'F' or ch == 'G':
                rad = math.radians(angle)
                x += step * math.cos(rad)
                y += step * math.sin(rad)
                path.lineTo(x, y)
            elif ch == '+':
                angle += self.angle
            elif ch == '-':
                angle -= self.angle

        # Центрируем путь
        bounds = path.boundingRect()
        tr = QtGui.QTransform()
        tr.translate(-bounds.center().x(), -bounds.center().y())
        path = tr.map(path)

        self.drawArea.set_path(path)


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    w = LForm()
    w.show()
    sys.exit(app.exec())