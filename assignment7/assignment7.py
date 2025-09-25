import sys, os, wave, struct, math
from PySide6 import QtWidgets, QtMultimedia, QtCore
from PySide6.QtUiTools import QUiLoader

NOTE_FREQS = {'C': 261.63, 'D': 293.66, 'E': 329.63, 'F': 349.23, 'G': 392.00, 'A': 440.00, 'B': 493.88}


def gen_wav(path, freq, duration=0.6, volume=0.5, samplerate=44100):
    nframes = int(duration * samplerate)
    with wave.open(path, 'w') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(samplerate)
        for i in range(nframes):
            t = i / samplerate
            val = int(volume * 32767.0 * math.sin(2 * math.pi * freq * t))
            wf.writeframes(struct.pack('<h', val))


class PianoForm(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        # Загрузка UI файла
        loader = QUiLoader()
        ui_file = QtCore.QFile("piano.ui")
        if not ui_file.open(QtCore.QFile.ReadOnly):
            print(f"Cannot open piano.ui: {ui_file.errorString()}")
            sys.exit(-1)
        self.ui = loader.load(ui_file, self)
        ui_file.close()

        # Создаем основной layout и добавляем загруженный UI
        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(self.ui)

        self.sounds = {}
        files_dir = os.path.join(os.path.dirname(__file__), "notes")
        os.makedirs(files_dir, exist_ok=True)

        # generate wavs if not exist
        for name, f in NOTE_FREQS.items():
            p = os.path.join(files_dir, f"{name}.wav")
            if not os.path.exists(p):
                gen_wav(p, f)
            url = QtCore.QUrl.fromLocalFile(p)
            effect = QtMultimedia.QSoundEffect()
            effect.setSource(url)
            effect.setLoopCount(1)
            self.sounds[name] = effect

        # connect buttons - используем findChild для поиска кнопок
        self.cBtn = self.findChild(QtWidgets.QPushButton, "cBtn")
        self.dBtn = self.findChild(QtWidgets.QPushButton, "dBtn")
        self.eBtn = self.findChild(QtWidgets.QPushButton, "eBtn")
        self.fBtn = self.findChild(QtWidgets.QPushButton, "fBtn")
        self.gBtn = self.findChild(QtWidgets.QPushButton, "gBtn")
        self.aBtn = self.findChild(QtWidgets.QPushButton, "aBtn")
        self.bBtn = self.findChild(QtWidgets.QPushButton, "bBtn")

        if self.cBtn:
            self.cBtn.clicked.connect(lambda: self.play('C'))
        if self.dBtn:
            self.dBtn.clicked.connect(lambda: self.play('D'))
        if self.eBtn:
            self.eBtn.clicked.connect(lambda: self.play('E'))
        if self.fBtn:
            self.fBtn.clicked.connect(lambda: self.play('F'))
        if self.gBtn:
            self.gBtn.clicked.connect(lambda: self.play('G'))
        if self.aBtn:
            self.aBtn.clicked.connect(lambda: self.play('A'))
        if self.bBtn:
            self.bBtn.clicked.connect(lambda: self.play('B'))

    def findChild(self, type, name):
        return self.ui.findChild(type, name) if hasattr(self, 'ui') else super().findChild(type, name)

    def play(self, note):
        snd = self.sounds.get(note)
        if snd:
            snd.setVolume(0.5)
            snd.play()


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    w = PianoForm()
    w.show()
    sys.exit(app.exec())