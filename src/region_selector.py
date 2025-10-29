"""
Region Selector Module
Provides a GUI for selecting screen regions to monitor
"""
import sys
from PyQt5.QtWidgets import QApplication, QWidget, QRubberBand
from PyQt5.QtCore import Qt, QRect, QPoint
from PyQt5.QtGui import QPainter, QColor, QPen, QFont


class RegionSelector(QWidget):
    """Full-screen overlay for selecting screen regions"""

    def __init__(self, target_window=None):
        super().__init__()
        self.target_window = target_window  # WindowInfo object
        self.rubberband = None
        self.origin = QPoint()
        self.selected_rect = None
        self.confirmed = False
        self.is_drawing = False
        self.showing_confirmation = False
        self.init_ui()

    def init_ui(self):
        """Initialize the UI"""
        # Make window transparent and frameless
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)

        # Set higher opacity to make it more visible
        self.setWindowOpacity(0.7)

        # Get all screen geometries
        from PyQt5.QtWidgets import QDesktopWidget
        desktop = QDesktopWidget()
        self.screen_count = desktop.screenCount()

        if self.target_window:
            # Find which screen the target window is on
            target_screen = None
            window_center_x = self.target_window.x + self.target_window.width // 2
            window_center_y = self.target_window.y + self.target_window.height // 2

            for i in range(self.screen_count):
                screen_geom = desktop.screenGeometry(i)
                if (screen_geom.x() <= window_center_x < screen_geom.x() + screen_geom.width() and
                    screen_geom.y() <= window_center_y < screen_geom.y() + screen_geom.height()):
                    target_screen = i
                    break

            if target_screen is not None:
                # Show overlay on the screen containing the window
                screen_geom = desktop.screenGeometry(target_screen)
                self.setGeometry(screen_geom)
                print(f"   Target window on monitor {target_screen + 1}")
                print(f"   Overlay positioned at: ({screen_geom.x()}, {screen_geom.y()}), size: {screen_geom.width()}x{screen_geom.height()}")
            else:
                # Fallback: cover all screens
                print(f"   Could not determine window screen, covering all {self.screen_count} monitor(s)")
                virtual_geometry = desktop.geometry()
                self.setGeometry(virtual_geometry)
        else:
            # No target window: cover all screens
            print(f"   Covering all {self.screen_count} monitor(s)")
            virtual_geometry = desktop.geometry()
            self.setGeometry(virtual_geometry)

        # Ensure window is activated and raised
        self.activateWindow()
        self.raise_()

    def mousePressEvent(self, event):
        """Handle mouse press - start selection"""
        if event.button() == Qt.LeftButton:
            self.origin = event.pos()
            self.is_drawing = True

            if not self.rubberband:
                self.rubberband = QRubberBand(QRubberBand.Rectangle, self)

            self.rubberband.setGeometry(QRect(self.origin, event.pos()))
            self.rubberband.show()
            self.update()

    def mouseMoveEvent(self, event):
        """Handle mouse move - update selection"""
        if self.rubberband and self.is_drawing:
            self.rubberband.setGeometry(QRect(self.origin, event.pos()).normalized())
            self.update()

    def mouseReleaseEvent(self, event):
        """Handle mouse release - show selection for confirmation"""
        if event.button() == Qt.LeftButton and self.rubberband:
            self.is_drawing = False
            # Get the selected rectangle
            self.selected_rect = self.rubberband.geometry()
            self.update()

    def keyPressEvent(self, event):
        """Handle keyboard events"""
        if event.key() == Qt.Key_Escape:
            # Cancel selection
            self.selected_rect = None
            self.confirmed = False
            self._close_and_quit()
        elif event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
            # Confirm selection
            if self.selected_rect and self.selected_rect.width() > 0 and self.selected_rect.height() > 0:
                self.confirmed = True
                self.showing_confirmation = True
                self.update()
                # Show confirmation message briefly before closing
                from PyQt5.QtCore import QTimer
                from PyQt5.QtWidgets import QApplication
                # Play system beep to get attention
                import os
                os.system('afplay /System/Library/Sounds/Glass.aiff &')
                # Close window and quit app after delay
                QTimer.singleShot(1200, self._close_and_quit)
        elif event.key() == Qt.Key_R:
            # Redraw - clear current selection
            if self.rubberband:
                self.rubberband.hide()
            self.selected_rect = None
            self.is_drawing = False
            self.update()

    def paintEvent(self, event):
        """Draw the overlay with instructions"""
        painter = QPainter(self)

        # Draw semi-transparent overlay
        painter.fillRect(self.rect(), QColor(0, 0, 0, 100))

        # Show confirmation message
        if self.showing_confirmation:
            center_x = self.width() // 2
            center_y = self.height() // 2

            # Draw large confirmation box
            box_width = 600
            box_height = 200
            box_x = center_x - box_width // 2
            box_y = center_y - box_height // 2

            painter.fillRect(box_x, box_y, box_width, box_height, QColor(0, 200, 0, 240))
            painter.setPen(QPen(QColor(255, 255, 255), 4, Qt.SolidLine))
            painter.drawRect(box_x, box_y, box_width, box_height)

            # Draw checkmark and text
            font_huge = QFont("Arial", 48, QFont.Bold)
            painter.setFont(font_huge)
            painter.setPen(QColor(255, 255, 255))
            painter.drawText(QRect(box_x, box_y + 30, box_width, 100), Qt.AlignCenter, "✓ CONFIRMED!")

            font_medium = QFont("Arial", 20)
            painter.setFont(font_medium)
            painter.drawText(QRect(box_x, box_y + 120, box_width, 40), Qt.AlignCenter, "Region saved successfully")

            font_small = QFont("Arial", 18, QFont.Bold)
            painter.setFont(font_small)
            painter.setPen(QColor(255, 255, 0))
            painter.drawText(QRect(box_x, box_y + 160, box_width, 40), Qt.AlignCenter, "→ Check your terminal for next steps ←")

        # Draw selection info if a region is selected
        elif self.selected_rect and not self.is_drawing:
            # Highlight the selected area with thick green border
            painter.setPen(QPen(QColor(0, 255, 0), 5, Qt.SolidLine))
            painter.drawRect(self.selected_rect)

            # Draw LARGE confirmation prompt in the center of screen
            center_x = self.width() // 2
            center_y = self.height() // 2

            # Draw a big box with the confirmation message
            box_width = 800
            box_height = 300
            box_x = center_x - box_width // 2
            box_y = center_y - box_height // 2

            # Draw background box
            painter.fillRect(box_x, box_y, box_width, box_height, QColor(0, 0, 0, 230))
            painter.setPen(QPen(QColor(0, 255, 0), 4, Qt.SolidLine))
            painter.drawRect(box_x, box_y, box_width, box_height)

            # Draw main message
            font_large = QFont("Arial", 32, QFont.Bold)
            painter.setFont(font_large)
            painter.setPen(QColor(0, 255, 0))
            painter.drawText(QRect(box_x, box_y + 30, box_width, 80), Qt.AlignCenter, "✓ REGION SELECTED")

            # Draw selection info
            font_medium = QFont("Arial", 18)
            painter.setFont(font_medium)
            painter.setPen(QColor(255, 255, 255))
            info_text = f"{self.selected_rect.width()} × {self.selected_rect.height()} pixels"
            painter.drawText(QRect(box_x, box_y + 100, box_width, 40), Qt.AlignCenter, info_text)

            # Draw action instructions with colors
            font_instructions = QFont("Arial", 20, QFont.Bold)
            painter.setFont(font_instructions)

            y_pos = box_y + 160

            painter.setPen(QColor(0, 255, 0))
            painter.drawText(QRect(box_x, y_pos, box_width, 40), Qt.AlignCenter, "Press ENTER to confirm ✓")

            y_pos += 50
            painter.setPen(QColor(255, 200, 0))
            painter.drawText(QRect(box_x, y_pos, box_width, 40), Qt.AlignCenter, "Press R to redraw  |  Press ESC to cancel")

        else:
            # Draw initial instructions at the top
            painter.setPen(QColor(255, 255, 255))
            font = QFont("Arial", 20, QFont.Bold)
            painter.setFont(font)

            instructions = [
                "REGION SELECTOR",
                "",
                "Click and drag to select a region on the screen"
            ]

            y_offset = 40
            for line in instructions:
                painter.drawText(30, y_offset, line)
                y_offset += 40

    def _close_and_quit(self):
        """Close window and quit application"""
        self.close()
        from PyQt5.QtWidgets import QApplication
        QApplication.quit()

    def get_selection(self):
        """Get the selected region coordinates (in absolute screen coordinates)"""
        if self.confirmed and self.selected_rect:
            # Get the overlay's position on screen
            overlay_pos = self.geometry()
            overlay_x = overlay_pos.x()
            overlay_y = overlay_pos.y()

            # Convert local coordinates to absolute screen coordinates
            return {
                'x': self.selected_rect.x() + overlay_x,
                'y': self.selected_rect.y() + overlay_y,
                'width': self.selected_rect.width(),
                'height': self.selected_rect.height()
            }
        return None


def select_region(target_window=None):
    """
    Display region selector and return selected coordinates
    target_window: Optional WindowInfo object to position overlay on correct monitor
    Returns: dict with x, y, width, height or None if cancelled
    """
    print("Initializing region selector...")
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
        # Make sure app quits when last window closes
        app.setQuitOnLastWindowClosed(True)

    print("Creating selector window...")
    selector = RegionSelector(target_window=target_window)

    print("Showing selector window...")
    selector.show()
    selector.activateWindow()
    selector.raise_()

    print("Overlay active! Draw your selection...")
    print("(If you don't see the overlay, check System Preferences > Security & Privacy > Screen Recording)")

    app.exec_()

    result = selector.get_selection()
    print(f"Selection result: {result}")
    return result


class ClickCapture(QWidget):
    """Full-screen overlay for capturing click coordinates"""

    def __init__(self):
        super().__init__()
        self.clicked_point = None
        self.confirmed = False
        self.init_ui()

    def init_ui(self):
        """Initialize the UI"""
        # Make window transparent and frameless
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)

        # Set opacity
        self.setWindowOpacity(0.7)

        # Make fullscreen across ALL screens (multi-monitor support)
        from PyQt5.QtWidgets import QDesktopWidget
        desktop = QDesktopWidget()

        # Get virtual desktop geometry (covers all monitors)
        virtual_geometry = desktop.geometry()
        self.setGeometry(virtual_geometry)

        # Ensure window is activated and raised
        self.activateWindow()
        self.raise_()

    def mousePressEvent(self, event):
        """Handle mouse press - capture click location"""
        if event.button() == Qt.LeftButton:
            self.clicked_point = event.pos()
            self.confirmed = True
            self.update()
            # Show confirmation briefly then close
            from PyQt5.QtCore import QTimer
            import os
            os.system('afplay /System/Library/Sounds/Tink.aiff &')
            QTimer.singleShot(800, self._close_and_quit)

    def keyPressEvent(self, event):
        """Handle keyboard events"""
        if event.key() == Qt.Key_Escape:
            # Cancel
            self.clicked_point = None
            self.confirmed = False
            self._close_and_quit()

    def paintEvent(self, event):
        """Draw the overlay with instructions"""
        painter = QPainter(self)

        # Draw semi-transparent overlay
        painter.fillRect(self.rect(), QColor(0, 0, 0, 100))

        if self.clicked_point and self.confirmed:
            # Show confirmation
            center_x = self.width() // 2
            center_y = self.height() // 2

            # Draw confirmation box
            box_width = 400
            box_height = 150
            box_x = center_x - box_width // 2
            box_y = center_y - box_height // 2

            painter.fillRect(box_x, box_y, box_width, box_height, QColor(0, 200, 0, 240))
            painter.setPen(QPen(QColor(255, 255, 255), 4, Qt.SolidLine))
            painter.drawRect(box_x, box_y, box_width, box_height)

            # Draw checkmark and text
            font_large = QFont("Arial", 36, QFont.Bold)
            painter.setFont(font_large)
            painter.setPen(QColor(255, 255, 255))
            painter.drawText(QRect(box_x, box_y + 30, box_width, 80), Qt.AlignCenter, "✓ CAPTURED!")

            font_small = QFont("Arial", 16)
            painter.setFont(font_small)
            info_text = f"({self.clicked_point.x()}, {self.clicked_point.y()})"
            painter.drawText(QRect(box_x, box_y + 100, box_width, 40), Qt.AlignCenter, info_text)

            # Draw crosshair at clicked location
            x, y = self.clicked_point.x(), self.clicked_point.y()
            size = 30
            painter.setPen(QPen(QColor(0, 255, 0), 3, Qt.SolidLine))
            painter.drawLine(x - size, y, x + size, y)
            painter.drawLine(x, y - size, x, y + size)
            painter.setPen(QPen(QColor(255, 255, 255), 2, Qt.SolidLine))
            painter.drawEllipse(x - 10, y - 10, 20, 20)
        else:
            # Draw instructions
            painter.setPen(QColor(255, 255, 255))
            font_title = QFont("Arial", 24, QFont.Bold)
            painter.setFont(font_title)
            painter.drawText(QRect(0, 30, self.width(), 60), Qt.AlignCenter, "CLICK LOCATION CAPTURE")

            font_instructions = QFont("Arial", 18)
            painter.setFont(font_instructions)
            painter.drawText(QRect(0, 100, self.width(), 40), Qt.AlignCenter, "Click anywhere on the screen to set the click location")

            font_small = QFont("Arial", 14)
            painter.setFont(font_small)
            painter.setPen(QColor(200, 200, 200))
            painter.drawText(QRect(0, 150, self.width(), 30), Qt.AlignCenter, "Press ESC to cancel")

    def _close_and_quit(self):
        """Close window and quit application"""
        self.close()
        from PyQt5.QtWidgets import QApplication
        QApplication.quit()

    def get_coordinates(self):
        """Get the clicked coordinates (in absolute screen coordinates)"""
        if self.confirmed and self.clicked_point:
            # Get the overlay's position on screen
            overlay_pos = self.geometry()
            overlay_x = overlay_pos.x()
            overlay_y = overlay_pos.y()

            # Convert local coordinates to absolute screen coordinates
            return {
                'x': self.clicked_point.x() + overlay_x,
                'y': self.clicked_point.y() + overlay_y
            }
        return None


def capture_click_location():
    """
    Display click capture overlay and return coordinates
    Returns: dict with x, y or None if cancelled
    """
    print("Click capture overlay will appear in 2 seconds...")
    print("Click anywhere on the screen to set the action location.")
    import time
    time.sleep(2)

    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
        app.setQuitOnLastWindowClosed(True)

    capture = ClickCapture()
    capture.show()
    capture.activateWindow()
    capture.raise_()

    app.exec_()

    result = capture.get_coordinates()
    return result


if __name__ == "__main__":
    # Test the region selector
    result = select_region()
    if result:
        print(f"Selected region: {result}")
    else:
        print("Selection cancelled")
