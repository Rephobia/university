import sys
import os

from PyQt5 import uic
from PyQt5.QtWidgets import (
    QWidget, QApplication, QFileDialog, QMessageBox
)
import matplotlib
matplotlib.use('Qt5Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi('mainwindow5.ui', self)

        self.figure = plt.figure(figsize=(8, 4), tight_layout=True)
        self.canvas = FigureCanvas(self.figure)
        self.verticalLayout.addWidget(self.canvas)

        self.btn_open.clicked.connect(self.open_file)

        self.letters = list('абвгдеёжзийклмнопрстуфхцчшщъыьэюя')

    # ------------------------------------------------------------------
    def open_file(self):
        filename, _ = QFileDialog.getOpenFileName(
            self,
            'Выберите текстовый файл',
            '',
            'Текстовые файлы (*.txt);;Все файлы (*.*)'
        )
        if not filename:
            return

        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = f.read().lower().replace('\n', ' ').replace('\r', ' ')
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Не удалось прочитать файл:\n{e}')
            return

        self.label_file.setText(f'Файл: {os.path.basename(filename)}')

        hist = []
        
        for letter in self.letters:
            hist.append(data.count(letter))
            
        total = sum(hist)

        if total == 0:
            QMessageBox.information(
                self, 'Информация',
                'В файле не найдено ни одной русской буквы.'
            )
            return

        self.figure.clear()
        ax = self.figure.add_subplot(111) # nrows = 1, ncols = 1, index = 1
        bars = ax.bar(self.letters, hist, color='steelblue')

        for bar, value in zip(bars, hist):
            if value > 0:
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_height(),
                    str(value),
                    ha='center', va='bottom', fontsize=7
                )

        ax.set_title(f'Частота русских букв (всего букв: {total})')
        ax.set_xlabel('Буква')
        ax.set_ylabel('Количество вхождений')
        ax.grid(axis='y', linestyle='--', alpha=0.5)

        self.canvas.draw()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.setWindowTitle('Гистограмма частот русских букв')
    window.resize(900, 600)
    window.show()
    sys.exit(app.exec_())
