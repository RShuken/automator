"""
Window Tracker Module
Tracks application windows on macOS for window-relative automation
"""
import sys
from typing import Optional, Dict, List, Tuple


class WindowInfo:
    """Information about a tracked window"""

    def __init__(self, app_name: str, window_title: str, window_id: int,
                 x: int, y: int, width: int, height: int):
        self.app_name = app_name
        self.window_title = window_title
        self.window_id = window_id
        self.x = x
        self.y = y
        self.width = width
        self.height = height

    def __repr__(self):
        return f"WindowInfo({self.app_name} - {self.window_title}, pos=({self.x}, {self.y}), size={self.width}x{self.height})"

    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            'app_name': self.app_name,
            'window_title': self.window_title,
            'window_id': self.window_id,
            'x': self.x,
            'y': self.y,
            'width': self.width,
            'height': self.height
        }

    @classmethod
    def from_dict(cls, data):
        """Create from dictionary"""
        return cls(
            app_name=data['app_name'],
            window_title=data['window_title'],
            window_id=data['window_id'],
            x=data['x'],
            y=data['y'],
            width=data['width'],
            height=data['height']
        )


class WindowTracker:
    """Tracks windows using macOS Quartz framework"""

    def __init__(self):
        self.use_quartz = sys.platform == 'darwin'
        if self.use_quartz:
            try:
                from Quartz import (
                    CGWindowListCopyWindowInfo,
                    kCGWindowListOptionOnScreenOnly,
                    kCGNullWindowID,
                    kCGWindowBounds,
                    kCGWindowOwnerName,
                    kCGWindowName,
                    kCGWindowNumber,
                    kCGWindowLayer
                )
                self.CGWindowListCopyWindowInfo = CGWindowListCopyWindowInfo
                self.kCGWindowListOptionOnScreenOnly = kCGWindowListOptionOnScreenOnly
                self.kCGNullWindowID = kCGNullWindowID
                self.kCGWindowBounds = kCGWindowBounds
                self.kCGWindowOwnerName = kCGWindowOwnerName
                self.kCGWindowName = kCGWindowName
                self.kCGWindowNumber = kCGWindowNumber
                self.kCGWindowLayer = kCGWindowLayer
            except ImportError:
                print("Warning: Quartz framework not available, window tracking disabled")
                self.use_quartz = False

    def get_all_windows(self) -> List[WindowInfo]:
        """Get list of all visible windows"""
        if not self.use_quartz:
            return []

        windows = []
        window_list = self.CGWindowListCopyWindowInfo(
            self.kCGWindowListOptionOnScreenOnly,
            self.kCGNullWindowID
        )

        for window in window_list:
            # Skip windows without bounds
            if self.kCGWindowBounds not in window:
                continue

            bounds = window[self.kCGWindowBounds]

            # Skip tiny windows (likely system UI elements)
            width = int(bounds.get('Width', 0))
            height = int(bounds.get('Height', 0))
            if width < 50 or height < 50:
                continue

            app_name = window.get(self.kCGWindowOwnerName, "Unknown")
            window_title = window.get(self.kCGWindowName, "")
            window_id = window.get(self.kCGWindowNumber, 0)

            # Skip windows from our own Python process
            if app_name in ["Python", "python3"]:
                continue

            win_info = WindowInfo(
                app_name=app_name,
                window_title=window_title,
                window_id=window_id,
                x=int(bounds['X']),
                y=int(bounds['Y']),
                width=width,
                height=height
            )
            windows.append(win_info)

        return windows

    def find_window_at_point(self, x: int, y: int) -> Optional[WindowInfo]:
        """Find window at specific screen coordinates"""
        windows = self.get_all_windows()

        # Windows are returned in front-to-back order, so first match is topmost
        for window in windows:
            if (window.x <= x <= window.x + window.width and
                window.y <= y <= window.y + window.height):
                return window

        return None

    def find_window_by_id(self, window_id: int) -> Optional[WindowInfo]:
        """Find window by its ID"""
        windows = self.get_all_windows()
        for window in windows:
            if window.window_id == window_id:
                return window
        return None

    def find_window_by_app_and_title(self, app_name: str, window_title: str) -> Optional[WindowInfo]:
        """Find window by application name and title"""
        windows = self.get_all_windows()

        # First try exact match
        for window in windows:
            if window.app_name == app_name and window.window_title == window_title:
                return window

        # If no exact match, try app name only (useful if title changes)
        for window in windows:
            if window.app_name == app_name:
                return window

        return None

    def get_window_position(self, app_name: str, window_title: str,
                           fallback_id: Optional[int] = None) -> Optional[Tuple[int, int, int, int]]:
        """
        Get current position and size of window
        Returns: (x, y, width, height) or None
        """
        # Try to find by app name and title
        window = self.find_window_by_app_and_title(app_name, window_title)

        # If not found and we have fallback ID, try that
        if not window and fallback_id:
            window = self.find_window_by_id(fallback_id)

        if window:
            return (window.x, window.y, window.width, window.height)

        return None


def detect_window_at_region(x: int, y: int, width: int, height: int) -> Optional[WindowInfo]:
    """
    Detect which window contains the given region
    Uses the center point of the region for detection
    """
    tracker = WindowTracker()
    center_x = x + width // 2
    center_y = y + height // 2

    window = tracker.find_window_at_point(center_x, center_y)

    if window:
        print(f"\n🪟 Detected window: {window.app_name}")
        if window.window_title:
            print(f"   Title: {window.window_title}")
        print(f"   Position: ({window.x}, {window.y})")
        print(f"   Size: {window.width}x{window.height}")

    return window


def select_window_interactively() -> Optional[WindowInfo]:
    """
    Show list of windows with visual highlighting and let user select one
    Returns: WindowInfo or None if cancelled
    """
    tracker = WindowTracker()
    windows = tracker.get_all_windows()

    if not windows:
        print("\n❌ No windows detected!")
        print("Make sure you have some application windows open.")
        return None

    # Filter out only critical system apps - be more permissive
    system_apps = ["Window Server", "Dock", "SystemUIServer"]
    meaningful_windows = [w for w in windows if w.app_name not in system_apps]

    if not meaningful_windows:
        print("\n❌ No trackable windows found!")
        return None

    # Sort by app name, then by position (top to bottom, left to right)
    meaningful_windows.sort(key=lambda w: (w.app_name, w.y, w.x))

    print("\n" + "="*70)
    print("SELECT WINDOW TO TRACK")
    print("="*70)
    print("Each window will be HIGHLIGHTED when you type its number.")
    print("This helps you see which window is which!")
    print()

    # Show all windows with useful information
    for i, window in enumerate(meaningful_windows, 1):
        print(f"{i}. {window.app_name}")
        if window.window_title:
            title_display = window.window_title[:50] + "..." if len(window.window_title) > 50 else window.window_title
            print(f"   Title: {title_display}")
        print(f"   Position: ({window.x}, {window.y}), Size: {window.width}x{window.height}")
        print()

    print(f"{len(meaningful_windows) + 1}. Cancel (no window tracking)")
    print()
    print("TIP: Type a number to highlight that window, then press Enter to select it.")
    print()

    # Import for window highlighting
    try:
        from PyQt5.QtWidgets import QApplication, QWidget
        from PyQt5.QtCore import Qt, QTimer
        from PyQt5.QtGui import QPainter, QPen, QColor
        has_qt = True
    except ImportError:
        has_qt = False
        print("⚠️  Visual highlighting not available (PyQt5 not found)")

    class WindowHighlighter(QWidget):
        """Full-screen overlay that highlights a specific window"""
        def __init__(self, window_bounds):
            super().__init__()
            self.window_bounds = window_bounds  # (x, y, width, height)
            self.init_ui()

        def init_ui(self):
            # Make fullscreen transparent overlay
            self.setWindowFlags(
                Qt.FramelessWindowHint |
                Qt.WindowStaysOnTopHint |
                Qt.Tool
            )
            self.setAttribute(Qt.WA_TranslucentBackground)
            self.setAttribute(Qt.WA_TransparentForMouseEvents)

            # Get screen geometry
            from PyQt5.QtWidgets import QDesktopWidget
            screen = QDesktopWidget().screenGeometry()
            self.setGeometry(screen)

        def paintEvent(self, event):
            painter = QPainter(self)
            painter.setRenderHint(QPainter.Antialiasing)

            # Draw thick red border around the target window
            x, y, w, h = self.window_bounds
            pen = QPen(QColor(255, 0, 0), 8)  # Thick red line
            painter.setPen(pen)
            painter.drawRect(x, y, w, h)

            # Draw semi-transparent red overlay
            painter.fillRect(x, y, w, h, QColor(255, 0, 0, 30))

    def highlight_window(window: WindowInfo, duration_ms: int = 1500):
        """Show visual highlight around window"""
        if not has_qt:
            return

        app = QApplication.instance()
        if app is None:
            app = QApplication([])

        highlighter = WindowHighlighter((window.x, window.y, window.width, window.height))
        highlighter.show()

        # Auto-close after duration
        QTimer.singleShot(duration_ms, highlighter.close)
        QTimer.singleShot(duration_ms, app.quit)

        app.exec_()

    # Get user choice with preview
    while True:
        choice = input(f"Select window (1-{len(meaningful_windows) + 1}): ").strip()

        try:
            idx = int(choice)

            if idx == len(meaningful_windows) + 1:
                return None  # User cancelled

            if 1 <= idx <= len(meaningful_windows):
                selected_window = meaningful_windows[idx - 1]

                # Show visual highlight
                if has_qt:
                    print(f"\n🔴 Highlighting window #{idx} - {selected_window.app_name}...")
                    print("(Window will flash with red border for 1.5 seconds)")
                    import time
                    time.sleep(0.5)
                    highlight_window(selected_window, 1500)

                # Confirm selection
                print()
                print("="*70)
                print(f"✓ Selected: {selected_window.app_name}")
                if selected_window.window_title:
                    print(f"  Title: {selected_window.window_title}")
                print(f"  Position: ({selected_window.x}, {selected_window.y})")
                print(f"  Size: {selected_window.width}x{selected_window.height}")
                print("="*70)
                print()

                confirm = input("Is this the correct window? (y/n): ").strip().lower()
                if confirm == 'y':
                    return selected_window
                else:
                    print("\nOk, choose a different window:")
                    print()
                    continue

        except (ValueError, IndexError):
            pass

        print("Invalid choice. Try again.")
        print()
