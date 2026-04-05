# Nama : Ahmad Madani
# NIM  : F1D02310101
# Kelas: D Teknik Informatika

import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QSlider, QLabel, 
                             QStatusBar, QMessageBox, QButtonGroup) # <-- Tambahan QButtonGroup
from PyQt6.QtGui import QPainter, QImage, QPen, QColor, QFont
from PyQt6.QtCore import Qt, pyqtSignal, pyqtSlot, QPoint


# 1. CLASS KANVAS (MENGATUR EVENT GAMBAR)
class CanvasWidget(QWidget):
    mouse_moved = pyqtSignal(int, int)
    
    def __init__(self):
        super().__init__()
        self.image = QImage(900, 400, QImage.Format.Format_RGB32)
        self.image.fill(Qt.GlobalColor.white)
        
        self.drawing = False
        self.brush_size = 5
        self.brush_color = QColor("#e74c3c") # Default merah
        self.last_point = QPoint()
        
        self.setMouseTracking(True)

    def paintEvent(self, event):
        canvas_painter = QPainter(self)
        canvas_painter.drawImage(self.rect(), self.image, self.image.rect())
        
        canvas_painter.setPen(QColor(200, 200, 200))
        canvas_painter.setFont(QFont("Arial", 10))
        canvas_painter.drawText(self.rect().adjusted(0, 0, -10, -10), 
                                Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignRight, 
                                "Double-click untuk clear")

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drawing = True
            self.last_point = event.position().toPoint()

    def mouseMoveEvent(self, event):
        current_point = event.position().toPoint()
        self.mouse_moved.emit(current_point.x(), current_point.y())
        
        if (event.buttons() & Qt.MouseButton.LeftButton) and self.drawing:
            painter = QPainter(self.image)
            painter.setPen(QPen(self.brush_color, self.brush_size, 
                                Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            painter.drawLine(self.last_point, current_point)
            self.last_point = current_point
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drawing = False

    def mouseDoubleClickEvent(self, event):
        self.clear_canvas()

    def clear_canvas(self):
        self.image.fill(Qt.GlobalColor.white)
        self.update()

    @pyqtSlot(QColor)
    def update_brush_color(self, color):
        self.brush_color = color

    @pyqtSlot(int)
    def update_brush_size(self, size):
        self.brush_size = size



# 2. CLASS JENDELA UTAMA (UI & TOOLBAR)
class MainWindow(QMainWindow):
    color_signal = pyqtSignal(QColor, str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Drawing Canvas")
        self.resize(900, 500)

        self.current_color_name = "Merah"
        self.current_brush_size = 5

        self.canvas = CanvasWidget()
        self.setCentralWidget(self.canvas)

        self.setup_toolbar()

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.update_status_bar(0, 0)

        self.canvas.mouse_moved.connect(self.handle_mouse_move)
        self.color_signal.connect(self.canvas.update_brush_color)
        self.color_signal.connect(self.update_color_status)

    def setup_toolbar(self):
        toolbar_widget = QWidget()
        toolbar_widget.setStyleSheet("background-color: #34495e; color: white;")
        layout = QHBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)

        # --- Bagian Warna ---
        layout.addWidget(QLabel("Warna:"))
        
        # Membuat grup tombol agar hanya satu warna yang bisa aktif/terpilih
        self.color_group = QButtonGroup(self)
        self.color_group.setExclusive(True)

        colors = [
            ("#e74c3c", "Merah"),
            ("#3498db", "Biru"),
            ("#2ecc71", "Hijau"),
            ("#f1c40f", "Kuning"),
            ("#2c3e50", "Gelap")
        ]
        
        for index, (hex_code, name) in enumerate(colors):
            # Warna pertama (Merah) diatur sebagai default aktif
            is_default = (index == 0) 
            btn = self.create_color_button(hex_code, name, is_default)
            layout.addWidget(btn)

        layout.addSpacing(20)

        # --- Bagian Ukuran Brush ---
        layout.addWidget(QLabel("Ukuran:"))
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setRange(1, 20)
        self.slider.setValue(5)
        self.slider.setFixedWidth(100)
        
        self.label_ukuran = QLabel("5px")
        
        layout.addWidget(self.slider)
        layout.addWidget(self.label_ukuran)
        
        self.slider.valueChanged.connect(self.handle_slider_change)

        layout.addStretch()

        # --- Tombol Clear ---
        self.btn_clear = QPushButton("🗑 Clear")
        self.btn_clear.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c; 
                color: white; 
                border-radius: 5px; 
                padding: 5px 15px;
                border: none;
            }
            QPushButton:hover { background-color: #c0392b; }
        """)
        self.btn_clear.clicked.connect(self.confirm_clear_canvas)
        layout.addWidget(self.btn_clear)

        toolbar_widget.setLayout(layout)
        self.setMenuWidget(toolbar_widget)

    def create_color_button(self, hex_code, color_name, is_default):
        btn = QPushButton()
        btn.setFixedSize(24, 24)
        
        # Jadikan tombol bersifat "checkable" (bisa ditekan/terkunci statusnya)
        btn.setCheckable(True)
        if is_default:
            btn.setChecked(True)
            
        self.color_group.addButton(btn)

        # CSS Modifikasi: Transparan jika biasa, Putih tebal jika :checked
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {hex_code}; 
                border-radius: 12px; 
                border: 2px solid transparent; 
            }}
            QPushButton:checked {{
                border: 2px solid white; 
            }}
            QPushButton:hover:!checked {{ 
                border: 2px solid rgba(255, 255, 255, 128); 
            }}
        """)
        
        qcolor = QColor(hex_code)
        btn.clicked.connect(lambda: self.color_signal.emit(qcolor, color_name))
        return btn

    def handle_slider_change(self, value):
        self.current_brush_size = value
        self.label_ukuran.setText(f"{value}px")
        self.canvas.update_brush_size(value)
        self.update_status_bar(self.canvas.last_point.x(), self.canvas.last_point.y())

    @pyqtSlot(QColor, str)
    def update_color_status(self, color, name):
        self.current_color_name = name
        self.update_status_bar(self.canvas.last_point.x(), self.canvas.last_point.y())

    @pyqtSlot(int, int)
    def handle_mouse_move(self, x, y):
        self.update_status_bar(x, y)

    def update_status_bar(self, x, y):
        status_text = f"X: {x} | Y: {y} | Warna: {self.current_color_name} | Brush: {self.current_brush_size}px"
        self.status_bar.showMessage(status_text)

    def confirm_clear_canvas(self):
        reply = QMessageBox.question(self, 'Konfirmasi Hapus', 
                                     'Apakah Anda yakin ingin menghapus seluruh gambar di kanvas?',
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, 
                                     QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            self.canvas.clear_canvas()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())