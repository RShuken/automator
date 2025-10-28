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
            # Skip windows without bounds or names
            if self.kCGWindowBounds not in window:
                continue

            # Skip windows at layer 0 (usually system UI elements)
            layer = window.get(self.kCGWindowLayer, 0)
            if layer == 0:
                continue

            bounds = window[self.kCGWindowBounds]
            app_name = window.get(self.kCGWindowOwnerName, "Unknown")
            window_title = window.get(self.kCGWindowName, "")
            window_id = window.get(self.kCGWindowNumber, 0)

            # Skip windows from our own app and system processes
            if app_name in ["Python", "python3", "WindowServer", "Dock"]:
                continue

            win_info = WindowInfo(
                app_name=app_name,
                window_title=window_title,
                window_id=window_id,
                x=int(bounds['X']),
                y=int(bounds['Y']),
                width=int(bounds['Width']),
                height=int(bounds['Height'])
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
