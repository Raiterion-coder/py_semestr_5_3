import sys
import random
from PySide6 import QtWidgets, QtGui, QtCore
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import QInputDialog
from PySide6.QtCore import QFile


class FlagForm(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.load_ui()
        self.createBtn.clicked.connect(self.create_flag)

    def load_ui(self):
        loader = QUiLoader()
        file = QFile("flagform.ui")
        if not file.open(QFile.ReadOnly):
            print(f"Не удалось открыть UI файл: {file.errorString()}")
            return

        self.ui = loader.load(file, self)
        file.close()

        # Получаем доступ к элементам UI
        self.createBtn = self.ui.findChild(QtWidgets.QPushButton, "createBtn")
        self.flagLabel = self.ui.findChild(QtWidgets.QLabel, "flagLabel")

        # Устанавливаем layout для виджета
        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(self.ui)

    def create_flag(self):
        n, ok = QInputDialog.getInt(self, "Количество цветов", "Введите число полос (1-20):", 3, 1, 20)
        if not ok:
            return

        w, h = 400, 300
        img = QtGui.QImage(w, h, QtGui.QImage.Format_RGB32)
        stripe_h = h // n

        for i in range(n):
            color = QtGui.QColor(random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))

            # Определяем границы полосы
            start_y = i * stripe_h
            if i == n - 1:  # Последняя полоса - до конца
                end_y = h
            else:
                end_y = (i + 1) * stripe_h

            # Закрашиваем полосу
            for y in range(start_y, end_y):
                for x in range(w):
                    img.setPixelColor(x, y, color)

        pix = QtGui.QPixmap.fromImage(img)
        self.flagLabel.setPixmap(pix.scaled(
            420, 320,
            QtCore.Qt.AspectRatioMode.KeepAspectRatio
        ))


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    w = FlagForm()
    w.show()
    sys.exit(app.exec())