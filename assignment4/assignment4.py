import sys
from PySide6 import QtWidgets, QtGui, QtCore
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import QFileDialog
from PySide6.QtCore import QFile


class AlphaForm(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.load_ui()
        self.openBtn.clicked.connect(self.open_image)
        self.alphaSlider.setRange(0, 255)
        self.alphaSlider.setValue(255)
        self.alphaSlider.valueChanged.connect(self.update_display)
        self.orig = None

    def load_ui(self):
        loader = QUiLoader()
        file = QFile("alphaform.ui")
        if not file.open(QFile.ReadOnly):
            print(f"Не удалось открыть UI файл: {file.errorString()}")
            return

        self.ui = loader.load(file, self)
        file.close()

        # Получаем доступ к элементам UI
        self.openBtn = self.ui.findChild(QtWidgets.QPushButton, "openBtn")
        self.alphaSlider = self.ui.findChild(QtWidgets.QSlider, "alphaSlider")
        self.imageLabel = self.ui.findChild(QtWidgets.QLabel, "imageLabel")

        # Устанавливаем layout для виджета
        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(self.ui)

    def open_image(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open", "", "Images (*.png *.jpg *.bmp)")
        if not path:
            return

        img = QtGui.QImage(path).convertToFormat(QtGui.QImage.Format_ARGB32)
        self.orig = img
        self.update_display()

    def update_display(self):
        if self.orig is None:
            return

        a = self.alphaSlider.value()
        img = QtGui.QImage(self.orig)

        # Более эффективный способ изменения альфа-канала
        for x in range(img.width()):
            for y in range(img.height()):
                c = img.pixelColor(x, y)
                c.setAlpha(a)
                img.setPixelColor(x, y, c)

        pix = QtGui.QPixmap.fromImage(img).scaled(
            500, 350,
            QtCore.Qt.AspectRatioMode.KeepAspectRatio,
            QtCore.Qt.TransformationMode.SmoothTransformation
        )
        self.imageLabel.setPixmap(pix)


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    w = AlphaForm()
    w.show()
    sys.exit(app.exec())