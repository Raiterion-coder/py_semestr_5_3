import sys
from PySide6 import QtWidgets, QtGui, QtCore
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import QFileDialog, QMessageBox
from PySide6.QtCore import QFile


class ImageForm(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.load_ui()
        self.openBtn.clicked.connect(self.open_image)
        self.leftBtn.clicked.connect(self.rotate_left)
        self.rightBtn.clicked.connect(self.rotate_right)
        self.channelBox.currentTextChanged.connect(self.update_display)
        self.original = None
        self.angle = 0

    def load_ui(self):
        loader = QUiLoader()
        file = QFile("imageform.ui")
        if not file.open(QFile.ReadOnly):
            print(f"Не удалось открыть UI файл: {file.errorString()}")
            return

        self.ui = loader.load(file, self)
        file.close()

        # Получаем доступ к элементам UI
        self.openBtn = self.ui.findChild(QtWidgets.QPushButton, "openBtn")
        self.leftBtn = self.ui.findChild(QtWidgets.QPushButton, "leftBtn")
        self.rightBtn = self.ui.findChild(QtWidgets.QPushButton, "rightBtn")
        self.channelBox = self.ui.findChild(QtWidgets.QComboBox, "channelBox")
        self.imageLabel = self.ui.findChild(QtWidgets.QLabel, "imageLabel")

        # Устанавливаем layout для виджета
        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(self.ui)

    def open_image(self):
        path, _ = QFileDialog.getOpenFileName(self, "Открыть изображение", "", "Images (*.png *.jpg *.bmp)")
        if not path:
            return

        img = QtGui.QImage(path)
        if img.isNull():
            QMessageBox.critical(self, "Ошибка", "Не удалось открыть изображение")
            return

        # ensure square by cropping to min dimension
        side = min(img.width(), img.height())
        img = img.copy((img.width() - side) // 2, (img.height() - side) // 2, side, side)
        self.original = img
        self.angle = 0
        self.update_display()

    def apply_channel(self, img):
        channel = self.channelBox.currentText()
        if channel == "Все":
            return img

        # Конвертируем в формат ARGB32 для работы с пикселями
        img = img.convertToFormat(QtGui.QImage.Format_ARGB32)
        out = QtGui.QImage(img.size(), QtGui.QImage.Format_ARGB32)

        for x in range(img.width()):
            for y in range(img.height()):
                c = QtGui.QColor(img.pixel(x, y))
                r, g, b, a = c.red(), c.green(), c.blue(), c.alpha()

                if channel == "R":
                    g = b = 0
                elif channel == "G":
                    r = b = 0
                elif channel == "B":
                    r = g = 0

                out.setPixelColor(x, y, QtGui.QColor(r, g, b, a))

        return out

    def update_display(self):
        if self.original is None:
            return

        img = self.original

        # Поворачиваем изображение
        transform = QtGui.QTransform().rotate(self.angle)
        img = img.transformed(transform, QtCore.Qt.SmoothTransformation)

        # Применяем канал
        img = self.apply_channel(img)

        # Масштабируем и отображаем
        pix = QtGui.QPixmap.fromImage(img).scaled(
            400, 400,
            QtCore.Qt.AspectRatioMode.KeepAspectRatio,
            QtCore.Qt.TransformationMode.SmoothTransformation
        )
        self.imageLabel.setPixmap(pix)

    def rotate_left(self):
        self.angle -= 90
        self.update_display()

    def rotate_right(self):
        self.angle += 90
        self.update_display()


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    w = ImageForm()
    w.show()
    sys.exit(app.exec())