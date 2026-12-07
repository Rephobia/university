import sys
import numpy as np
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QFileDialog, QMessageBox
)
import pyqtgraph as pg

# ---------- Параметры из методички ----------
N_OSC = 512          # точек осциллограммы
N_SP  = 256          # точек спектра
ADC_SCALE = 2.5 / 256.0   # масштаб АЦП (2.5 В / 256 уровней)
BUFFER_SIZE = 64000  # размер буфера data


def fourea(data_r, data_i, n, is_sign):
    """
    data_r, data_i — списки float длины n (изменяются на месте).
    is_sign: -1 — прямое, +1 — обратное.
    """
    r = np.pi * is_sign
    j = 1
    for i in range(1, n + 1):
        i1 = i - 1
        if i < j:
            j1 = j - 1
            data_r[j1], data_r[i1] = data_r[i1], data_r[j1]
            data_i[j1], data_i[i1] = data_i[i1], data_i[j1]
        m = n >> 1
        while j > m:
            j -= m
            m = (m + 1) >> 1
        j += m

    mmax = 1
    while mmax < n:
        istep = mmax << 1
        r1 = r / float(mmax)
        for m in range(1, mmax + 1):
            theta = r1 * (m - 1)
            w_r = np.cos(theta)
            w_i = np.sin(theta)
            for i in range(m - 1, n, istep):
                j = i + mmax
                temp_r = w_r * data_r[j] - w_i * data_i[j]
                temp_i = w_r * data_i[j] + data_r[j] * w_i
                data_r[j] = data_r[i] - temp_r
                data_i[j] = data_i[i] - temp_i
                data_r[i] += temp_r
                data_i[i] += temp_i
        mmax = istep

    if is_sign > 0:
        for i in range(n):
            data_r[i] /= float(n)
            data_i[i] /= float(n)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Лабораторная работа №8 — МРЦИС (PyQt)")
        self.resize(900, 700)

        self.data = np.zeros(BUFFER_SIZE, dtype=np.uint8)  # данные файла
        self.byte_read = 0        # длина файла
        self.sm = 0               # текущее смещение
        self.data_adc = np.zeros(N_OSC, dtype=float)
        self.data_sp = np.zeros(N_SP, dtype=float)
        self.data_sp2 = 0.0       # max значение спектра

        self._build_ui()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # ----- График сигнала -----
        self.plot_sig = pg.PlotWidget(title="Сигнал")
        self.plot_sig.setLabel('left', 'U, В')
        self.plot_sig.showGrid(x=True, y=True, alpha=0.3)
        self.curve_sig = self.plot_sig.plot(pen=pg.mkPen('b', width=1))
        layout.addWidget(self.plot_sig)

        # ----- График спектра -----
        self.plot_sp = pg.PlotWidget(title="Спектр")
        self.plot_sp.setLabel('left', 'Амплитуда')
        self.plot_sp.showGrid(x=True, y=True, alpha=0.3)
        self.curve_sp = self.plot_sp.plot(pen=pg.mkPen('g', width=1),
                                          fillLevel=0, brush=(0, 255, 0, 80))
        layout.addWidget(self.plot_sp)

        # ----- Панель управления -----
        panel = QHBoxLayout()
        self.btn_open = QPushButton("Открыть...")
        self.btn_open.clicked.connect(self.open_file)

        self.btn_left = QPushButton("<<")
        self.btn_left.clicked.connect(lambda: self.shift(-N_OSC))

        self.btn_right = QPushButton(">>")
        self.btn_right.clicked.connect(lambda: self.shift(+N_OSC))

        self.lbl_shift = QLabel("Смещение:")
        self.edit_shift = QLineEdit("0")
        self.edit_shift.setReadOnly(True)
        self.edit_shift.setFixedWidth(80)

        panel.addWidget(self.btn_open)
        panel.addStretch()
        panel.addWidget(self.btn_left)
        panel.addWidget(self.btn_right)
        panel.addStretch()
        panel.addWidget(self.lbl_shift)
        panel.addWidget(self.edit_shift)
        layout.addLayout(panel)

        self._update_buttons()

    def open_file(self):
        fname, _ = QFileDialog.getOpenFileName(
            self, "Открыть файл сигнала", "",
            "Сигналы (*.dat *.bin *.txt);;Все файлы (*)"
        )
        if not fname:
            return
        try:
            with open(fname, "rb") as f:
                raw = f.read(BUFFER_SIZE)
        except OSError as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось открыть файл:\n{e}")
            return

        self.data[:] = 0
        n = min(len(raw), BUFFER_SIZE)
        self.data[:n] = np.frombuffer(raw, dtype=np.uint8)[:n]
        self.byte_read = n
        self.sm = 0
        self.out_data(self.sm)

    def out_data(self, start):
        """Аналог OutData из методички."""
        if self.byte_read < N_OSC:
            return
        if start < 0 or start + N_OSC > self.byte_read:
            return

        # 1) Данные АЦП
        chunk = self.data[start:start + N_OSC].astype(float)
        self.data_adc = chunk * ADC_SCALE

        # 2) БПФ 
        d_r = self.data_adc.copy().tolist()   # действительная часть = сигнал
        d_i = [0.0] * N_OSC                   # мнимая часть = 0
        fourea(d_r, d_i, N_OSC, -1)           # прямое БПФ

        # 3) Спектр: мощность первых 256 бинов
        self.data_sp = np.zeros(N_SP, dtype=float)
        self.data_sp[0] = 0.0
        for i in range(1, N_SP):
            self.data_sp[i] = d_r[i] * d_r[i] + d_i[i] * d_i[i]
        self.data_sp2 = float(np.max(self.data_sp))
        # 4) Вывод осциллограммы
        self.curve_sig.setData(np.arange(N_OSC), self.data_adc)

        # 5) Вывод спектра
        self.curve_sp.setData(np.arange(N_SP), self.data_sp)
        ymax = self.data_sp2 + 10 if self.data_sp2 > 0 else 10
        self.plot_sp.setYRange(0, ymax)
        self.plot_sig.setYRange(-0.1, 2.6)

        # 6) Обновить поле смещения и кнопки
        self.edit_shift.setText(str(self.sm))
        self._update_buttons()

    def shift(self, delta):
        new_sm = self.sm + delta
        max_start = self.byte_read - N_OSC
        if new_sm < 0:
            new_sm = 0
        if new_sm > max_start:
            new_sm = max_start
        if new_sm == self.sm:
            return
        self.sm = new_sm
        self.out_data(self.sm)

    def _update_buttons(self):
        max_start = max(0, self.byte_read - N_OSC)
        self.btn_left.setEnabled(self.byte_read >= N_OSC and self.sm > 0)
        self.btn_right.setEnabled(self.byte_read >= N_OSC and self.sm < max_start)


def main():
    app = QApplication(sys.argv)
    pg.setConfigOptions(antialias=True)
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()

