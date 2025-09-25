import sys
from PySide6 import QtWidgets
from PySide6.QtWidgets import QFileDialog, QMessageBox
from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QFile


class Form(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        # Загрузка UI файла
        loader = QUiLoader()
        file = QFile("form1.ui")

        if not file.open(QFile.ReadOnly):
            print(f"Ошибка: Не могу открыть файл form1.ui")
            return

        self.ui = loader.load(file, self)
        file.close()

        # Получаем доступ к элементам UI
        self.loadBtn = self.ui.findChild(QtWidgets.QPushButton, "loadBtn")
        self.saveBtn = self.ui.findChild(QtWidgets.QPushButton, "saveBtn")
        self.maxLine = self.ui.findChild(QtWidgets.QLineEdit, "maxLine")
        self.minLine = self.ui.findChild(QtWidgets.QLineEdit, "minLine")
        self.avgLine = self.ui.findChild(QtWidgets.QLineEdit, "avgLine")

        if all([self.loadBtn, self.saveBtn, self.maxLine, self.minLine, self.avgLine]):
            self.loadBtn.clicked.connect(self.load_file)
            self.saveBtn.clicked.connect(self.save_file)
        else:
            print("Ошибка: Не все элементы интерфейса найдены")

        # Устанавливаем layout
        layout = QtWidgets.QVBoxLayout()
        layout.addWidget(self.ui)
        self.setLayout(layout)

    def load_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Открыть файл", "", "Text Files (*.txt);;All Files (*)")
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = f.read()
            parts = data.split()
            nums = []
            for p in parts:
                try:
                    nums.append(int(p))
                except:
                    pass
            if not nums:
                raise ValueError("Файл не содержит целых чисел.")
            self.maxLine.setText(str(max(nums)))
            self.minLine.setText(str(min(nums)))
            self.avgLine.setText(str(round(sum(nums) / len(nums), 2)))
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось обработать файл: {e}")

    def save_file(self):
        path, _ = QFileDialog.getSaveFileName(self, "Сохранить результаты", "", "Text Files (*.txt);;All Files (*)")
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(f"Максимум: {self.maxLine.text()}\n")
                f.write(f"Минимум: {self.minLine.text()}\n")
                f.write(f"Среднее: {self.avgLine.text()}\n")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить файл: {e}")


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)

    # Проверяем существование файла UI
    import os

    ui_path = "form1.ui"
    if not os.path.exists(ui_path):
        print(f"Ошибка: Файл {ui_path} не найден!")
        print(f"Текущая директория: {os.getcwd()}")
        sys.exit(1)

    w = Form()
    w.show()  # Показываем главное окно
    sys.exit(app.exec())