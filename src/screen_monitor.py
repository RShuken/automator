"""
Screen Monitor Module
Handles screen capture and region monitoring for change detection
"""
import time
import numpy as np
from PIL import Image, ImageGrab
import cv2


class ScreenRegion:
    """Represents a region of the screen to monitor"""

    def __init__(self, x, y, width, height, name="Region"):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.name = name
        self.initial_image = None
        self.target_image = None

    def capture(self):
        """Capture the current state of this region"""
        bbox = (self.x, self.y, self.x + self.width, self.y + self.height)
        screenshot = ImageGrab.grab(bbox=bbox)
        return np.array(screenshot)

    def set_initial_state(self):
        """Set the initial state to watch for changes"""
        self.initial_image = self.capture()
        print(f"Initial state captured for {self.name}")

    def set_target_state(self):
        """Set the target state that triggers automation"""
        self.target_image = self.capture()
        print(f"Target state captured for {self.name}")

    def compare_images(self, img1, img2, threshold=0.95):
        """
        Compare two images using template matching
        Returns similarity score (0-1)
        """
        if img1 is None or img2 is None:
            return 0.0

        # Convert to grayscale for comparison
        gray1 = cv2.cvtColor(img1, cv2.COLOR_RGB2GRAY)
        gray2 = cv2.cvtColor(img2, cv2.COLOR_RGB2GRAY)

        # Ensure images are the same size
        if gray1.shape != gray2.shape:
            return 0.0

        # Use template matching
        result = cv2.matchTemplate(gray1, gray2, cv2.TM_CCOEFF_NORMED)
        similarity = result[0][0]

        return similarity

    def check_for_change(self, threshold=0.95):
        """
        Check if screen has changed from initial to target state
        Returns True if target state is detected
        """
        if self.initial_image is None or self.target_image is None:
            return False

        current = self.capture()

        # Check if current state matches target state
        target_similarity = self.compare_images(current, self.target_image, threshold)

        return target_similarity >= threshold

    def to_dict(self):
        """Convert region to dictionary for saving"""
        return {
            'name': self.name,
            'x': self.x,
            'y': self.y,
            'width': self.width,
            'height': self.height
        }

    @classmethod
    def from_dict(cls, data):
        """Create region from dictionary"""
        return cls(
            x=data['x'],
            y=data['y'],
            width=data['width'],
            height=data['height'],
            name=data['name']
        )


class ScreenMonitor:
    """Manages multiple screen regions and monitors for changes"""

    def __init__(self):
        self.regions = []
        self.monitoring = False

    def add_region(self, region):
        """Add a new region to monitor"""
        self.regions.append(region)

    def remove_region(self, region):
        """Remove a region from monitoring"""
        if region in self.regions:
            self.regions.remove(region)

    def start_monitoring(self, callback, check_interval=0.5):
        """
        Start monitoring all regions
        callback: function to call when target state is detected
        check_interval: seconds between checks
        """
        self.monitoring = True

        while self.monitoring:
            for region in self.regions:
                if region.check_for_change():
                    callback(region)

            time.sleep(check_interval)

    def stop_monitoring(self):
        """Stop monitoring"""
        self.monitoring = False
