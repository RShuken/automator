"""
Region Selector Module
Provides a GUI for selecting screen regions to monitor
"""
import sys
from PyQt5.QtWidgets import QApplication, QWidget, QRubberBand
from PyQt5.QtCore import Qt, QRect, QPoint
from PyQt5.QtGui import QPainter, QColor, QPen


class RegionSelector(QWidget):
    """Full-screen overlay for selecting screen regions"""

    def __init__(self):
        super().__init__()
        self.rubberband = None
        self.origin = QPoint()
        self.selected_rect = None
        self.init_ui()

    def init_ui(self):
        """Initialize the UI"""
        # Make window transparent and frameless
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        # Set opacity for semi-transparent overlay
        self.setWindowOpacity(0.3)

        # Make fullscreen
        screen = QApplication.primaryScreen().geometry()
        self.setGeometry(screen)

    def mousePressEvent(self, event):
        """Handle mouse press - start selection"""
        if event.button() == Qt.LeftButton:
            self.origin = event.pos()

            if not self.rubberband:
                self.rubberband = QRubberBand(QRubberBand.Rectangle, self)

            self.rubberband.setGeometry(QRect(self.origin, event.pos()))
            self.rubberband.show()

    def mouseMoveEvent(self, event):
        """Handle mouse move - update selection"""
        if self.rubberband:
            self.rubberband.setGeometry(QRect(self.origin, event.pos()).normalized())

    def mouseReleaseEvent(self, event):
        """Handle mouse release - finalize selection"""
        if event.button() == Qt.LeftButton and self.rubberband:
            # Get the selected rectangle
            self.selected_rect = self.rubberband.geometry()

            # Hide rubberband
            self.rubberband.hide()

            # Close the selector
            self.close()

    def keyPressEvent(self, event):
        """Handle keyboard events"""
        if event.key() == Qt.Key_Escape:
            self.selected_rect = None
            self.close()

    def paintEvent(self, event):
        """Draw the overlay"""
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(0, 0, 0, 100))

    def get_selection(self):
        """Get the selected region coordinates"""
        if self.selected_rect:
            return {
                'x': self.selected_rect.x(),
                'y': self.selected_rect.y(),
                'width': self.selected_rect.width(),
                'height': self.selected_rect.height()
            }
        return None


def select_region():
    """
    Display region selector and return selected coordinates
    Returns: dict with x, y, width, height or None if cancelled
    """
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    selector = RegionSelector()
    selector.show()
    app.exec_()

    return selector.get_selection()


if __name__ == "__main__":
    # Test the region selector
    result = select_region()
    if result:
        print(f"Selected region: {result}")
    else:
        print("Selection cancelled")
