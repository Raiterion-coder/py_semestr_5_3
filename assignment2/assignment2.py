import sys
from PySide6 import QtWidgets
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import QFileDialog, QMessageBox
from PySide6.QtCore import QFile


class Editor(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.load_ui()
        self.current_path = None
        self.newBtn.clicked.connect(self.new_file)
        self.openBtn.clicked.connect(self.open_file)
        self.saveBtn.clicked.connect(self.save_file)

    def load_ui(self):
        loader = QUiLoader()
        file = QFile("editor.ui")
        if not file.open(QFile.ReadOnly):
            print(f"Не удалось открыть UI файл: {file.errorString()}")
            return

        self.ui = loader.load(file, self)
        file.close()

        # Получаем доступ к элементам UI
        self.textEdit = self.ui.findChild(QtWidgets.QTextEdit, "textEdit")
        self.newBtn = self.ui.findChild(QtWidgets.QPushButton, "newBtn")
        self.openBtn = self.ui.findChild(QtWidgets.QPushButton, "openBtn")
        self.saveBtn = self.ui.findChild(QtWidgets.QPushButton, "saveBtn")

        # Устанавливаем layout для виджета
        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(self.ui)

    def new_file(self):
        self.textEdit.clear()
        self.current_path = None

    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Открыть", "", "Text Files (*.txt);;All Files (*)")
        if not path: return
        try:
            with open(path, "r", encoding="utf-8") as f:
                self.textEdit.setPlainText(f.read())
            self.current_path = path
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    def save_file(self):
        if not self.current_path:
            path, _ = QFileDialog.getSaveFileName(self, "Сохранить как", "", "Text Files (*.txt);;All Files (*)")
            if not path: return
            self.current_path = path
        try:
            with open(self.current_path, "w", encoding="utf-8") as f:
                f.write(self.textEdit.toPlainText())
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    w = Editor()
    w.show()
    sys.exit(app.exec())