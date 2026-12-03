import sys
from PyQt5 import uic
from PyQt5.QtWidgets import (QWidget, QApplication, QLabel, 
                             QMessageBox, QFileDialog)
from PyQt5.QtCore import pyqtSignal, Qt
from PyQt5.QtGui import QPixmap, QPainter, QColor, QPen


class MyLabel(QLabel):
    image_cropped = pyqtSignal(int, int, int, int)

    def __init__(self, *args):
        super().__init__(*args)
        self.start_x = None
        self.start_y = None
        self.end_x = None
        self.end_y = None
        self.is_selecting = False
        self.setMouseTracking(True)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.start_x = event.x()
            self.start_y = event.y()
            self.end_x = self.start_x
            self.end_y = self.start_y
            self.is_selecting = True

    def mouseMoveEvent(self, event):
        if self.is_selecting:
            self.end_x = event.x()
            self.end_y = event.y()
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self.is_selecting:
            self.is_selecting = False
            x1 = min(self.start_x, event.x())
            y1 = min(self.start_y, event.y())
            x2 = max(self.start_x, event.x())
            y2 = max(self.start_y, event.y())
            
            if x2 - x1 > 1 and y2 - y1 > 1:
                self.image_cropped.emit(x1, y1, x2, y2)

    def paintEvent(self, event):
        super().paintEvent(event)
        if self.is_selecting and self.start_x is not None:
            painter = QPainter(self)
            pen = QPen(QColor(255, 0, 0), 2, Qt.DashLine)
            painter.setPen(pen)
            x1 = min(self.start_x, self.end_x)
            y1 = min(self.start_y, self.end_y)
            w = abs(self.end_x - self.start_x)
            h = abs(self.end_y - self.start_y)
            painter.drawRect(x1, y1, w, h)


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi('mainwindow.ui', self)

        self.pixmap = None    
        self.imageContainer = MyLabel(self)
        self.imageContainer.setAlignment(Qt.AlignCenter)
        self.imageContainer.setMinimumSize(400, 300)
        self.verticalLayout.insertWidget(0, self.imageContainer)

        # Подключаем сигналы
        self.imageContainer.image_cropped.connect(self.crop_image)
        self.btn_open.clicked.connect(self.open_image)

    def open_image(self):
        filename, _ = QFileDialog.getOpenFileName(
            self, 'Выберите изображение', '',
            'Изображения (*.png *.jpg *.jpeg *.bmp *.gif)'
        )
        if not filename:
            return
        self.pixmap = QPixmap(filename)
        if self.pixmap.isNull():
            QMessageBox.warning(self, 'Ошибка', 'Не удалось загрузить изображение')
            return
        
        label_size = self.imageContainer.size()
        scaled = self.pixmap.scaled(
            label_size, Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        self.imageContainer.setPixmap(scaled)
        
        # Сохраняем коэффициент и смещение (картинка центрирована в QLabel)
        self.scale_x = self.pixmap.width() / scaled.width()
        self.scale_y = self.pixmap.height() / scaled.height()
        self.offset_x = (label_size.width() - scaled.width()) / 2
        self.offset_y = (label_size.height() - scaled.height()) / 2
        
        self.current_pixmap_for_crop = self.pixmap  # исходный!

    def crop_image(self, x1, y1, x2, y2):
        # Переводим координаты QLabel -> координаты исходного pixmap
        x1 = int((x1 - self.offset_x) * self.scale_x)
        y1 = int((y1 - self.offset_y) * self.scale_y)
        x2 = int((x2 - self.offset_x) * self.scale_x)
        y2 = int((y2 - self.offset_y) * self.scale_y)
        
        # Обрезаем по границам
        x1 = max(0, min(x1, self.pixmap.width()))
        y1 = max(0, min(y1, self.pixmap.height()))
        x2 = max(0, min(x2, self.pixmap.width()))
        y2 = max(0, min(y2, self.pixmap.height()))
        
        if x2 - x1 < 1 or y2 - y1 < 1:
            return
        
        cropped = self.pixmap.copy(x1, y1, x2 - x1, y2 - y1)

        max_w, max_h = 400, 300
        preview_pixmap = cropped.scaled(
            max_w, max_h,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )

        label = QLabel()
        label.setPixmap(preview_pixmap)
        label.setWindowTitle(f'Фрагмент {cropped.width()}×{cropped.height()}')
        label.resize(preview_pixmap.size())
        label.show()
        cropped.save('test.png')
        self._preview = label

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
